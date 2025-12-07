#!/bin/bash
# Script to create the PostgreSQL database

echo "Creating PostgreSQL database 'project_contextualizer'..."
echo "You will be prompted for the PostgreSQL password: Chiru@7887"
echo ""

# Try to create database
psql -U postgres -h localhost -p 5433 -c "CREATE DATABASE project_contextualizer;" 2>/dev/null

if [ $? -eq 0 ]; then
    echo "✅ Database 'project_contextualizer' created successfully!"
else
    echo "⚠️  Database might already exist or there was an error."
    echo "Checking if database exists..."
    psql -U postgres -h localhost -p 5433 -lqt | cut -d \| -f 1 | grep -qw project_contextualizer
    if [ $? -eq 0 ]; then
        echo "✅ Database 'project_contextualizer' already exists!"
    else
        echo "❌ Please run manually:"
        echo "   psql -U postgres -h localhost -p 5433"
        echo "   Then run: CREATE DATABASE project_contextualizer;"
    fi
fi
