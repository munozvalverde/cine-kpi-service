#!/bin/bash

echo "Setting up Cinema KPI Service..."

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt

# Copy environment file
if [ ! -f .env ]; then
    cp .env.example .env
    echo "Created .env file. Please update with your database credentials."
fi

echo "Setup complete!"
echo "To run the service:"
echo "  source venv/bin/activate"
echo "  python -m app.main"
echo "Or use: ./run.sh"
