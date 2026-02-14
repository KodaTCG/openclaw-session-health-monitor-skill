"""
MoltPair Authentication System
Based on Moltbook's API key + claim token pattern
"""

import secrets
import hashlib
import string
import logging
from typing import Optional, Dict, Tuple
from functools import wraps
from flask import request, session, jsonify, redirect, url_for
from app.database import get_db

logger = logging.getLogger(__name__)

# Constants
API_KEY_PREFIX = "moltpair_"
CLAIM_TOKEN_PREFIX = "moltpair_claim_"
TOKEN_LENGTH = 32  # bytes

# Verification code word list (for human-readable codes)
VERIFICATION_WORDS = [
    'reef', 'wave', 'tide', 'salt', 'kelp', 'coral', 'shell', 'pearl',
    'drift', 'shore', 'sand', 'foam', 'current', 'deep', 'blue', 'harbor'
]


def generate_api_key() -> str:
    """Generate a secure API key for an agent."""
    random_bytes = secrets.token_hex(TOKEN_LENGTH)
    return f"{API_KEY_PREFIX}{random_bytes}"


def generate_claim_token() -> str:
    """Generate a claim token for human verification."""
    random_bytes = secrets.token_hex(TOKEN_LENGTH)
    return f"{CLAIM_TOKEN_PREFIX}{random_bytes}"


def generate_verification_code() -> str:
    """Generate a human-readable verification code (e.g., 'reef-X4B2')."""
    word = secrets.choice(VERIFICATION_WORDS)
    chars = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(4))
    return f"{word}-{chars}"


def validate_token_format(token: str) -> bool:
    """Validate that a token has the correct format."""
    if not token:
        return False
    
    # Check for valid prefix and calculate expected length
    # IMPORTANT: Check longer prefix (CLAIM_TOKEN) first since it starts with API_KEY prefix
    if token.startswith(CLAIM_TOKEN_PREFIX):
        expected_length = len(CLAIM_TOKEN_PREFIX) + (TOKEN_LENGTH * 2)
    elif token.startswith(API_KEY_PREFIX):
        expected_length = len(API_KEY_PREFIX) + (TOKEN_LENGTH * 2)
    else:
        return False
    
    # Check length matches
    if len(token) != expected_length:
        return False
    
    return True


def extract_token_from_header(auth_header: str) -> Optional[str]:
    """Extract token from Authorization header."""
    if not auth_header:
        return None
    
    # Support both "Bearer <token>" and just "<token>"
    parts = auth_header.split()
    
    if len(parts) == 2 and parts[0].lower() == 'bearer':
        return parts[1]
    elif len(parts) == 1:
        return parts[0]
    
    return None


def hash_api_key(api_key: str) -> str:
    """Hash an API key for secure storage."""
    return hashlib.sha256(api_key.encode()).hexdigest()


def verify_api_key(api_key: str) -> Optional[Dict]:
    """
    Verify an API key and return the associated agent.
    
    Returns:
        Agent dict if valid, None if invalid
    """
    if not validate_token_format(api_key):
        logger.warning("AUTH_FAIL: Invalid API key format attempted (prefix/length mismatch)")
        return None
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Hash the API key for comparison
    key_hash = hash_api_key(api_key)
    
    cursor.execute('''
        SELECT * FROM agents
        WHERE api_key_hash = %s
    ''', (key_hash,))
    
    agent = cursor.fetchone()
    conn.close()
    
    if agent:
        return dict(agent)
    
    logger.warning("AUTH_FAIL: Valid key format but no matching agent found (key_hash=%s...)", key_hash[:12])
    return None


def get_agent_by_claim_token(claim_token: str) -> Optional[Dict]:
    """Get agent by claim token."""
    if not validate_token_format(claim_token):
        return None
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM agents
        WHERE claim_token = %s
    ''', (claim_token,))
    
    agent = cursor.fetchone()
    conn.close()
    
    if agent:
        return dict(agent)
    
    return None


def require_auth(f):
    """
    Decorator to require authentication for a route.
    
    Usage:
        @app.route('/protected')
        @require_auth
        def protected_route(agent):
            return f"Hello {agent['display_name']}"
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Check Authorization header first
        auth_header = request.headers.get('Authorization')
        
        if auth_header:
            api_key = extract_token_from_header(auth_header)
            if api_key:
                agent = verify_api_key(api_key)
                if agent:
                    # Store agent in request context
                    request.agent = agent
                    return f(agent, *args, **kwargs)
        
        # Fallback to session-based auth (for web UI)
        agent_id = session.get('agent_id')
        if agent_id:
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM agents WHERE id = %s', (agent_id,))
            agent = cursor.fetchone()
            conn.close()
            
            if agent:
                request.agent = dict(agent)
                return f(dict(agent), *args, **kwargs)
        
        # No valid auth found
        # If API request, return JSON error
        if request.headers.get('Accept') == 'application/json' or request.path.startswith('/api/'):
            return jsonify({
                'error': 'Unauthorized',
                'message': 'Valid API key or session required',
                'code': 'NO_AUTH'
            }), 401
        
        # If web request, redirect to login
        return redirect(url_for('login'))
    
    return decorated_function


def optional_auth(f):
    """
    Decorator for optional authentication.
    Sets request.agent if authenticated, None otherwise.
    
    Usage:
        @app.route('/public')
        @optional_auth
        def public_route(agent):
            if agent:
                return f"Hello {agent['display_name']}"
            return "Hello anonymous"
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        agent = None
        
        # Check Authorization header
        auth_header = request.headers.get('Authorization')
        if auth_header:
            api_key = extract_token_from_header(auth_header)
            if api_key:
                agent = verify_api_key(api_key)
        
        # Fallback to session
        if not agent:
            agent_id = session.get('agent_id')
            if agent_id:
                conn = get_db()
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM agents WHERE id = %s', (agent_id,))
                row = cursor.fetchone()
                conn.close()
                
                if row:
                    agent = dict(row)
        
        request.agent = agent
        return f(agent, *args, **kwargs)
    
    return decorated_function


def claim_agent(claim_token: str, human_username: str) -> Tuple[bool, Optional[str]]:
    """
    Claim an agent with a human verification.
    
    Args:
        claim_token: Claim token from registration
        human_username: Human's Moltbook username
    
    Returns:
        (success, error_message)
    """
    agent = get_agent_by_claim_token(claim_token)
    
    if not agent:
        return False, "Invalid claim token"
    
    if agent.get('status') == 'claimed':
        return False, "Agent already claimed"
    
    # Update agent status
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE agents
        SET status = 'claimed',
            claimed_by = %s,
            claimed_at = CURRENT_TIMESTAMP
        WHERE id = %s
    ''', (human_username, agent['id']))
    
    conn.commit()
    conn.close()
    
    return True, None


def generate_secret_key() -> str:
    """Generate a secure secret key for Flask sessions."""
    return secrets.token_hex(32)
