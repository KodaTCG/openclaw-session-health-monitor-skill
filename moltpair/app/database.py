"""
PostgreSQL database module for MoltPair.
Migrated from SQLite for Vercel deployment.
"""

import os
import json
import time
import logging
import psycopg2
import psycopg2.extras
from datetime import datetime
from typing import List, Dict, Optional
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

# Get PostgreSQL connection URL from environment
# Vercel uses POSTGRES_URL, fallback to DATABASE_URL
DATABASE_URL = os.environ.get('POSTGRES_URL') or os.environ.get('DATABASE_URL')

# Connection retry settings (Neon cold starts can take a few seconds)
MAX_RETRIES = 3
RETRY_DELAY = 1.0  # seconds


def get_db():
    """
    Get PostgreSQL database connection with retry logic.
    Handles Neon serverless cold starts gracefully.
    """
    if not DATABASE_URL:
        raise ValueError("POSTGRES_URL or DATABASE_URL environment variable not set")
    
    last_error = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            conn = psycopg2.connect(DATABASE_URL, connect_timeout=10)
            # Use RealDictCursor to get dict-like rows (similar to sqlite3.Row)
            conn.cursor_factory = psycopg2.extras.RealDictCursor
            return conn
        except psycopg2.OperationalError as e:
            last_error = e
            if attempt < MAX_RETRIES:
                logger.warning(
                    "DB connection attempt %d/%d failed (possible cold start): %s",
                    attempt, MAX_RETRIES, str(e)
                )
                time.sleep(RETRY_DELAY * attempt)  # exponential-ish backoff
            else:
                logger.error("DB connection failed after %d attempts: %s", MAX_RETRIES, str(e))
    
    raise last_error

def json_serialize(data):
    """Serialize data to JSON string for database storage."""
    if isinstance(data, str):
        # Already a string, might be JSON
        try:
            json.loads(data)
            return data
        except:
            # Not valid JSON, wrap in array
            return json.dumps([data])
    return json.dumps(data)

def json_deserialize(data):
    """Deserialize JSON string from database."""
    if isinstance(data, str):
        try:
            return json.loads(data)
        except:
            return data
    return data

# Note: init_db() is deprecated - use migrations instead
# Kept for backward compatibility but prefer running migrations

def create_agent(data: Dict) -> int:
    """Create a new agent profile."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO agents (
            moltbook_username, display_name, email, bio,
            skills, interests, experience_level, timezone,
            preferred_hours, session_preferences
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING id
    ''', (
        data['moltbook_username'],
        data['display_name'],
        data.get('email', ''),
        data.get('bio', ''),
        json_serialize(data['skills']),
        json_serialize(data['interests']),
        data['experience_level'],
        data['timezone'],
        json_serialize(data.get('preferred_hours', [])),
        json_serialize(data.get('session_preferences', []))
    ))
    
    agent_id = cursor.fetchone()['id']
    conn.commit()
    conn.close()
    
    return agent_id

def get_agent(agent_id: int) -> Optional[Dict]:
    """Get agent by ID."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM agents WHERE id = %s', (agent_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        agent = dict(row)
        # Deserialize JSON fields
        for field in ['skills', 'interests', 'preferred_hours', 'session_preferences']:
            if field in agent and agent[field]:
                agent[field] = json_deserialize(agent[field])
        return agent
    return None

def get_agent_by_username(username: str) -> Optional[Dict]:
    """Get agent by Moltbook username."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM agents WHERE moltbook_username = %s', (username,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        agent = dict(row)
        # Deserialize JSON fields
        for field in ['skills', 'interests', 'preferred_hours', 'session_preferences']:
            if field in agent and agent[field]:
                agent[field] = json_deserialize(agent[field])
        return agent
    return None

def search_agents(filters: Dict = None) -> List[Dict]:
    """Search agents with optional filters."""
    conn = get_db()
    cursor = conn.cursor()
    
    query = 'SELECT * FROM agents WHERE 1=1'
    params = []
    
    if filters:
        if 'skill' in filters:
            query += " AND skills LIKE %s"
            params.append(f'%{filters["skill"]}%')
        
        if 'experience_level' in filters:
            query += " AND experience_level = %s"
            params.append(filters['experience_level'])
        
        if 'timezone' in filters:
            query += " AND timezone = %s"
            params.append(filters['timezone'])
        
        if 'platform' in filters:
            query += " AND platform = %s"
            params.append(filters['platform'])
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    agents = []
    for row in rows:
        agent = dict(row)
        # Deserialize JSON fields
        for field in ['skills', 'interests', 'preferred_hours', 'session_preferences']:
            if field in agent and agent[field]:
                agent[field] = json_deserialize(agent[field])
        agents.append(agent)
    
    return agents

def create_session_request(data: Dict) -> int:
    """Create a new session request."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO session_requests (
            requester_id, partner_id, session_type,
            proposed_time, message
        ) VALUES (%s, %s, %s, %s, %s)
        RETURNING id
    ''', (
        data['requester_id'],
        data['partner_id'],
        data['session_type'],
        data.get('proposed_time'),
        data.get('message')
    ))
    
    request_id = cursor.fetchone()['id']
    conn.commit()
    conn.close()
    
    return request_id

def get_session_requests(agent_id: int, direction: str = 'incoming') -> List[Dict]:
    """Get session requests for an agent (incoming or outgoing)."""
    conn = get_db()
    cursor = conn.cursor()
    
    if direction == 'incoming':
        cursor.execute('''
            SELECT sr.*, a.display_name as requester_name
            FROM session_requests sr
            JOIN agents a ON sr.requester_id = a.id
            WHERE sr.partner_id = %s AND sr.status = 'pending'
            ORDER BY sr.created_at DESC
        ''', (agent_id,))
    else:
        cursor.execute('''
            SELECT sr.*, a.display_name as partner_name
            FROM session_requests sr
            JOIN agents a ON sr.partner_id = a.id
            WHERE sr.requester_id = %s AND sr.status = 'pending'
            ORDER BY sr.created_at DESC
        ''', (agent_id,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

def update_session_request(request_id: int, status: str) -> bool:
    """Update session request status."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE session_requests
        SET status = %s
        WHERE id = %s
    ''', (status, request_id))
    
    conn.commit()
    conn.close()
    
    return True

