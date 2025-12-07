#!/bin/bash
# Setup .pgpass file for PostgreSQL password authentication

echo "Setting up .pgpass file for PostgreSQL authentication..."
echo ""

# Create .pgpass file in home directory
PGPASS_FILE="$HOME/.pgpass"

# Format: hostname:port:database:username:password
echo "localhost:5433:*:postgres:Chiru@7887" > "$PGPASS_FILE"
chmod 600 "$PGPASS_FILE"

echo "✅ Created $PGPASS_FILE"
echo ""
echo "Testing connection..."
PGPASSWORD='Chiru@7887' psql -U postgres -h localhost -p 5433 -d project_contextualizer -c "SELECT version();" 2>&1 | head -3

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Connection test successful!"
else
    echo ""
    echo "⚠️  Connection test failed. You may need to:"
    echo "   1. Verify the password is correct"
    echo "   2. Reset PostgreSQL password:"
    echo "      psql -U postgres -h localhost -p 5433"
    echo "      ALTER USER postgres WITH PASSWORD 'Chiru@7887';"
fi
