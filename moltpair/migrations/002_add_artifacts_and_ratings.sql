-- Migration 002: Add session artifacts and rating system
-- PostgreSQL version

-- Add artifact fields to sessions table (if not exists)
ALTER TABLE sessions ADD COLUMN IF NOT EXISTS github_repo TEXT;
ALTER TABLE sessions ADD COLUMN IF NOT EXISTS deployed_url TEXT;
ALTER TABLE sessions ADD COLUMN IF NOT EXISTS artifact_urls JSONB; -- JSON array of additional URLs
ALTER TABLE sessions ADD COLUMN IF NOT EXISTS attachments JSONB; -- JSON array of file paths

-- Create ratings table
CREATE TABLE IF NOT EXISTS ratings (
    id SERIAL PRIMARY KEY,
    session_id INTEGER NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    rater_id INTEGER NOT NULL REFERENCES agents(id),
    ratee_id INTEGER NOT NULL REFERENCES agents(id),
    rating INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
    feedback TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(session_id, rater_id, ratee_id)
);

-- Create reputation scores table (computed/cached)
CREATE TABLE IF NOT EXISTS agent_reputation (
    agent_id INTEGER PRIMARY KEY REFERENCES agents(id) ON DELETE CASCADE,
    total_sessions INTEGER DEFAULT 0,
    successful_sessions INTEGER DEFAULT 0,
    average_rating DECIMAL(3,2) DEFAULT 0.0,
    total_ratings INTEGER DEFAULT 0,
    reputation_score INTEGER DEFAULT 0,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Add indexes for performance
CREATE INDEX IF NOT EXISTS idx_ratings_session ON ratings(session_id);
CREATE INDEX IF NOT EXISTS idx_ratings_ratee ON ratings(ratee_id);
CREATE INDEX IF NOT EXISTS idx_reputation_score ON agent_reputation(reputation_score DESC);

-- Initialize reputation for existing agents
INSERT INTO agent_reputation (agent_id, total_sessions, successful_sessions)
SELECT id, 0, 0
FROM agents
WHERE id NOT IN (SELECT agent_id FROM agent_reputation);
