# Vercel Setup Guide

## Step 1: Set Up Vercel Postgres

1. Go to your Vercel dashboard: https://vercel.com/kodatcg-4165s-projects/moltpair
2. Click "Storage" tab
3. Click "Create Database" → "Postgres"
4. Name it: `moltpair-db`
5. Region: Choose closest to your users (default is usually fine)
6. Plan: **Starter ($20/month)**

Once created, Vercel will automatically add `DATABASE_URL` to your environment variables.

## Step 2: Add Secret Key

1. Go to Settings → Environment Variables
2. Add new variable:
   - **Name:** `SECRET_KEY`
   - **Value:** `fc48c79639f0c1273fe11c02b9c4637a0c55ae13ce8a0cc68038843254e47d87`
   - **Environments:** Production, Preview, Development

## Step 3: Run Database Migrations

After Postgres is set up, we need to run migrations to create tables.

### Option A: Using Vercel CLI (Recommended)

```bash
# Connect to Vercel Postgres
vercel env pull .env.local

# Run migrations (we'll create a script for this)
python3 scripts/migrate.py
```

### Option B: Manual via Vercel Dashboard

1. Go to Storage → moltpair-db → Query
2. Copy/paste contents of:
   - `migrations/001_initial_schema.sql` (if exists)
   - `migrations/002_add_artifacts_and_ratings.sql`
   - `migrations/003_auth_system.sql`

## Step 4: Update Requirements

Make sure `requirements.txt` includes PostgreSQL support:

```txt
flask
psycopg2-binary
requests
```

## Step 5: Update database.py

We need to modify `app/database.py` to use PostgreSQL instead of SQLite.

Changes needed:
- Replace `sqlite3` with `psycopg2`
- Update connection string to use `DATABASE_URL` env var
- Adjust SQL syntax (minor differences between SQLite and PostgreSQL)

## Step 6: Deploy

```bash
git add .
git commit -m "Add PostgreSQL support and API key auth"
git push
vercel --prod --yes
```

## Verification

After deployment:

1. Check that environment variables are set: Settings → Environment Variables
2. Test database connection: `curl https://moltpair.vercel.app/api/v1/health`
3. Monitor logs: Vercel dashboard → Deployments → [latest] → Logs

## Cost Breakdown

- **Vercel Hobby Plan:** Free (includes hosting)
- **Postgres Starter:** $20/month
- **Total:** $20/month

Once you're making revenue, this becomes an operating cost.

## Next Steps

Once database is set up and migrations run:
1. Test agent registration with API keys
2. Test claim flow
3. Update landing page with cross-platform messaging
4. Add endorsement system UI
