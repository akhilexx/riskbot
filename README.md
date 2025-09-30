# RiskBot - Automated Trading Analysis & Monitoring System

## Overview
RiskBot is an automated trading analysis system that:
- Takes daily screenshots of XAUUSD charts (15m, 1h, 4h, 1d, weekly)
- Analyzes charts using AI (Claude/GPT-4 Vision) with your custom trading strategy
- Monitors open positions continuously
- Sends real-time alerts and analysis to your phone
- Runs on Linode cloud server 24/7

## Features
- 📸 **Automated Chart Screenshots**: Captures multi-timeframe charts from TradingView
- 🤖 **AI-Powered Analysis**: Uses Claude/GPT-4 Vision with your PhD-level macro strategy prompt
- 📊 **Position Monitoring**: Tracks open trades and provides real-time risk analysis
- 📱 **Mobile Notifications**: Sends alerts via Telegram with analysis and screenshots
- ⏰ **Scheduled Automation**: Runs analysis daily at your preferred times
- ☁️ **Cloud Deployment**: Fully configured for Linode Ubuntu server

## System Architecture
```
RiskBot/
├── src/
│   ├── screenshot/         # Chart capture automation
│   ├── analysis/           # LLM integration & analysis
│   ├── monitoring/         # Trade position tracking
│   ├── notifications/      # Alert system (Telegram/SMS)
│   └── scheduler/          # Automation & cron jobs
├── config/
│   ├── config.yaml         # Main configuration
│   └── trading_prompt.txt  # Your trading strategy prompt
├── data/
│   ├── screenshots/        # Saved chart images
│   └── analysis/           # Analysis results
├── logs/                   # System logs
├── scripts/
│   ├── setup_linode.sh     # Linode server setup
│   ├── install.sh          # Local setup
│   └── deploy.sh           # Deployment script
└── requirements.txt        # Python dependencies
```

## Quick Start

### Prerequisites
- Python 3.9+
- TradingView account (for screenshots)
- Trading broker API access (MT5/OANDA/etc.)
- Telegram account (for notifications)
- Linode account (for cloud hosting)
- Anthropic API key (for Claude) or OpenAI API key (for GPT-4)

### Installation Steps

See `INSTALLATION.md` for detailed setup instructions.

## Configuration

All settings are in `config/config.yaml`:
- API keys (Anthropic/OpenAI, Telegram, Broker)
- Chart symbols and timeframes
- Analysis schedule
- Risk management parameters
- Notification preferences

## Usage

### Local Testing
```bash
python main.py --test
```

### Start Daily Automation
```bash
python main.py --start
```

### Manual Analysis
```bash
python main.py --analyze
```

### Monitor Positions Only
```bash
python main.py --monitor
```

## Deployment to Linode

Detailed deployment guide in `DEPLOYMENT.md`

## Security Notes
- Never commit API keys to git
- Use environment variables for sensitive data
- Enable firewall on Linode server
- Use SSH key authentication

## Support & Documentation
See the `docs/` folder for detailed documentation on each component. 