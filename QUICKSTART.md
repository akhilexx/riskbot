# RiskBot Quick Start Guide

Get RiskBot running in 15 minutes!

## ⚡ Super Quick Setup

### 1. Get API Keys (5 minutes)

**Anthropic (Claude AI):**
- Go to https://console.anthropic.com/
- Create account → API Keys → Create Key
- Copy the key (starts with `sk-ant-`)

**Telegram Bot:**
- Open Telegram → Search `@BotFather`
- Send `/newbot` → Follow prompts
- Copy bot token
- Search `@userinfobot` → Send `/start` → Copy chat ID

### 2. Install (5 minutes)

```bash
# Clone or download RiskBot
cd RiskBot

# Run installation
bash scripts/install.sh

# Activate environment
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate     # Windows
```

### 3. Configure (3 minutes)

Edit `.env` file:

```bash
ANTHROPIC_API_KEY=sk-ant-your-key-here
TELEGRAM_BOT_TOKEN=123456789:your-token-here
TELEGRAM_CHAT_ID=your-chat-id-here
MT5_LOGIN=your-mt5-account
MT5_PASSWORD=your-mt5-password
MT5_SERVER=your-broker-server
TRADINGVIEW_USERNAME=your@email.com
TRADINGVIEW_PASSWORD=your-password
```

### 4. Test (2 minutes)

```bash
python main.py --test
```

You should get a Telegram message!

### 5. Run Analysis

```bash
python main.py --analyze
```

Wait 2-3 minutes. You'll receive:
- 5 chart screenshots
- Complete AI trading analysis
- All on Telegram!

### 6. Start Automation

```bash
python main.py --start
```

Now running 24/7! Press `Ctrl+C` to stop.

---

## 🚀 Deploy to Linode Cloud

Want it running 24/7 automatically?

```bash
# On Linode server (Ubuntu 22.04)
sudo bash scripts/setup_linode.sh
su - riskbot
cd /opt/riskbot
bash scripts/install.sh
nano .env  # Add your API keys
exit
sudo systemctl start riskbot
sudo systemctl enable riskbot
```

Done! It's now running in the cloud.

---

## 📱 What You'll Get

**Daily Analysis (default: 8am, 4pm, 10pm):**
- Multi-timeframe chart screenshots
- Market context analysis
- Bullish & bearish scenarios
- Exact entry/exit levels
- Risk management plan
- All delivered to Telegram with screenshots

**Position Monitoring (every 15 minutes):**
- Stop loss proximity alerts
- Take profit proximity alerts
- Profit milestone notifications
- Loss warnings
- Real-time P&L updates

---

## ⚙️ Customization

Edit `config/config.yaml`:

```yaml
# Change analysis times
analysis:
  schedule:
    - "08:00"
    - "16:00"
    - "22:00"
  timezone: "UTC"  # Your timezone

# Change monitoring frequency
monitoring:
  check_interval: 15  # minutes

# Adjust alert levels
monitoring:
  alerts:
    stop_loss_warning_pips: 10
    profit_alert_levels: [500, 1000, 1500, 2000, 2500, 3000]
```

---

## 🆘 Troubleshooting

**No Telegram message?**
- Check bot token and chat ID
- Make sure you sent `/start` to your bot
- Verify token doesn't have quotes or spaces

**Screenshot failed?**
- Check TradingView credentials
- Run: `playwright install chromium`
- Try with `headless: false` in config to see browser

**MT5 connection failed?**
- Verify account number, password, and server name
- Make sure MT5 is accessible

**"API key not configured"?**
- Make sure `.env` has real values (not `${ANTHROPIC_API_KEY}`)
- No quotes around values in `.env`

---

## 💰 Costs

| Item | Cost | Notes |
|------|------|-------|
| Anthropic API | ~$3-5 per analysis | ~$15-20/month for 3x daily |
| Telegram | Free | Unlimited |
| TradingView | Free | Free account works fine |
| Linode Server | $5/month | For 24/7 cloud hosting |

**Total: ~$20-25/month**

---

## 📚 Full Documentation

- **Installation:** See `INSTALLATION.md`
- **Deployment:** See `DEPLOYMENT.md`
- **Configuration:** See `config/config.yaml`

---

## 🎯 Usage Commands

```bash
# Test everything
python main.py --test

# Run analysis once
python main.py --analyze

# Check positions once
python main.py --monitor

# Start automation (24/7)
python main.py --start

# View logs (when running as service)
journalctl -u riskbot -f
```

---

## ✨ Tips

1. **Start Simple:** Run analysis manually first, then automate
2. **Test Locally:** Make sure everything works before deploying to cloud
3. **Backup Config:** Save your `.env` file securely
4. **Monitor Costs:** Check Anthropic dashboard regularly
5. **Adjust Schedule:** Start with once-daily analysis, increase as needed

---

## 🚨 Important Notes

- Never share your API keys
- Never commit `.env` to git
- Test with small amounts first
- RiskBot provides analysis, not trading signals
- Always verify the analysis manually
- Use proper risk management

---

**Need Help?**

1. Check logs: `logs/` directory
2. Read full guides: `INSTALLATION.md` and `DEPLOYMENT.md`
3. Review configuration: `config/config.yaml`
4. Test components individually

---

**You're all set! Happy trading! 🎉** 