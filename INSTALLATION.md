# RiskBot Installation Guide

This guide will walk you through setting up RiskBot from scratch, even if you're a complete beginner.

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Getting API Keys](#getting-api-keys)
3. [Local Installation](#local-installation)
4. [Configuration](#configuration)
5. [Testing](#testing)
6. [Linode Cloud Deployment](#linode-cloud-deployment)

---

## Prerequisites

### What You Need
- A computer with macOS, Linux, or Windows
- Python 3.9 or higher
- A TradingView account (free or paid)
- A trading account with MT5 or compatible broker
- API keys (we'll get these in the next section)

### Installing Python

**macOS:**
```bash
brew install python@3.11
```

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip
```

**Windows:**
Download from [python.org](https://www.python.org/downloads/)

---

## Getting API Keys

### 1. Anthropic API Key (for Claude AI)

1. Go to https://console.anthropic.com/
2. Sign up or log in
3. Go to "API Keys" section
4. Click "Create Key"
5. Copy the key (starts with `sk-ant-...`)
6. Save it somewhere safe

**Cost:** ~$3-5 per analysis (includes processing 5 chart images)

### 2. Telegram Bot (for notifications)

1. Open Telegram app
2. Search for `@BotFather`
3. Send `/newbot` command
4. Follow prompts to create your bot
5. Copy the bot token (looks like `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

**Get your Chat ID:**
1. Search for `@userinfobot` in Telegram
2. Send `/start`
3. Copy your chat ID (a number like `123456789`)

**Cost:** Free

### 3. TradingView Credentials

Just use your TradingView login email and password.

### 4. MT5 Broker Credentials

- Login: Your MT5 account number
- Password: Your MT5 password
- Server: Your broker's server name (e.g., "ICMarkets-Demo")

---

## Local Installation

### Step 1: Clone or Download

**Option A: Using Git**
```bash
git clone https://github.com/yourusername/RiskBot.git
cd RiskBot
```

**Option B: Download ZIP**
Download the ZIP file, extract it, and open terminal in that folder.

### Step 2: Run Installation Script

```bash
bash scripts/install.sh
```

This will:
- Create a Python virtual environment
- Install all required packages
- Set up directories
- Create a template `.env` file

### Step 3: Activate Virtual Environment

**macOS/Linux:**
```bash
source venv/bin/activate
```

**Windows:**
```bash
venv\Scripts\activate
```

You should see `(venv)` in your terminal prompt.

---

## Configuration

### Step 1: Edit Environment Variables

Open the `.env` file in a text editor:

```bash
nano .env
```

Fill in your API keys:

```bash
# LLM API Keys
ANTHROPIC_API_KEY=sk-ant-your-key-here

# Telegram
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
TELEGRAM_CHAT_ID=123456789

# MT5
MT5_LOGIN=12345678
MT5_PASSWORD=YourPassword
MT5_SERVER=YourBroker-Demo

# TradingView
TRADINGVIEW_USERNAME=your@email.com
TRADINGVIEW_PASSWORD=your_password
```

Save and exit (Ctrl+X, then Y, then Enter in nano).

### Step 2: Configure Settings (Optional)

Edit `config/config.yaml` to customize:

```yaml
analysis:
  schedule:
    - "08:00"  # Morning analysis
    - "16:00"  # Afternoon analysis
    - "22:00"  # Evening analysis
  
  timezone: "UTC"  # Change to your timezone

trading:
  symbol: "XAUUSD"  # The pair you're trading
  account_size: 3000
  risk_per_trade: 1000
```

---

## Testing

### Step 1: Test Components

```bash
python main.py --test
```

This will:
- Send a test notification to Telegram
- Capture a test screenshot
- Check your MT5 connection

You should receive a message on Telegram.

### Step 2: Run Single Analysis

```bash
python main.py --analyze
```

This will:
- Capture charts for all timeframes
- Send them to Claude for analysis
- Send you the full analysis on Telegram

**Expected time:** 2-3 minutes
**Expected cost:** ~$3-5

### Step 3: Check Positions

```bash
python main.py --monitor
```

This checks your open positions and sends alerts if needed.

---

## Linode Cloud Deployment

Deploy RiskBot to run 24/7 on Linode cloud server.

### Step 1: Create Linode Server

1. Go to https://www.linode.com/
2. Sign up and create account
3. Click "Create" → "Linode"
4. Choose:
   - Distribution: **Ubuntu 22.04 LTS**
   - Plan: **Shared CPU - Nanode 1GB** ($5/month is enough)
   - Region: Choose closest to you
   - Root Password: Create a strong password
5. Click "Create Linode"
6. Wait for server to boot (1-2 minutes)

### Step 2: Connect to Server

Get your server's IP address from Linode dashboard.

**Connect via SSH:**
```bash
ssh root@YOUR_SERVER_IP
```

Enter the root password you created.

### Step 3: Run Setup Script

```bash
# Download setup script
wget https://raw.githubusercontent.com/yourusername/RiskBot/main/scripts/setup_linode.sh

# Make it executable
chmod +x setup_linode.sh

# Run it
./setup_linode.sh
```

This will:
- Update the system
- Install Python and dependencies
- Install Playwright browsers
- Create a `riskbot` user
- Set up firewall
- Create systemd service

**Time:** 5-10 minutes

### Step 4: Install RiskBot

```bash
# Switch to riskbot user
su - riskbot

# Clone repository
git clone https://github.com/yourusername/RiskBot.git /opt/riskbot
cd /opt/riskbot

# Run installation
bash scripts/install.sh
```

### Step 5: Configure

```bash
# Edit .env file
nano .env
```

Add all your API keys (same as local setup).

### Step 6: Start the Service

```bash
# Exit back to root user
exit

# Start RiskBot service
systemctl start riskbot

# Enable auto-start on boot
systemctl enable riskbot

# Check status
systemctl status riskbot
```

You should see "Active: active (running)".

### Step 7: View Logs

```bash
# View live logs
journalctl -u riskbot -f

# View recent logs
journalctl -u riskbot -n 100
```

---

## Managing RiskBot

### Local (Development)

**Start automation:**
```bash
python main.py --start
```

**Stop:** Press `Ctrl+C`

### Linode (Production)

**Start:**
```bash
sudo systemctl start riskbot
```

**Stop:**
```bash
sudo systemctl stop riskbot
```

**Restart:**
```bash
sudo systemctl restart riskbot
```

**View logs:**
```bash
sudo journalctl -u riskbot -f
```

---

## Troubleshooting

### "API key not configured"

Make sure your `.env` file has the correct API keys without the `$` prefix.

### "Failed to capture screenshots"

- Check TradingView credentials
- Make sure Playwright is installed: `playwright install chromium`
- Try running with headless=false in config to see browser

### "MT5 initialization failed"

- Verify MT5 credentials are correct
- Make sure MT5 terminal is installed (for local) or accessible (for cloud)
- Check if broker server name is exactly right

### "Telegram message not received"

- Verify bot token is correct
- Check chat ID is correct (numeric, not username)
- Make sure you've started a conversation with your bot

### Service won't start on Linode

```bash
# Check service status
sudo systemctl status riskbot

# View detailed logs
sudo journalctl -u riskbot -n 100 --no-pager

# Check Python path
which python3.11
```

---

## Cost Breakdown

### Monthly Costs

| Service | Cost | Required |
|---------|------|----------|
| Linode Server (1GB) | $5/mo | Yes (for 24/7) |
| Anthropic API (Claude) | ~$10-20/mo | Yes |
| Telegram | Free | Yes |
| TradingView | Free-$15/mo | Optional |
| Twilio SMS | $1/mo | Optional |

**Total: $15-40/month** depending on usage

---

## Next Steps

1. ✅ Install RiskBot locally
2. ✅ Test with one analysis
3. ✅ Deploy to Linode
4. Monitor for a few days
5. Adjust schedule and settings as needed
6. Set up your trading strategy based on the analysis

---

## Support

If you encounter issues:
1. Check the logs: `logs/` directory
2. Review configuration: `config/config.yaml`
3. Test individual components: `python main.py --test`

## Security Notes

⚠️ **Important:**
- Never commit your `.env` file to git
- Use strong passwords for Linode
- Enable 2FA on all accounts
- Keep your API keys secret
- Regularly update the system: `apt update && apt upgrade` 