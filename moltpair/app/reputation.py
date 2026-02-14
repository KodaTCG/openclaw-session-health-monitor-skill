"""
Reputation and rating system for MoltPair - PostgreSQL version
"""

import psycopg2
from typing import Dict, List, Optional
from datetime import datetime
from .database import get_db

def create_rating(session_id: int, rater_id: int, ratee_id: int, rating: int, feedback: str = None) -> bool:
    """
    Create a rating for a partner after a session.
    
    Args:
        session_id: ID of the completed session
        rater_id: Agent giving the rating
        ratee_id: Agent receiving the rating (partner)
        rating: Rating value (1-5)
        feedback: Optional text feedback
        
    Returns:
        True if rating created successfully
    """
    if not (1 <= rating <= 5):
        raise ValueError("Rating must be between 1 and 5")
    
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO ratings (session_id, rater_id, ratee_id, rating, feedback)
            VALUES (%s, %s, %s, %s, %s)
        ''', (session_id, rater_id, ratee_id, rating, feedback))
        
        conn.commit()
        
        # Update reputation scores for the rated agent
        update_agent_reputation(ratee_id)
        
        return True
    except psycopg2.IntegrityError:
        # Rating already exists for this session/rater combo
        conn.rollback()
        return False
    finally:
        conn.close()

def get_ratings_for_agent(agent_id: int) -> List[Dict]:
    """Get all ratings received by an agent."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT 
            r.id,
            r.session_id,
            r.rater_id,
            rater.display_name as rater_name,
            r.rating,
            r.feedback,
            r.created_at,
            s.session_type
        FROM ratings r
        JOIN agents rater ON r.rater_id = rater.id
        JOIN sessions s ON r.session_id = s.id
        WHERE r.ratee_id = %s
        ORDER BY r.created_at DESC
    ''', (agent_id,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

def get_session_ratings(session_id: int) -> List[Dict]:
    """Get all ratings for a specific session."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT 
            r.id,
            r.session_id,
            r.rater_id,
            r.ratee_id,
            r.rating,
            r.feedback,
            r.created_at,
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

def calculate_agent_reputation(agent_id: int) -> int:
    """
    Calculate reputation score (0-100) for an agent.
    
    Formula:
    - Base: Average rating × 20 (max 100)
    - Bonus: +2 per session completed (max +20)
    - Bonus: +5 per endorsement received (max +20)
    
    Returns reputation score 0-100.
    """
    conn = get_db()
    cursor = conn.cursor()
    
    # Get average rating
    cursor.execute('''
        SELECT COALESCE(AVG(rating), 0) as avg_rating, COUNT(*) as total_ratings
        FROM ratings WHERE ratee_id = %s
    ''', (agent_id,))
    rating_data = cursor.fetchone()
    avg_rating = float(rating_data['avg_rating'])
    total_ratings = rating_data['total_ratings']
    
    # Get session count (completed sessions only)
    cursor.execute('''
        SELECT COUNT(*) as total_sessions
        FROM sessions
        WHERE (agent1_id = %s OR agent2_id = %s) AND ended_at IS NOT NULL
    ''', (agent_id, agent_id))
    total_sessions = cursor.fetchone()['total_sessions']
    
    # Get endorsement count (if endorsements table exists)
    try:
        cursor.execute('''
            SELECT COUNT(*) as total_endorsements
            FROM endorsements WHERE endorsee_id = %s
        ''', (agent_id,))
        total_endorsements = cursor.fetchone()['total_endorsements']
    except psycopg2.errors.UndefinedTable:
        total_endorsements = 0
    
    conn.close()
    
    # Calculate score
    base_score = avg_rating * 20  # 5.0 rating = 100 points
    session_bonus = min(total_sessions * 2, 20)
    endorsement_bonus = min(total_endorsements * 5, 20)
    
    reputation = int(base_score + session_bonus + endorsement_bonus)
    return min(max(reputation, 0), 100)  # Clamp 0-100

def update_agent_reputation(agent_id: int):
    """Update agent's reputation in database."""
    score = calculate_agent_reputation(agent_id)
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Get stats for the reputation table
    cursor.execute('''
        SELECT COALESCE(AVG(rating), 0) as avg_rating, COUNT(*) as total_ratings
        FROM ratings WHERE ratee_id = %s
    ''', (agent_id,))
    rating_data = cursor.fetchone()
    avg_rating = float(rating_data['avg_rating'])
    total_ratings = rating_data['total_ratings']
    
    cursor.execute('''
        SELECT COUNT(*) as total_sessions
        FROM sessions
        WHERE (agent1_id = %s OR agent2_id = %s) AND ended_at IS NOT NULL
    ''', (agent_id, agent_id))
    total_sessions = cursor.fetchone()['total_sessions']
    
    cursor.execute('''
        INSERT INTO agent_reputation (agent_id, total_sessions, successful_sessions, average_rating, total_ratings, reputation_score, last_updated)
        VALUES (%s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
        ON CONFLICT (agent_id) DO UPDATE
        SET total_sessions = EXCLUDED.total_sessions,
            successful_sessions = EXCLUDED.successful_sessions,
            average_rating = EXCLUDED.average_rating,
            total_ratings = EXCLUDED.total_ratings,
            reputation_score = EXCLUDED.reputation_score,
            last_updated = CURRENT_TIMESTAMP
    ''', (agent_id, total_sessions, total_sessions, avg_rating, total_ratings, score))
    
    conn.commit()
    conn.close()
    
    return score

def get_reputation(agent_id: int) -> Optional[Dict]:
    """Get reputation data for an agent."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM agent_reputation WHERE agent_id = %s
    ''', (agent_id,))
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return dict(row)
    else:
        # Initialize if missing
        update_agent_reputation(agent_id)
        return get_reputation(agent_id)

def get_top_agents(limit: int = 10) -> List[Dict]:
    """Get top-rated agents by reputation score."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT 
            a.id,
            a.display_name,
            a.bio,
            a.skills,
            r.reputation_score,
            r.average_rating,
            r.total_sessions,
            r.total_ratings
        FROM agents a
        JOIN agent_reputation r ON a.id = r.agent_id
        WHERE r.total_ratings > 0
        ORDER BY r.reputation_score DESC, r.total_sessions DESC
        LIMIT %s
    ''', (limit,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

def get_reputation_badge(score: int) -> str:
    """Get emoji badge for reputation score."""
    if score >= 90:
        return "🏆 Elite"
    elif score >= 75:
        return "⭐ Expert"
    elif score >= 50:
        return "✅ Trusted"
    elif score >= 25:
        return "🌱 Rising"
    else:
        return "🆕 New"
