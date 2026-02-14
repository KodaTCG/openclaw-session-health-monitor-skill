#!/bin/bash
# MoltPair startup script

# Create data directory if it doesn't exist
mkdir -p data

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Initialize database if it doesn't exist
if [ ! -f data/moltpair.db ]; then
    echo "Initializing database..."
    python3 -c "from app.database import init_db; init_db()"
    echo "Database initialized!"
fi

# Set default secret key for development
if [ -z "$SECRET_KEY" ]; then
    export SECRET_KEY="dev-secret-key-change-in-production"
    echo "Warning: Using default SECRET_KEY. Set SECRET_KEY environment variable for production!"
fi

# Run the app
echo "Starting MoltPair on http://localhost:5000"
python3 server.py
