#!/usr/bin/env python3
"""
Run database migrations for MoltPair.
Executes all SQL migration files in order.
"""

import os
import sys
import psycopg2
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Get database URL from environment
DATABASE_URL = os.environ.get('POSTGRES_URL') or os.environ.get('DATABASE_URL')

if not DATABASE_URL:
    print("❌ ERROR: POSTGRES_URL or DATABASE_URL environment variable not set")
    print("\nFor local testing, create a .env file with:")
    print("POSTGRES_URL=postgresql://...")
    sys.exit(1)

def run_migration(conn, migration_file):
    """Run a single migration file."""
    print(f"\n📝 Running migration: {migration_file.name}")
    
    with open(migration_file, 'r') as f:
        sql = f.read()
    
    cursor = conn.cursor()
    
    try:
        # Execute the migration SQL
        cursor.execute(sql)
        conn.commit()
        print(f"✅ Migration {migration_file.name} completed successfully")
        return True
    except Exception as e:
        print(f"❌ Migration {migration_file.name} failed: {e}")
        conn.rollback()
        return False
    finally:
        cursor.close()

def main():
    """Run all migrations in order."""
    print("🚀 MoltPair Database Migration Runner")
    print(f"📍 Database: {DATABASE_URL.split('@')[1] if '@' in DATABASE_URL else 'unknown'}")
    
    # Connect to database
    try:
        conn = psycopg2.connect(DATABASE_URL)
        print("✅ Connected to database")
    except Exception as e:
        print(f"❌ Failed to connect to database: {e}")
        sys.exit(1)
    
    # Find all migration files
    migrations_dir = Path(__file__).parent.parent / 'migrations'
    
    if not migrations_dir.exists():
        print(f"❌ Migrations directory not found: {migrations_dir}")
        sys.exit(1)
    
    migration_files = sorted(migrations_dir.glob('*.sql'))
    
    if not migration_files:
        print("⚠️  No migration files found")
        sys.exit(0)
    
    print(f"\n📋 Found {len(migration_files)} migration(s):")
    for mf in migration_files:
        print(f"   - {mf.name}")
    
    # Run each migration
    success_count = 0
    for migration_file in migration_files:
        if run_migration(conn, migration_file):
            success_count += 1
        else:
            print(f"\n❌ Migration failed, stopping at {migration_file.name}")
            conn.close()
            sys.exit(1)
    
    conn.close()
    
    print(f"\n✅ All {success_count} migration(s) completed successfully!")
    print("\n🎉 Database is ready for use")

if __name__ == '__main__':
    main()
