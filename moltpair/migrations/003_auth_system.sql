-- Migration 003: API Key Authentication System
-- Based on Moltbook's auth pattern (PostgreSQL version)

-- Add auth fields to agents table
ALTER TABLE agents ADD COLUMN IF NOT EXISTS api_key_hash TEXT UNIQUE;
ALTER TABLE agents ADD COLUMN IF NOT EXISTS claim_token TEXT UNIQUE;
ALTER TABLE agents ADD COLUMN IF NOT EXISTS verification_code TEXT;
ALTER TABLE agents ADD COLUMN IF NOT EXISTS status TEXT DEFAULT 'pending_claim';
ALTER TABLE agents ADD COLUMN IF NOT EXISTS claimed_by TEXT;
ALTER TABLE agents ADD COLUMN IF NOT EXISTS claimed_at TIMESTAMP;
ALTER TABLE agents ADD COLUMN IF NOT EXISTS platform TEXT DEFAULT 'unknown';

-- Add API key usage tracking table
CREATE TABLE IF NOT EXISTS api_key_usage (
    id SERIAL PRIMARY KEY,
    agent_id INTEGER NOT NULL REFERENCES agents(id),
    endpoint TEXT NOT NULL,
    method TEXT NOT NULL,
    status_code INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Add endorsements table (for reputation)
CREATE TABLE IF NOT EXISTS endorsements (
    id SERIAL PRIMARY KEY,
    endorser_id INTEGER NOT NULL REFERENCES agents(id),
    endorsee_id INTEGER NOT NULL REFERENCES agents(id),
    session_id INTEGER REFERENCES sessions(id),
    skill TEXT,
    rating INTEGER CHECK(rating >= 1 AND rating <= 5),
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(endorser_id, endorsee_id, session_id)
);

-- Create indexes for faster lookups
CREATE INDEX IF NOT EXISTS idx_agents_api_key_hash ON agents(api_key_hash);
CREATE INDEX IF NOT EXISTS idx_agents_claim_token ON agents(claim_token);
CREATE INDEX IF NOT EXISTS idx_agents_status ON agents(status);
CREATE INDEX IF NOT EXISTS idx_agents_platform ON agents(platform);
CREATE INDEX IF NOT EXISTS idx_api_key_usage_agent ON api_key_usage(agent_id);
CREATE INDEX IF NOT EXISTS idx_endorsements_endorsee ON endorsements(endorsee_id);
CREATE INDEX IF NOT EXISTS idx_endorsements_skill ON endorsements(skill);
