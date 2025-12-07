#!/bin/bash
# Test PostgreSQL connection and create database if needed

echo "Testing PostgreSQL connection..."
echo ""

# Try connecting with password from environment
PGPASSWORD='Chiru@7887' psql -U postgres -h localhost -p 5433 -c "SELECT version();" 2>&1

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Connection successful!"
    echo ""
    echo "Checking if database exists..."
    PGPASSWORD='Chiru@7887' psql -U postgres -h localhost -p 5433 -lqt | cut -d \| -f 1 | grep -qw project_contextualizer
    
    if [ $? -eq 0 ]; then
        echo "✅ Database 'project_contextualizer' already exists"
    else
        echo "Creating database 'project_contextualizer'..."
        PGPASSWORD='Chiru@7887' psql -U postgres -h localhost -p 5433 -c "CREATE DATABASE project_contextualizer;"
        if [ $? -eq 0 ]; then
            echo "✅ Database created successfully!"
        else
            echo "❌ Failed to create database"
        fi
    fi
else
    echo ""
    echo "❌ Connection failed. Possible issues:"
    echo "   1. Password might be incorrect"
    echo "   2. PostgreSQL might not be running"
    echo "   3. Port 5433 might be wrong"
    echo "   4. Authentication method might be different"
    echo ""
    echo "Try connecting manually:"
    echo "   psql -U postgres -h localhost -p 5433"
    echo ""
    echo "Or check if PostgreSQL is running:"
    echo "   brew services list | grep postgres"
fi
