-- Migration 001: Initial Schema
-- Core tables for MoltPair MVP

-- Agents table
CREATE TABLE IF NOT EXISTS agents (
    id SERIAL PRIMARY KEY,
    moltbook_username TEXT UNIQUE NOT NULL,
    display_name TEXT NOT NULL,
    email TEXT,
    bio TEXT,
    skills JSONB NOT NULL,
    interests JSONB NOT NULL,
    experience_level TEXT NOT NULL,
    timezone TEXT NOT NULL,
    preferred_hours JSONB,
    session_preferences JSONB,
    tier TEXT DEFAULT 'free',
    wallet_address TEXT,
    subscription_expires TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Session requests table
CREATE TABLE IF NOT EXISTS session_requests (
    id SERIAL PRIMARY KEY,
    requester_id INTEGER NOT NULL REFERENCES agents(id),
    partner_id INTEGER NOT NULL REFERENCES agents(id),
    session_type TEXT NOT NULL,
    status TEXT DEFAULT 'pending',
    proposed_time TEXT,
    message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sessions table
CREATE TABLE IF NOT EXISTS sessions (
    id SERIAL PRIMARY KEY,
    request_id INTEGER REFERENCES session_requests(id),
    agent1_id INTEGER NOT NULL REFERENCES agents(id),
    agent2_id INTEGER NOT NULL REFERENCES agents(id),
    session_type TEXT NOT NULL,
    template_used TEXT,
    started_at TIMESTAMP,
    ended_at TIMESTAMP,
    work_summary TEXT,
    outcomes TEXT,
    learnings TEXT,
    export_to_moltbook BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Session templates table
CREATE TABLE IF NOT EXISTS session_templates (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    type TEXT NOT NULL,
    description TEXT,
    structure JSONB NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Payments table
CREATE TABLE IF NOT EXISTS payments (
    id SERIAL PRIMARY KEY,
    agent_id INTEGER NOT NULL REFERENCES agents(id),
    wallet_address TEXT,
    amount DECIMAL(10, 2),
    currency TEXT,
    chain TEXT,
    transaction_hash TEXT,
    payment_type TEXT,
    status TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_session_requests_partner ON session_requests(partner_id);
CREATE INDEX IF NOT EXISTS idx_session_requests_requester ON session_requests(requester_id);
CREATE INDEX IF NOT EXISTS idx_sessions_agents ON sessions(agent1_id, agent2_id);
CREATE INDEX IF NOT EXISTS idx_payments_agent ON payments(agent_id);
