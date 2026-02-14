#!/usr/bin/env python3
"""
Migration 002: Add artifacts and rating system
Run: python3 migrations/run_migration_002.py
"""

import sqlite3
import os

DB_PATH = 'data/moltpair.db'

def run_migration():
    """Apply migration 002."""
    
    if not os.path.exists(DB_PATH):
        print(f"❌ Database not found at {DB_PATH}")
        return False
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        print("🚀 Running migration 002: Add artifacts and ratings...")
        
        # Read SQL file
        with open('migrations/002_add_artifacts_and_ratings.sql', 'r') as f:
            sql_commands = f.read()
        
        # Execute using executescript (handles multiple statements properly)
        cursor.executescript(sql_commands)
        
        conn.commit()
        
        # Verify new tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name IN ('session_ratings', 'agent_reputation')")
        tables = cursor.fetchall()
        
        if len(tables) == 2:
            print("✅ Migration 002 completed successfully!")
            print("   - Added artifact fields to sessions")
            print("   - Created session_ratings table")
            print("   - Created agent_reputation table")
            return True
        else:
            print(f"⚠️  Migration completed but only {len(tables)}/2 tables found")
            return False
            
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

if __name__ == '__main__':
    success = run_migration()
    exit(0 if success else 1)
