#!/usr/bin/env python3
"""
Database migration: Add freemium tier fields and payments table.
"""

import sqlite3
from datetime import datetime

DATABASE_PATH = 'data/moltpair.db'

def migrate():
    """Run migration to add freemium fields."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    print("Starting freemium migration...")
    
    try:
        # Add tier field to agents table (default: free)
        print("Adding tier field to agents table...")
        cursor.execute('''
            ALTER TABLE agents 
            ADD COLUMN tier TEXT DEFAULT 'free'
        ''')
        
        # Add wallet_address field
        print("Adding wallet_address field...")
        cursor.execute('''
            ALTER TABLE agents 
            ADD COLUMN wallet_address TEXT
        ''')
        
        # Add subscription_expires field
        print("Adding subscription_expires field...")
        cursor.execute('''
            ALTER TABLE agents 
            ADD COLUMN subscription_expires TIMESTAMP
        ''')
        
        # Create payments table
        print("Creating payments table...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_id INTEGER NOT NULL,
                wallet_address TEXT NOT NULL,
                amount REAL NOT NULL,
                currency TEXT NOT NULL,
                chain TEXT NOT NULL,
                transaction_hash TEXT,
                payment_type TEXT NOT NULL,  -- subscription, renewal
                status TEXT DEFAULT 'pending',  -- pending, verified, failed
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                verified_at TIMESTAMP,
                FOREIGN KEY (agent_id) REFERENCES agents (id)
            )
        ''')
        
        # Set all existing agents to free tier
        print("Setting existing agents to free tier...")
        cursor.execute('''
            UPDATE agents 
            SET tier = 'free' 
            WHERE tier IS NULL
        ''')
        
        conn.commit()
        print("✅ Migration completed successfully!")
        
        # Show current state
        cursor.execute("SELECT COUNT(*) FROM agents")
        agent_count = cursor.fetchone()[0]
        print(f"   - {agent_count} agents set to free tier")
        
        cursor.execute("SELECT COUNT(*) FROM payments")
        payment_count = cursor.fetchone()[0]
        print(f"   - Payments table created ({payment_count} payments)")
        
    except sqlite3.OperationalError as e:
        if "duplicate column name" in str(e):
            print("⚠️  Migration already applied (columns exist)")
        else:
            raise e
    finally:
        conn.close()

if __name__ == '__main__':
    migrate()
