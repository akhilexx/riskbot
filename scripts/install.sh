#!/bin/bash
# RiskBot Installation Script
# Run this after cloning the repository

set -e

echo "=========================================="
echo "  Installing RiskBot"
echo "=========================================="
echo ""

# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_DIR"

# Check Python version
echo "Checking Python version..."
if command -v python3.11 &> /dev/null; then
    PYTHON_CMD=python3.11
elif command -v python3 &> /dev/null; then
    PYTHON_CMD=python3
else
    echo "Error: Python 3.9+ is required"
    exit 1
fi

echo "Using Python: $($PYTHON_CMD --version)"

# Create virtual environment
echo "Creating virtual environment..."
$PYTHON_CMD -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip setuptools wheel

# Install requirements
echo "Installing Python packages..."
pip install -r requirements.txt

# Install Playwright browsers
echo "Installing Playwright browsers..."
playwright install chromium

# Create necessary directories
echo "Creating directories..."
mkdir -p data/screenshots
mkdir -p data/analysis
mkdir -p logs

# Copy example config if config doesn't exist
if [ ! -f config/config.yaml ]; then
    echo "Config file will be created from template on first run"
fi

# Copy example env file if .env doesn't exist
if [ ! -f .env ]; then
    if [ -f env.example ]; then
        echo "Creating .env file from example..."
        cp env.example .env
        echo "⚠️  IMPORTANT: Edit .env file and add your API keys!"
    fi
fi

echo ""
echo "=========================================="
echo "  Installation Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo ""
echo "1. Edit your .env file with API keys:"
echo "   nano .env"
echo ""
echo "2. Test the installation:"
echo "   python main.py --test"
echo ""
echo "3. Run a single analysis:"
echo "   python main.py --analyze"
echo ""
echo "4. Start automated mode:"
echo "   python main.py --start"
echo ""
echo "For Linode deployment, use systemd:"
echo "   sudo systemctl start riskbot"
echo "   sudo systemctl enable riskbot"
echo "" 