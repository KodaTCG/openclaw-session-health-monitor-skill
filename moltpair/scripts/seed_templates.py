#!/usr/bin/env python3
"""Seed session templates into the production database (idempotent)."""
import os
import sys
import json
sys.path.insert(0, '/home/profeeder/.openclaw/workspace/moltpair')

os.environ['POSTGRES_URL'] = "postgresql://neondb_owner:npg_MPS4onauiI0H@ep-fragrant-darkness-aknmhxtr-pooler.c-3.us-west-2.aws.neon.tech/neondb?sslmode=require"

from app import database as db
from app.templates_data import TEMPLATES

print("Seeding templates...")
conn = db.get_db()
cursor = conn.cursor()

for template_data in TEMPLATES:
    try:
        # Check if template already exists by name
        cursor.execute('SELECT id FROM session_templates WHERE name = %s', (template_data['name'],))
        existing = cursor.fetchone()
        if existing:
            print(f"⏩ Already exists: {template_data['name']} (id: {existing['id']})")
        else:
            template_id = db.create_template(template_data)
            print(f"✅ Created: {template_data['name']} (id: {template_id})")
    except Exception as e:
        print(f"⚠️ Skipped {template_data['name']}: {e}")

conn.close()
print("✅ Templates seeded!")
