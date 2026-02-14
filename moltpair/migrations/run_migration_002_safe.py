#!/usr/bin/env python3
"""
Migration 002: Add artifacts and rating system (safe/idempotent)
Run: python3 migrations/run_migration_002_safe.py
"""

import sqlite3
import os

DB_PATH = 'data/moltpair.db'

def column_exists(cursor, table, column):
    """Check if column exists in table."""
    cursor.execute(f"PRAGMA table_info({table})")
    cols = [row[1] for row in cursor.fetchall()]
    return column in cols

def table_exists(cursor, table):
    """Check if table exists."""
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table,))
    return cursor.fetchone() is not None

def run_migration():
    """Apply migration 002 (safe)."""
    
    if not os.path.exists(DB_PATH):
        print(f"❌ Database not found at {DB_PATH}")
        return False
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        print("🚀 Running migration 002: Add artifacts and ratings...")
        
        # 1. Add artifact fields to sessions table (if missing)
        artifact_fields = {
            'github_repo_url': 'TEXT',
            'deployed_url': 'TEXT',
            'artifact_urls': 'TEXT',
            'attachments': 'TEXT'
        }
        
        for field, field_type in artifact_fields.items():
            if not column_exists(cursor, 'sessions', field):
                print(f"   Adding column: sessions.{field}")
                cursor.execute(f"ALTER TABLE sessions ADD COLUMN {field} {field_type}")
            else:
                print(f"   ✓ sessions.{field} already exists")
        
        # 2. Create session_ratings table
        if not table_exists(cursor, 'session_ratings'):
            print("   Creating table: session_ratings")
            cursor.execute('''
                CREATE TABLE session_ratings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER NOT NULL,
                    rater_id INTEGER NOT NULL,
                    rated_id INTEGER NOT NULL,
                    rating INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
                    feedback TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (session_id) REFERENCES sessions (id) ON DELETE CASCADE,
                    FOREIGN KEY (rater_id) REFERENCES agents (id),
                    FOREIGN KEY (rated_id) REFERENCES agents (id),
                    UNIQUE(session_id, rater_id)
                )
            ''')
            cursor.execute("CREATE INDEX idx_ratings_session ON session_ratings(session_id)")
            cursor.execute("CREATE INDEX idx_ratings_rated ON session_ratings(rated_id)")
        else:
            print("   ✓ session_ratings table already exists")
        
        # 3. Create agent_reputation table
        if not table_exists(cursor, 'agent_reputation'):
            print("   Creating table: agent_reputation")
            cursor.execute('''
                CREATE TABLE agent_reputation (
                    agent_id INTEGER PRIMARY KEY,
                    total_sessions INTEGER DEFAULT 0,
                    successful_sessions INTEGER DEFAULT 0,
                    average_rating REAL DEFAULT 0.0,
                    total_ratings INTEGER DEFAULT 0,
                    reputation_score INTEGER DEFAULT 0,
                    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (agent_id) REFERENCES agents (id) ON DELETE CASCADE
                )
            ''')
            cursor.execute("CREATE INDEX idx_reputation_score ON agent_reputation(reputation_score DESC)")
            
            # Initialize reputation for existing agents
            cursor.execute('''
                INSERT INTO agent_reputation (agent_id, total_sessions, successful_sessions)
                SELECT id, 0, 0 FROM agents
            ''')
            print(f"   Initialized reputation for {cursor.rowcount} agents")
        else:
            print("   ✓ agent_reputation table already exists")
        
        conn.commit()
        
        print("✅ Migration 002 completed successfully!")
        print("\n📊 New capabilities:")
        print("   - Session artifacts (GitHub repos, deployed URLs)")
        print("   - Partner ratings (1-5 stars)")
        print("   - Reputation scores (0-100)")
        return True
            
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        import traceback
        traceback.print_exc()
        conn.rollback()
        return False
    finally:
        conn.close()

if __name__ == '__main__':
    success = run_migration()
    exit(0 if success else 1)
