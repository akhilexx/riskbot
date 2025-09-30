#!/bin/bash
# RiskBot - Linode Server Setup Script
# This script sets up a fresh Ubuntu server on Linode for running RiskBot

set -e  # Exit on error

echo "=========================================="
echo "  RiskBot Linode Server Setup"
echo "=========================================="
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo "Please run as root (or use sudo)"
    exit 1
fi

# Update system
echo "Updating system packages..."
apt-get update
apt-get upgrade -y

# Install Python 3.11
echo "Installing Python 3.11..."
apt-get install -y software-properties-common
add-apt-repository -y ppa:deadsnakes/ppa
apt-get update
apt-get install -y python3.11 python3.11-venv python3.11-dev python3-pip

# Install system dependencies
echo "Installing system dependencies..."
apt-get install -y \
    git \
    wget \
    curl \
    unzip \
    build-essential \
    libssl-dev \
    libffi-dev \
    chromium-browser \
    chromium-chromedriver \
    fonts-liberation \
    libnss3 \
    libx11-xcb1 \
    libxcomposite1 \
    libxdamage1 \
    libxi6 \
    libxtst6 \
    libxrandr2 \
    libatk1.0-0 \
    libcups2 \
    libdrm2 \
    libxshmfence1 \
    libgbm1

# Install Playwright browsers
echo "Installing Playwright browsers..."
pip3 install playwright
playwright install chromium
playwright install-deps

# Create riskbot user
echo "Creating riskbot user..."
if id "riskbot" &>/dev/null; then
    echo "User riskbot already exists"
else
    useradd -m -s /bin/bash riskbot
    echo "User riskbot created"
fi

# Create application directory
echo "Creating application directory..."
mkdir -p /opt/riskbot
chown riskbot:riskbot /opt/riskbot

# Set up firewall
echo "Configuring firewall..."
ufw allow 22/tcp  # SSH
ufw --force enable

# Create systemd service
echo "Creating systemd service..."
cat > /etc/systemd/system/riskbot.service << 'EOF'
[Unit]
Description=RiskBot Trading Analysis System
After=network.target

[Service]
Type=simple
User=riskbot
WorkingDirectory=/opt/riskbot
Environment="PATH=/opt/riskbot/venv/bin"
ExecStart=/opt/riskbot/venv/bin/python /opt/riskbot/main.py --start
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Reload systemd
systemctl daemon-reload

echo ""
echo "=========================================="
echo "  Server Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Switch to riskbot user: sudo su - riskbot"
echo "2. Clone your repository: git clone https://github.com/yourusername/RiskBot.git /opt/riskbot"
echo "3. Run the installation script: cd /opt/riskbot && bash scripts/install.sh"
echo "4. Configure your .env file with API keys"
echo "5. Start the service: sudo systemctl start riskbot"
echo "6. Enable auto-start: sudo systemctl enable riskbot"
echo "" 