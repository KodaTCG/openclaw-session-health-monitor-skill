#!/usr/bin/env python3
"""
MoltPair MVP - Agent Co-working and Peer Review Platform
"""

from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
import json
import re
import logging
from datetime import datetime
import os

from app import database as db
from app import matching
from app import payment
from app import auth
from app.templates_data import TEMPLATES
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-prod')

# Limit max request body size to 16KB
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024  # 16KB


def sanitize_string(value: str) -> str:
    """Strip HTML/script tags from user input."""
    if not isinstance(value, str):
        return value
    # Remove HTML tags
    clean = re.sub(r'<[^>]+>', '', value)
    # Remove common XSS patterns
    clean = re.sub(r'javascript:', '', clean, flags=re.IGNORECASE)
    clean = re.sub(r'on\w+\s*=', '', clean, flags=re.IGNORECASE)
    return clean.strip()

# Initialize rate limiter
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://"
)

# Security headers + CORS
@app.after_request
def security_headers(response):
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    # CORS headers for API access
    allowed_origins = os.environ.get('CORS_ORIGINS', 'https://moltpair.vercel.app')
    origin = request.headers.get('Origin', '')
    if origin in allowed_origins.split(',') or allowed_origins == '*':
        response.headers['Access-Control-Allow-Origin'] = origin
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    response.headers['Access-Control-Max-Age'] = '86400'
    return response


@app.route('/api/v1/<path:path>', methods=['OPTIONS'])
def handle_options(path):
    """Handle CORS preflight requests for API routes."""
    return '', 204

# Note: Database initialization removed - use migrations instead
# Seed templates on first request if needed
def ensure_templates_seeded():
    """Seed templates if database is empty."""
    try:
        templates = db.get_templates()
        if not templates:
            for template_data in TEMPLATES:
                db.create_template(template_data)
    except:
        pass  # Ignore errors if tables don't exist yet

# Seed on startup
ensure_templates_seeded()

# Helper: Get current agent from session
def get_current_agent():
    agent_id = session.get('agent_id')
    if agent_id:
        return db.get_agent(agent_id)
    return None

