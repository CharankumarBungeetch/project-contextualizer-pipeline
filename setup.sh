#!/bin/bash
# Setup script for Project Contextualizer Pipeline

set -e

echo "🚀 Setting up Project Contextualizer Pipeline..."
echo ""

# Step 1: Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created!"
else
    echo "✅ Virtual environment already exists"
fi

# Step 2: Activate virtual environment
echo ""
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Step 3: Upgrade pip
echo ""
echo "⬆️  Upgrading pip..."
pip install --upgrade pip --quiet

# Step 4: Install dependencies
echo ""
echo "📥 Installing dependencies (this may take a few minutes)..."
pip install -r requirements.txt

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Activate virtual environment: source venv/bin/activate"
echo "2. Create database: psql -U postgres -h localhost -p 5433 -c 'CREATE DATABASE project_contextualizer;'"
echo "3. Run migrations: python manage.py migrate"
echo "4. Run pipeline: python run_pipeline.py"
echo ""
