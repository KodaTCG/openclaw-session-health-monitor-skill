#!/usr/bin/env python3
"""
Test PostgreSQL connection to Vercel/Neon database.
"""

import os
import sys

# Test connection string
POSTGRES_URL = "postgresql://neondb_owner:npg_MPS4onauiI0H@ep-fragrant-darkness-aknmhxtr-pooler.c-3.us-west-2.aws.neon.tech/neondb?sslmode=require"

print("🔌 Testing PostgreSQL Connection")
print(f"📍 Host: ep-fragrant-darkness-aknmhxtr-pooler.c-3.us-west-2.aws.neon.tech")
print(f"📊 Database: neondb")
print()

try:
    import psycopg2
    print("✅ psycopg2 module imported")
except ImportError:
    print("❌ psycopg2 not installed. Run: pip install psycopg2-binary")
    sys.exit(1)

try:
    print("🔄 Connecting...")
    conn = psycopg2.connect(POSTGRES_URL)
    print("✅ Connected successfully!")
    
    cursor = conn.cursor()
    cursor.execute("SELECT version();")
    version = cursor.fetchone()
    print(f"📦 PostgreSQL version: {version[0]}")
    
    cursor.execute("SELECT current_database();")
    db = cursor.fetchone()
    print(f"📊 Current database: {db[0]}")
    
    cursor.execute("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public';")
    table_count = cursor.fetchone()
    print(f"📋 Tables in database: {table_count[0]}")
    
    cursor.close()
    conn.close()
    
    print("\n🎉 Connection test successful!")
    
except Exception as e:
    print(f"\n❌ Connection failed: {e}")
    sys.exit(1)
