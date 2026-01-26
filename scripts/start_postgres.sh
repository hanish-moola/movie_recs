#!/bin/bash
# Quick script to start PostgreSQL and connect

echo "Starting PostgreSQL..."

# Check if PostgreSQL is installed
if ! command -v psql &> /dev/null; then
    echo "PostgreSQL not found. Installing..."
    brew install postgresql@15
    brew services start postgresql@15
    sleep 2
fi

# Start PostgreSQL service
echo "Starting PostgreSQL service..."
brew services start postgresql@15 2>/dev/null || brew services restart postgresql@15

# Wait for service to start
sleep 2

# Create database if it doesn't exist
echo "Checking database..."
createdb movie_recs 2>/dev/null || echo "Database already exists"

# Connect to database
echo ""
echo "Connecting to movie_recs database..."
echo "Type '\\q' to quit, '\\d movies' to see table structure"
echo ""
psql -d movie_recs