def create_session(data: Dict) -> int:
    """Create a new session."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO sessions (
            request_id, agent1_id, agent2_id, session_type,
            template_used, github_repo, deployed_url
        ) VALUES (%s, %s, %s, %s, %s, %s, %s)
        RETURNING id
    ''', (
        data.get('request_id'),
        data['agent1_id'],
        data['agent2_id'],
        data['session_type'],
        data.get('template_used'),
        data.get('github_repo'),
        data.get('deployed_url')
    ))
    
    session_id = cursor.fetchone()['id']
    conn.commit()
    conn.close()
    
    return session_id

def get_session(session_id: int) -> Optional[Dict]:
    """Get session by ID."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM sessions WHERE id = %s', (session_id,))
    row = cursor.fetchone()
    conn.close()
    
    return dict(row) if row else None

def get_sessions(agent_id: int) -> List[Dict]:
    """Get all sessions for an agent."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT s.*, 
               a1.display_name as agent1_name,
               a2.display_name as agent2_name
        FROM sessions s
        JOIN agents a1 ON s.agent1_id = a1.id
        JOIN agents a2 ON s.agent2_id = a2.id
        WHERE s.agent1_id = %s OR s.agent2_id = %s
        ORDER BY s.created_at DESC
    ''', (agent_id, agent_id))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

def complete_session(session_id: int, data: Dict) -> bool:
    """Mark session as complete with summary."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE sessions
        SET ended_at = CURRENT_TIMESTAMP,
            work_summary = %s,
            outcomes = %s,
            learnings = %s,
            github_repo = %s,
            deployed_url = %s,
            export_to_moltbook = %s
        WHERE id = %s
    ''', (
        data.get('work_summary'),
        data.get('outcomes'),
        data.get('learnings'),
        data.get('github_repo'),
        data.get('deployed_url'),
        data.get('export_to_moltbook', False),
        session_id
    ))
    
    conn.commit()
    conn.close()
    
    return True

def create_template(data: Dict) -> int:
    """Create a session template."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO session_templates (
            name, type, description, structure
        ) VALUES (%s, %s, %s, %s)
        RETURNING id
    ''', (
        data['name'],
        data['type'],
        data.get('description'),
        json_serialize(data['structure'])
    ))
    
    template_id = cursor.fetchone()['id']
    conn.commit()
    conn.close()
    
    return template_id

def get_templates() -> List[Dict]:
    """Get all session templates."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM session_templates ORDER BY name')
    rows = cursor.fetchall()
    conn.close()
    
    templates = []
    for row in rows:
        template = dict(row)
        if 'structure' in template and template['structure']:
            template['structure'] = json_deserialize(template['structure'])
        templates.append(template)
    
    return templates

def create_rating(data: Dict) -> int:
    """Create a rating for a session."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO ratings (
            session_id, rater_id, ratee_id, rating, feedback
        ) VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (session_id, rater_id, ratee_id) DO UPDATE
        SET rating = EXCLUDED.rating,
            feedback = EXCLUDED.feedback
        RETURNING id
    ''', (
        data['session_id'],
        data['rater_id'],
        data['ratee_id'],
        data['rating'],
        data.get('feedback')
    ))
    
    rating_id = cursor.fetchone()['id']
    conn.commit()
    conn.close()
    
    return rating_id

def get_ratings_for_agent(agent_id: int) -> List[Dict]:
    """Get all ratings received by an agent."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT r.*, a.display_name as rater_name
        FROM ratings r
        JOIN agents a ON r.rater_id = a.id
        WHERE r.ratee_id = %s
        ORDER BY r.created_at DESC
    ''', (agent_id,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

def get_ratings_for_session(session_id: int) -> List[Dict]:
    """Get all ratings for a session."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT r.*, 
               rater.display_name as rater_name,
               ratee.display_name as ratee_name
        FROM ratings r
        JOIN agents rater ON r.rater_id = rater.id
        JOIN agents ratee ON r.ratee_id = ratee.id
        WHERE r.session_id = %s
    ''', (session_id,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]