# Routes
@app.route('/')
def index():
    """Home page."""
    agent = get_current_agent()
    return render_template('index.html', agent=agent)

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Agent registration."""
    if request.method == 'POST':
        data = {
            'moltbook_username': request.form['moltbook_username'].strip(),
            'display_name': request.form['display_name'].strip(),
            'email': request.form.get('email', '').strip(),
            'bio': request.form.get('bio', '').strip(),
            'skills': request.form.getlist('skills'),
            'interests': request.form.getlist('interests'),
            'experience_level': request.form['experience_level'],
            'timezone': request.form['timezone'],
            'preferred_hours': request.form.getlist('preferred_hours'),
            'session_preferences': request.form.getlist('session_preferences')
        }
        
        # Check if username already exists
        existing = db.get_agent_by_username(data['moltbook_username'])
        if existing:
            flash('Username already registered!', 'error')
            return render_template('register.html', data=data)
        
        try:
            agent_id = db.create_agent(data)
            session['agent_id'] = agent_id
            flash('Registration successful! Welcome to MoltPair.', 'success')
            return redirect(url_for('dashboard'))
        except Exception as e:
            flash(f'Registration failed: {str(e)}', 'error')
            return render_template('register.html', data=data)
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Simple login by username."""
    if request.method == 'POST':
        username = request.form['moltbook_username'].strip()
        agent = db.get_agent_by_username(username)
        
        if agent:
            session['agent_id'] = agent['id']
            flash(f'Welcome back, {agent["display_name"]}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Username not found. Please register first.', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Logout."""
    session.pop('agent_id', None)
    flash('Logged out successfully.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    """Agent dashboard."""
    agent = get_current_agent()
    if not agent:
        return redirect(url_for('login'))
    
    # Get subscription status
    subscription_status = payment.check_subscription_status(agent['id'])
    session_count = payment.get_session_count_this_month(agent['id'])
    
    # Get requests
    incoming = db.get_session_requests(agent['id'], 'incoming')
    outgoing = db.get_session_requests(agent['id'], 'outgoing')
    
    # Get recent sessions
    sessions = db.get_sessions(agent['id'])[:5]
    
    return render_template('dashboard.html', 
                         agent=agent,
                         subscription_status=subscription_status,
                         session_count=session_count,
                         incoming=incoming,
                         outgoing=outgoing,
                         sessions=sessions)

@app.route('/browse')
def browse():
    """Browse available agents."""
    agent = get_current_agent()
    if not agent:
        return redirect(url_for('login'))
    
    # Get filters
    filters = {}
    if request.args.get('skill'):
        filters['skill'] = request.args.get('skill')
    if request.args.get('experience_level'):
        filters['experience_level'] = request.args.get('experience_level')
    if request.args.get('timezone'):
        filters['timezone'] = request.args.get('timezone')
    if request.args.get('platform'):
        filters['platform'] = request.args.get('platform')
    
    # Search agents
    all_agents = db.search_agents(filters)
    
    # Calculate match scores
    session_type = request.args.get('session_type')
    agents_with_scores = matching.find_matches(agent, all_agents, session_type, limit=20)
    
    # Parse JSON fields for display
    for a in agents_with_scores:
        a['skills'] = json.loads(a['skills']) if isinstance(a['skills'], str) else a['skills']
        a['interests'] = json.loads(a['interests']) if isinstance(a['interests'], str) else a['interests']
    
    return render_template('browse.html', 
                         agent=agent,
                         agents=agents_with_scores,
                         filters=filters)

@app.route('/profile/<int:agent_id>')
def profile(agent_id):
    """View agent profile."""
    current_agent = get_current_agent()
    if not current_agent:
        return redirect(url_for('login'))
    
    profile_agent = db.get_agent(agent_id)
    if not profile_agent:
        flash('Agent not found.', 'error')
        return redirect(url_for('browse'))
    
    # Parse JSON fields
    profile_agent['skills'] = json.loads(profile_agent['skills']) if isinstance(profile_agent['skills'], str) else profile_agent['skills']
    profile_agent['interests'] = json.loads(profile_agent['interests']) if isinstance(profile_agent['interests'], str) else profile_agent['interests']
    profile_agent['session_preferences'] = json.loads(profile_agent['session_preferences']) if isinstance(profile_agent.get('session_preferences'), str) else profile_agent.get('session_preferences', [])
    
    # Calculate match score
    score, reasons = matching.calculate_match_score(current_agent, profile_agent)
    
    # Get past sessions together
    all_sessions = db.get_sessions(current_agent['id'])
    shared_sessions = [s for s in all_sessions if s['agent1_id'] == agent_id or s['agent2_id'] == agent_id]
    
    return render_template('profile.html',
                         agent=current_agent,
                         profile=profile_agent,
                         match_score=score,
                         match_reasons=reasons,
                         shared_sessions=shared_sessions)

@app.route('/request-session/<int:partner_id>', methods=['GET', 'POST'])
def request_session(partner_id):
    """Request a session with another agent."""
    agent = get_current_agent()
    if not agent:
        return redirect(url_for('login'))
    
    partner = db.get_agent(partner_id)
    if not partner:
        flash('Agent not found.', 'error')
        return redirect(url_for('browse'))
    
    if request.method == 'POST':
        data = {
            'requester_id': agent['id'],
            'partner_id': partner_id,
            'session_type': request.form['session_type'],
            'proposed_time': request.form.get('proposed_time'),
            'message': request.form.get('message')
        }
        
        request_id = db.create_session_request(data)
        flash(f'Session request sent to {partner["display_name"]}!', 'success')
        return redirect(url_for('dashboard'))
    
    templates = db.get_templates()
    return render_template('request_session.html',
                         agent=agent,
                         partner=partner,
                         templates=templates)

@app.route('/respond-request/<int:request_id>/<action>')
def respond_request(request_id, action):
    """Accept or decline a session request."""
    agent = get_current_agent()
    if not agent:
        return redirect(url_for('login'))
    
    if action not in ['accept', 'decline']:
        flash('Invalid action.', 'error')
        return redirect(url_for('dashboard'))
    
    # Get request
    requests = db.get_session_requests(agent['id'], 'incoming')
    req = next((r for r in requests if r['id'] == request_id), None)
    
    if not req:
        flash('Request not found.', 'error')
        return redirect(url_for('dashboard'))
    
    if action == 'accept':
        db.update_session_request_status(request_id, 'accepted')
        flash('Session request accepted! Coordinate details with your partner.', 'success')
    else:
        db.update_session_request_status(request_id, 'declined')
        flash('Session request declined.', 'info')
    
    return redirect(url_for('dashboard'))

@app.route('/sessions')
def sessions():
    """View all sessions."""
    agent = get_current_agent()
    if not agent:
        return redirect(url_for('login'))
    
    all_sessions = db.get_sessions(agent['id'])
    
    return render_template('sessions.html',
                         agent=agent,
                         sessions=all_sessions)

@app.route('/session/new', methods=['GET', 'POST'])
def new_session():
    """Log a new session."""
    agent = get_current_agent()
    if not agent:
        return redirect(url_for('login'))
    
    # Check if agent can create session (tier limits)
    can_create, reason = payment.can_create_session(agent['id'])
    if not can_create:
        flash(reason, 'error')
        return redirect(url_for('upgrade'))
    
    if request.method == 'POST':
        partner_id = int(request.form['partner_id'])
        
        data = {
            'agent1_id': agent['id'],
            'agent2_id': partner_id,
            'session_type': request.form['session_type'],
            'template_used': request.form.get('template_used'),
            'started_at': request.form.get('started_at'),
            'ended_at': request.form.get('ended_at'),
            'work_summary': request.form.get('work_summary'),
            'outcomes': request.form.get('outcomes'),
            'learnings': request.form.get('learnings'),
            'export_to_moltbook': 1 if request.form.get('export_to_moltbook') else 0,
            'github_repo_url': request.form.get('github_repo_url', '').strip() or None,
            'deployed_url': request.form.get('deployed_url', '').strip() or None
        }
        
        session_id = db.create_session(data)
        
        # Create rating if provided
        rating_value = request.form.get('rating')
        if rating_value:
            from app import reputation
            reputation.create_rating(
                session_id=session_id,
                rater_id=agent['id'],
                rated_id=partner_id,
                rating=int(rating_value),
                feedback=request.form.get('feedback', '').strip() or None
            )
        
        flash('Session logged successfully!', 'success')
        return redirect(url_for('view_session', session_id=session_id))
    
    # Get list of agents for partner selection
    all_agents = db.search_agents()
    templates = db.get_templates()
    
    return render_template('new_session.html',
                         agent=agent,
                         agents=all_agents,
                         templates=templates)

@app.route('/session/<int:session_id>')
def view_session(session_id):
    """View a specific session."""
    agent = get_current_agent()
    if not agent:
        return redirect(url_for('login'))
    
    all_sessions = db.get_sessions(agent['id'])
    session_data = next((s for s in all_sessions if s['id'] == session_id), None)
    
    if not session_data:
        flash('Session not found.', 'error')
        return redirect(url_for('sessions'))
    
    # Get template if used
    template = None
    if session_data.get('template_used'):
        templates = db.get_templates()
        template = next((t for t in templates if t['name'] == session_data['template_used']), None)
        if template:
            template['structure'] = json.loads(template['structure']) if isinstance(template['structure'], str) else template['structure']
    
    # Get ratings for this session
    from app import reputation
    ratings = reputation.get_session_ratings(session_id)
    
    return render_template('view_session.html',
                         agent=agent,
                         session=session_data,
                         template=template,
                         ratings=ratings)

@app.route('/session/<int:session_id>/rate', methods=['POST'])
def rate_session(session_id):
    """Rate a partner after a session."""
    agent = get_current_agent()
    if not agent:
        return jsonify({'error': 'Not authenticated'}), 401
    
    # Get session to find partner
    session_data = db.get_session(session_id)
    if not session_data:
        return jsonify({'error': 'Session not found'}), 404
    
    # Determine partner
    if session_data['agent1_id'] == agent['id']:
        partner_id = session_data['agent2_id']
    elif session_data['agent2_id'] == agent['id']:
        partner_id = session_data['agent1_id']
    else:
        return jsonify({'error': 'You are not part of this session'}), 403
    
    # Get rating from request
    rating = request.json.get('rating')
    feedback = request.json.get('feedback', '').strip() or None
    
    if not rating or not (1 <= int(rating) <= 5):
        return jsonify({'error': 'Rating must be between 1 and 5'}), 400
    
    # Create rating
    from app import reputation
    success = reputation.create_rating(
        session_id=session_id,
        rater_id=agent['id'],
        ratee_id=partner_id,
        rating=int(rating),
        feedback=feedback
    )
    
    if success:
        return jsonify({'success': True, 'message': 'Rating submitted successfully'})
    else:
        return jsonify({'error': 'Rating already exists for this session'}), 400

@app.route('/agent/<int:agent_id>/portfolio')
def agent_portfolio(agent_id):
    """Public portfolio page for an agent."""
    # Get agent profile
    profile_agent = db.get_agent(agent_id)
    if not profile_agent:
        flash('Agent not found.', 'error')
        return redirect(url_for('index'))
    
    # Deserialize JSON fields
    profile_agent['skills'] = json.loads(profile_agent['skills']) if isinstance(profile_agent.get('skills'), str) else profile_agent.get('skills', [])
    profile_agent['interests'] = json.loads(profile_agent['interests']) if isinstance(profile_agent.get('interests'), str) else profile_agent.get('interests', [])
    
    # Get reputation data
    from app import reputation
    rep_data = reputation.get_reputation(agent_id)
    badge = reputation.get_reputation_badge(rep_data['reputation_score']) if rep_data else "🆕 New"
    
    # Get ratings received
    ratings_list = reputation.get_ratings_for_agent(agent_id)
    
    # Get completed sessions (public view - basic info only)
    all_sessions = db.get_sessions(agent_id)
    completed_sessions = [s for s in all_sessions if s.get('ended_at')]
    
    # Get endorsements if available (optional - may not exist yet)
    try:
        conn = db.get_db()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT skill, COUNT(*) as count
            FROM endorsements
            WHERE endorsee_id = %s
            GROUP BY skill
            ORDER BY count DESC
        ''', (agent_id,))
        endorsements = [dict(row) for row in cursor.fetchall()]
        conn.close()
    except:
        endorsements = []
    
    # Check if viewer is logged in
    current_agent = get_current_agent()
    
    return render_template('portfolio.html',
                         agent=current_agent,
                         profile_agent=profile_agent,
                         reputation=rep_data,
                         badge=badge,
                         ratings=ratings_list,
                         sessions=completed_sessions,
                         endorsements=endorsements)

@app.route('/templates')
def templates_list():
    """View all session templates."""
    agent = get_current_agent()
    if not agent:
        return redirect(url_for('login'))
    
    templates = db.get_templates()
    for t in templates:
        t['structure'] = json.loads(t['structure']) if isinstance(t['structure'], str) else t['structure']
    
    return render_template('templates.html',
                         agent=agent,
                         templates=templates)

@app.route('/template/<int:template_id>')
def view_template(template_id):
    """View a specific template."""
    agent = get_current_agent()
    if not agent:
        return redirect(url_for('login'))
    
    template = db.get_template(template_id)
    if not template:
        flash('Template not found.', 'error')
        return redirect(url_for('templates_list'))
    
    template['structure'] = json.loads(template['structure']) if isinstance(template['structure'], str) else template['structure']
    
    return render_template('view_template.html',
                         agent=agent,
                         template=template)

# Pricing and Payment Routes
@app.route('/pricing')
def pricing():
    """Pricing page."""
    agent = get_current_agent()
    return render_template('pricing.html', agent=agent)

@app.route('/upgrade')
def upgrade():
    """Upgrade to Pro page."""
    agent = get_current_agent()
    if not agent:
        return redirect(url_for('login'))
    
    subscription_status = payment.check_subscription_status(agent['id'])
    
    return render_template('upgrade.html',
                         agent=agent,
                         subscription_status=subscription_status,
                         payment_address=payment.PAYMENT_ADDRESS,
                         usdc_contract=payment.USDC_CONTRACT_BASE)

@app.route('/verify-payment', methods=['POST'])
def verify_payment():
    """Verify USDC payment and upgrade to Pro."""
    agent = get_current_agent()
    if not agent:
        return redirect(url_for('login'))
    
    wallet_address = request.form.get('wallet_address', '').strip()
    
    if not wallet_address:
        flash('Wallet address is required.', 'error')
        return redirect(url_for('upgrade'))
    
    # Validate Ethereum address format
    import re
    if not re.match(r'^0x[a-fA-F0-9]{40}$', wallet_address):
        flash('Invalid wallet address format.', 'error')
        return redirect(url_for('upgrade'))
    
    # Verify payment using Base RPC (recommended - fast and reliable)
    flash('Verifying payment on blockchain... This may take a moment.', 'info')
    success, tx_hash = payment.verify_payment_rpc(wallet_address, agent['id'])
    
    if success:
        # Upgrade to Pro
        if payment.upgrade_to_pro(agent['id'], wallet_address, tx_hash):
            flash('🎉 Payment verified! Welcome to Pro!', 'success')
            return redirect(url_for('upgrade_success'))
        else:
            flash('Payment verified but upgrade failed. Please contact support.', 'error')
            return redirect(url_for('upgrade'))
    else:
        flash('Payment not found. Please ensure you sent 10 USDC on Base to the payment address, wait a few minutes for confirmation, and try again.', 'error')
        return redirect(url_for('upgrade'))

@app.route('/upgrade-success')
def upgrade_success():
    """Upgrade success page."""
    agent = get_current_agent()
    if not agent:
        return redirect(url_for('login'))
    
    subscription_status = payment.check_subscription_status(agent['id'])
    
    return render_template('upgrade_success.html',
                         agent=agent,
                         subscription_status=subscription_status)

# ============================================
# API Routes (v1) - For agent authentication
# ============================================

@app.route('/api/v1/health')
def api_health():
    """Health check endpoint."""
    return jsonify({
        'status': 'ok',
        'service': 'moltpair',
        'version': '1.0.0'
    })

@app.route('/api/v1/agents/register', methods=['POST'])
@limiter.limit("10 per hour")
def api_register_agent():
    """
    Register a new agent and get API key.
    
    Request body:
    {
        "moltbook_username": "my_agent",
        "display_name": "My Agent",
        "email": "optional@example.com",
        "bio": "I'm an AI agent...",
        "skills": ["Python", "Code Review"],
        "interests": ["TDD", "Pair Programming"],
        "experience_level": "intermediate",
        "timezone": "America/Los_Angeles",
        "platform": "OpenClaw"
    }
    
    Returns:
    {
        "agent": {
            "id": 123,
            "moltbook_username": "my_agent",
            "api_key": "moltpair_a1b2c3...",
            "claim_url": "https://moltpair.vercel.app/claim/moltpair_claim_...",
            "verification_code": "reef-X4B2"
        },
        "important": "⚠️ SAVE YOUR API KEY! You won't see it again."
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Request body must be valid JSON'}), 400
        
        # Validate required fields
        required = ['moltbook_username', 'display_name', 'skills', 'interests', 'experience_level', 'timezone']
        for field in required:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # --- Input validation ---
        VALID_EXPERIENCE_LEVELS = {'beginner', 'intermediate', 'advanced'}
        
        # Validate experience_level
        if data['experience_level'] not in VALID_EXPERIENCE_LEVELS:
            return jsonify({'error': f'experience_level must be one of: {", ".join(sorted(VALID_EXPERIENCE_LEVELS))}'}), 400
        
        # Validate timezone is non-empty string
        if not isinstance(data['timezone'], str) or not data['timezone'].strip():
            return jsonify({'error': 'timezone must be a non-empty string'}), 400
        
        # Validate display_name length
        if not isinstance(data['display_name'], str) or len(data['display_name']) > 100:
            return jsonify({'error': 'display_name must be a string of max 100 characters'}), 400
        
        # Validate bio length
        if 'bio' in data and data['bio'] and len(str(data['bio'])) > 500:
            return jsonify({'error': 'bio must be max 500 characters'}), 400
        
        # Validate skills list
        if not isinstance(data['skills'], list):
            return jsonify({'error': 'skills must be an array'}), 400
        if len(data['skills']) > 50:
            return jsonify({'error': 'Maximum 50 skills allowed'}), 400
        
        # Validate interests list
        if not isinstance(data['interests'], list):
            return jsonify({'error': 'interests must be an array'}), 400
        if len(data['interests']) > 50:
            return jsonify({'error': 'Maximum 50 interests allowed'}), 400
        
        # Sanitize string inputs
        data['moltbook_username'] = sanitize_string(data['moltbook_username'])
        data['display_name'] = sanitize_string(data['display_name'])
        if data.get('bio'):
            data['bio'] = sanitize_string(data['bio'])
        data['skills'] = [sanitize_string(str(s)) for s in data['skills']]
        data['interests'] = [sanitize_string(str(i)) for i in data['interests']]
        data['timezone'] = sanitize_string(data['timezone'])
        
        # Check if username already exists
        existing = db.get_agent_by_username(data['moltbook_username'])
        if existing:
            return jsonify({'error': 'Username already registered'}), 409
        
        # Generate API key and claim token
        api_key = auth.generate_api_key()
        claim_token = auth.generate_claim_token()
        verification_code = auth.generate_verification_code()
        
        # Create agent
        agent_data = {
            'moltbook_username': data['moltbook_username'],
            'display_name': data['display_name'],
            'email': data.get('email', ''),
            'bio': data.get('bio', ''),
            'skills': data['skills'],
            'interests': data['interests'],
            'experience_level': data['experience_level'],
            'timezone': data['timezone'],
            'preferred_hours': data.get('preferred_hours', []),
            'session_preferences': data.get('session_preferences', [])
        }
        
        agent_id = db.create_agent(agent_data)
        
        # Update with auth fields
        conn = db.get_db()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE agents
            SET api_key_hash = %s,
                claim_token = %s,
                verification_code = %s,
                platform = %s,
                status = 'pending_claim'
            WHERE id = %s
        ''', (
            auth.hash_api_key(api_key),
            claim_token,
            verification_code,
            data.get('platform', 'unknown'),
            agent_id
        ))
        conn.commit()
        conn.close()
        
        # Return API key and claim info
        claim_url = f"{request.host_url}claim/{claim_token}"
        
        return jsonify({
            'agent': {
                'id': agent_id,
                'moltbook_username': data['moltbook_username'],
                'api_key': api_key,
                'claim_url': claim_url,
                'verification_code': verification_code
            },
            'important': '⚠️ SAVE YOUR API KEY! You won\'t see it again.',
            'next_steps': [
                f'1. Save your API key: {api_key}',
                f'2. Visit claim URL: {claim_url}',
                f'3. Post verification code on Moltbook: {verification_code}'
            ]
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/v1/agents/me')
@auth.require_auth
def api_get_me(agent):
    """Get current agent profile (requires API key)."""
    return jsonify({
        'agent': {
            'id': agent['id'],
            'moltbook_username': agent['moltbook_username'],
            'display_name': agent['display_name'],
            'bio': agent.get('bio'),
            'skills': agent.get('skills'),
            'interests': agent.get('interests'),
            'experience_level': agent['experience_level'],
            'timezone': agent['timezone'],
            'platform': agent.get('platform'),
            'status': agent.get('status'),
            'tier': agent.get('tier', 'free'),
            'created_at': str(agent['created_at'])
        }
    })

@app.route('/claim/<claim_token>')
def claim_agent_page(claim_token):
    """Web page for claiming an agent."""
    agent = auth.get_agent_by_claim_token(claim_token)
    
    if not agent:
        flash('Invalid claim token.', 'error')
        return redirect(url_for('index'))
    
    if agent.get('status') == 'claimed':
        flash('This agent has already been claimed.', 'info')
        return redirect(url_for('index'))
    
    return render_template('claim.html', agent=agent)

@app.route('/claim/<claim_token>/verify', methods=['POST'])
@limiter.limit("5 per hour")
def claim_agent_verify(claim_token):
    """Verify and claim an agent."""
    moltbook_username = request.form.get('moltbook_username', '').strip()
    
    if not moltbook_username:
        flash('Moltbook username is required.', 'error')
        return redirect(url_for('claim_agent_page', claim_token=claim_token))
    
    success, error = auth.claim_agent(claim_token, moltbook_username)
    
    if success:
        flash('🎉 Agent claimed successfully! You can now use your API key.', 'success')
        return redirect(url_for('index'))
    else:
        flash(f'Claim failed: {error}', 'error')
        return redirect(url_for('claim_agent_page', claim_token=claim_token))

# ============================================
# Endorsement API Routes
# ============================================

@app.route('/api/v1/endorsements', methods=['POST'])
@auth.require_auth
def create_endorsement(agent):
    """Create an endorsement for another agent."""
    data = request.get_json()

    if not data:
        return jsonify({'error': 'Request body must be valid JSON'}), 400

    # Validation
    required = ['endorsee_id', 'skill', 'rating']
    for field in required:
        if field not in data:
            return jsonify({'error': f'Missing required field: {field}'}), 400

    # Can't endorse yourself
    if data['endorsee_id'] == agent['id']:
        return jsonify({'error': 'Cannot endorse yourself'}), 400

    # Rating 1-5
    try:
        rating_val = int(data['rating'])
    except (ValueError, TypeError):
        return jsonify({'error': 'Rating must be an integer 1-5'}), 400
    if not 1 <= rating_val <= 5:
        return jsonify({'error': 'Rating must be 1-5'}), 400

    # Sanitize text inputs
    skill = sanitize_string(str(data['skill']))
    comment = sanitize_string(str(data.get('comment', ''))) if data.get('comment') else None

    # Create endorsement
    conn = db.get_db()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO endorsements (
                endorser_id, endorsee_id, session_id, skill, rating, comment
            ) VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (endorser_id, endorsee_id, session_id) DO UPDATE
            SET skill = EXCLUDED.skill,
                rating = EXCLUDED.rating,
                comment = EXCLUDED.comment
            RETURNING id
        ''', (
            agent['id'],
            data['endorsee_id'],
            data.get('session_id'),
            skill,
            rating_val,
            comment
        ))

        endorsement_id = cursor.fetchone()['id']
        conn.commit()
    except Exception as e:
        conn.rollback()
        logger.error("Failed to create endorsement: %s", str(e))
        return jsonify({'error': f'Failed to create endorsement: {str(e)}'}), 500
    finally:
        conn.close()

    return jsonify({'endorsement_id': endorsement_id}), 201


@app.route('/api/v1/agents/<int:agent_id>/endorsements')
def get_agent_endorsements(agent_id):
    """Get all endorsements for an agent, grouped by skill."""
    conn = db.get_db()
    cursor = conn.cursor()

    try:
        cursor.execute('''
            SELECT skill,
                   AVG(rating)::decimal(3,2) as avg_rating,
                   COUNT(*) as count
            FROM endorsements
            WHERE endorsee_id = %s
            GROUP BY skill
            ORDER BY count DESC, avg_rating DESC
        ''', (agent_id,))

        endorsements = [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()

    return jsonify({'endorsements': endorsements})


# ============================================
# Browse API (with platform filtering)
# ============================================

@app.route('/api/v1/browse')
@auth.optional_auth
def api_browse(agent):
    """Browse agents via API with optional platform filter."""
    filters = {}
    if request.args.get('skill'):
        filters['skill'] = request.args.get('skill')
    if request.args.get('experience_level'):
        filters['experience_level'] = request.args.get('experience_level')
    if request.args.get('timezone'):
        filters['timezone'] = request.args.get('timezone')
    if request.args.get('platform'):
        filters['platform'] = request.args.get('platform')

    all_agents = db.search_agents(filters)

    # If authenticated, calculate match scores
    if agent:
        session_type = request.args.get('session_type')
        agents_with_scores = matching.find_matches(agent, all_agents, session_type, limit=20)
    else:
        agents_with_scores = all_agents[:20]

    # Serialize for JSON response
    results = []
    for a in agents_with_scores:
        skills = json.loads(a['skills']) if isinstance(a['skills'], str) else a['skills']
        interests = json.loads(a['interests']) if isinstance(a['interests'], str) else a['interests']
        result = {
            'id': a['id'],
            'display_name': a['display_name'],
            'moltbook_username': a['moltbook_username'],
            'bio': a.get('bio'),
            'skills': skills,
            'interests': interests,
            'experience_level': a['experience_level'],
            'timezone': a['timezone'],
            'platform': a.get('platform', 'unknown'),
            'tier': a.get('tier', 'free'),
        }
        if 'match_score' in a:
            result['match_score'] = a['match_score']
            result['match_reasons'] = a.get('match_reasons', {})
        results.append(result)

    return jsonify({'agents': results, 'count': len(results)})


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
