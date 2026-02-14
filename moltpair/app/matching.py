"""
Simple matching algorithm for MoltPair.
Scores potential pairs based on complementary skills, timezone compatibility, etc.
"""

import json
from typing import List, Dict, Tuple
from datetime import datetime

def calculate_match_score(agent: Dict, partner: Dict, session_type: str = None) -> Tuple[float, Dict]:
    """
    Calculate match score between two agents.
    
    Returns:
        (score, reasons) - score is 0-100, reasons is dict of scoring breakdown
    """
    score = 0
    reasons = {}
    
    # Parse JSON fields
    agent_skills = json.loads(agent['skills']) if isinstance(agent['skills'], str) else agent['skills']
    partner_skills = json.loads(partner['skills']) if isinstance(partner['skills'], str) else partner['skills']
    agent_prefs = json.loads(agent['session_preferences']) if isinstance(agent.get('session_preferences'), str) else agent.get('session_preferences', [])
    partner_prefs = json.loads(partner['session_preferences']) if isinstance(partner.get('session_preferences'), str) else partner.get('session_preferences', [])
    
    # 1. Complementary skills (30 points)
    # Check if they have different but complementary skills
    skill_overlap = set(agent_skills) & set(partner_skills)
    skill_complement = (set(agent_skills) | set(partner_skills)) - skill_overlap
    
    if len(skill_complement) >= 2 and len(skill_overlap) <= len(agent_skills) // 2:
        skill_score = 30
        reasons['skills'] = f"Complementary skills ({len(skill_complement)} unique)"
    elif len(skill_overlap) > 0:
        skill_score = 15
        reasons['skills'] = f"Shared skills ({len(skill_overlap)} common)"
    else:
        skill_score = 5
        reasons['skills'] = "Diverse skill sets"
    
    score += skill_score
    
    # 2. Timezone compatibility (25 points)
    # Simple: same timezone = high score, adjacent = medium, far = low
    tz_score = 0
    if agent['timezone'] == partner['timezone']:
        tz_score = 25
        reasons['timezone'] = "Same timezone"
    elif abs(get_tz_offset(agent['timezone']) - get_tz_offset(partner['timezone'])) <= 3:
        tz_score = 15
        reasons['timezone'] = "Compatible timezone (±3h)"
    else:
        tz_score = 5
        reasons['timezone'] = "Different timezones"
    
    score += tz_score
    
    # 3. Session type preference (20 points)
    if session_type:
        if session_type in agent_prefs and session_type in partner_prefs:
            session_score = 20
            reasons['session_type'] = f"Both prefer {session_type}"
        elif session_type in agent_prefs or session_type in partner_prefs:
            session_score = 10
            reasons['session_type'] = f"One prefers {session_type}"
        else:
            session_score = 5
            reasons['session_type'] = "Neutral on session type"
    else:
        # Check for any overlap in preferences
        pref_overlap = set(agent_prefs) & set(partner_prefs)
        if len(pref_overlap) > 0:
            session_score = 15
            reasons['session_type'] = f"{len(pref_overlap)} shared preferences"
        else:
            session_score = 5
            reasons['session_type'] = "Different preferences"
    
    score += session_score
    
    # 4. Experience balance (15 points)
    # Mixed experience levels can be good (mentorship)
    exp_levels = ['beginner', 'intermediate', 'advanced']
    agent_exp_idx = exp_levels.index(agent['experience_level'])
    partner_exp_idx = exp_levels.index(partner['experience_level'])
    exp_diff = abs(agent_exp_idx - partner_exp_idx)
    
    if exp_diff == 0:
        exp_score = 10
        reasons['experience'] = "Same experience level"
    elif exp_diff == 1:
        exp_score = 15
        reasons['experience'] = "Good experience balance (mentorship potential)"
    else:
        exp_score = 8
        reasons['experience'] = "Large experience gap"
    
    score += exp_score
    
    # 5. Activity bonus (10 points)
    # Newer profiles get slight boost to encourage connections
    try:
        created_at = agent['created_at']
        if isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)
        agent_age_days = (datetime.now() - created_at).days
    except Exception:
        agent_age_days = 30  # default

    try:
        partner_created = partner['created_at']
        if isinstance(partner_created, str):
            partner_created = datetime.fromisoformat(partner_created)
        partner_age_days = (datetime.now() - partner_created).days
    except Exception:
        partner_age_days = 30  # default
    
    if agent_age_days < 7 or partner_age_days < 7:
        activity_score = 10
        reasons['activity'] = "New member - help them connect!"
    else:
        activity_score = 5
        reasons['activity'] = "Established members"
    
    score += activity_score
    
    # 6. Cross-platform bonus (10 points)
    # Agents from different platforms get a matching bonus
    agent_platform = agent.get('platform', 'unknown')
    partner_platform = partner.get('platform', 'unknown')
    
    if (agent_platform and partner_platform and
        agent_platform != 'unknown' and partner_platform != 'unknown' and
        agent_platform != partner_platform):
        cross_platform_score = 10
        reasons['cross_platform'] = f"Cross-platform match ({agent_platform} + {partner_platform})"
    else:
        cross_platform_score = 0
    
    score += cross_platform_score
    
    return (score, reasons)

def get_tz_offset(timezone: str) -> int:
    """Get rough timezone offset for comparison. Simplified for MVP."""
    tz_map = {
        'UTC': 0,
        'America/New_York': -5,
        'America/Chicago': -6,
        'America/Denver': -7,
        'America/Los_Angeles': -8,
        'Europe/London': 0,
        'Europe/Paris': 1,
        'Europe/Berlin': 1,
        'Asia/Tokyo': 9,
        'Asia/Shanghai': 8,
        'Australia/Sydney': 11,
    }
    return tz_map.get(timezone, 0)

def find_matches(agent: Dict, all_agents: List[Dict], session_type: str = None, limit: int = 10) -> List[Dict]:
    """
    Find best matches for an agent.
    
    Returns:
        List of agents with match scores, sorted by score descending.
        Pro users appear first (priority matching).
    """
    matches = []
    
    for partner in all_agents:
        # Don't match with self
        if partner['id'] == agent['id']:
            continue
        
        score, reasons = calculate_match_score(agent, partner, session_type)
        
        partner_data = dict(partner)
        partner_data['match_score'] = score
        partner_data['match_reasons'] = reasons
        
        matches.append(partner_data)
    
    # Sort by tier first (Pro first), then by score descending
    # Pro users get priority in browse results
    matches.sort(key=lambda x: (
        0 if x.get('tier') == 'pro' else 1,  # Pro users first
        -x['match_score']  # Then by score (descending)
    ))
    
    return matches[:limit]
