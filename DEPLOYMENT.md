# Linode Deployment Guide for Complete Beginners

This guide assumes you have ZERO experience with servers and will walk you through every single step.

## What is Linode?

Linode is a cloud hosting service that lets you rent a virtual private server (VPS) that runs 24/7. Your RiskBot will run on this server continuously, even when your personal computer is off.

---

## Part 1: Setting Up Linode Account

### Step 1: Create Linode Account

1. Go to https://www.linode.com/
2. Click "Sign Up"
3. Fill in your email, username, and password
4. Verify your email address
5. Add a payment method (credit card or PayPal)
   - Don't worry, you won't be charged immediately
   - The $5/month plan is perfect for RiskBot

### Step 2: Create Your First Server

1. After logging in, click the big green "Create" button (top right)
2. Select "Linode" (which means a server)

**Configuration:**

1. **Choose a Distribution:**
   - Select "Ubuntu 22.04 LTS"
   - This is the operating system for your server

2. **Choose a Region:**
   - Pick the location closest to you
   - Examples: "Frankfurt, DE" (Europe), "Newark, NJ" (US East), "Singapore, SG" (Asia)
   - This affects speed, not cost

3. **Choose Linode Plan:**
   - Select "Shared CPU" tab
   - Choose "Nanode 1GB" - $5/month
   - This is enough for RiskBot

4. **Linode Label:**
   - Name it something like "riskbot-production"

5. **Root Password:**
   - Create a STRONG password (at least 12 characters)
   - Save it in a password manager
   - You'll need this to access your server

6. **Click "Create Linode"**

Your server will take 1-2 minutes to boot up.

---

## Part 2: Connecting to Your Server

### What is SSH?

SSH (Secure Shell) is how you connect to and control your server using the command line. Think of it as a secure remote desktop, but text-only.

### Step 1: Get Your Server's IP Address

1. In Linode dashboard, click on your server name
2. You'll see an IP address like `123.45.67.89`
3. Copy this IP address

### Step 2: Open Terminal

**macOS:**
- Press `Cmd + Space`
- Type "Terminal"
- Press Enter

**Windows:**
- Install [PuTTY](https://www.putty.org/) (free SSH client)
- Or use Windows Terminal (Windows 10/11)

**Linux:**
- You already know where terminal is 😉

### Step 3: Connect via SSH

**macOS/Linux:**
```bash
ssh root@YOUR_SERVER_IP
```

Replace `YOUR_SERVER_IP` with your actual IP address.

**Windows (PuTTY):**
1. Open PuTTY
2. In "Host Name" field, enter your IP address
3. Port: 22
4. Click "Open"

### Step 4: Accept the Fingerprint

First time connecting, you'll see:
```
The authenticity of host '123.45.67.89' can't be established.
Are you sure you want to continue connecting (yes/no)?
```

Type `yes` and press Enter.

### Step 5: Enter Password

Type the root password you created (you won't see it as you type - this is normal).

**You're now connected to your server!** 🎉

---

## Part 3: Installing RiskBot on Server

### Step 1: Download Setup Script

In your SSH terminal, run:

```bash
wget https://raw.githubusercontent.com/yourusername/RiskBot/main/scripts/setup_linode.sh
```

This downloads the automated setup script.

### Step 2: Make Script Executable

```bash
chmod +x setup_linode.sh
```

This gives permission to run the script.

### Step 3: Run Setup Script

```bash
./setup_linode.sh
```

This will take 5-10 minutes and install:
- Python 3.11
- All system dependencies
- Playwright browsers
- Create a dedicated user for RiskBot
- Set up firewall
- Create a systemd service (auto-start)

**Watch the output. It should end with "Server Setup Complete!"**

### Step 4: Switch to RiskBot User

```bash
su - riskbot
```

You're now the "riskbot" user (safer than using root).

### Step 5: Clone RiskBot Repository

**If you're using Git:**
```bash
git clone https://github.com/yourusername/RiskBot.git /opt/riskbot
cd /opt/riskbot
```

**If you don't have Git repository:**

You'll need to upload your files. Two options:

**Option A: Using SCP (from your local machine):**
```bash
# On your LOCAL computer (not server)
scp -r /path/to/RiskBot root@YOUR_SERVER_IP:/opt/riskbot
```

**Option B: Using SFTP client (easier for beginners):**
1. Download [FileZilla](https://filezilla-project.org/) (free)
2. Connect to your server:
   - Host: `sftp://YOUR_SERVER_IP`
   - Username: `root`
   - Password: your root password
   - Port: `22`
3. Upload your RiskBot folder to `/opt/riskbot`

### Step 6: Run Installation Script

```bash
cd /opt/riskbot
bash scripts/install.sh
```

This installs all Python packages and sets up the environment.

**Wait for "Installation Complete!"**

### Step 7: Configure Environment Variables

```bash
nano .env
```

This opens a text editor. Fill in your API keys:

```bash
ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
TELEGRAM_BOT_TOKEN=123456:your-actual-token-here
TELEGRAM_CHAT_ID=your-chat-id-here
MT5_LOGIN=your-mt5-login
MT5_PASSWORD=your-mt5-password
MT5_SERVER=your-broker-server
TRADINGVIEW_USERNAME=your-email
TRADINGVIEW_PASSWORD=your-password
```

**To save in nano:**
1. Press `Ctrl + X`
2. Press `Y` (yes to save)
3. Press `Enter`

### Step 8: Test RiskBot

Still as riskbot user:

```bash
source venv/bin/activate
python main.py --test
```

You should receive a test message on Telegram!

If it works, proceed. If not, check the troubleshooting section.

### Step 9: Exit to Root User

```bash
exit
```

You're back as root.

---

## Part 4: Starting RiskBot Service

### What is a systemd service?

It's a way to run programs automatically in the background, even after you disconnect from SSH.

### Start the Service

```bash
systemctl start riskbot
```

### Enable Auto-Start on Boot

```bash
systemctl enable riskbot
```

Now RiskBot will automatically start whenever your server reboots.

### Check Status

```bash
systemctl status riskbot
```

You should see:
```
● riskbot.service - RiskBot Trading Analysis System
   Active: active (running)
```

**Green "active (running)" means success!** 🎉

### View Live Logs

```bash
journalctl -u riskbot -f
```

This shows what RiskBot is doing in real-time.

**Press `Ctrl + C` to stop viewing logs** (RiskBot keeps running).

---

## Part 5: Managing Your RiskBot

### Start RiskBot

```bash
sudo systemctl start riskbot
```

### Stop RiskBot

```bash
sudo systemctl stop riskbot
```

### Restart RiskBot

```bash
sudo systemctl restart riskbot
```

### Check Status

```bash
sudo systemctl status riskbot
```

### View Recent Logs

```bash
sudo journalctl -u riskbot -n 100
```

Shows last 100 lines of logs.

### View Live Logs

```bash
sudo journalctl -u riskbot -f
```

Press `Ctrl + C` to exit.

---

## Part 6: Updating RiskBot

When you make changes to code or configuration:

### Step 1: Connect to Server

```bash
ssh root@YOUR_SERVER_IP
```

### Step 2: Stop Service

```bash
systemctl stop riskbot
```

### Step 3: Update Code

```bash
su - riskbot
cd /opt/riskbot

# If using Git:
git pull

# If uploading manually, use FileZilla
```

### Step 4: Update Configuration

```bash
nano .env
# Make changes
# Save with Ctrl+X, Y, Enter
```

### Step 5: Restart Service

```bash
exit  # Back to root
systemctl start riskbot
systemctl status riskbot  # Check it started
```

---

## Part 7: Monitoring and Maintenance

### Daily Checks

RiskBot will send you Telegram notifications, but you can also check:

```bash
# Connect to server
ssh root@YOUR_SERVER_IP

# Check status
systemctl status riskbot

# View today's logs
journalctl -u riskbot --since today
```

### Weekly Maintenance

```bash
# Connect to server
ssh root@YOUR_SERVER_IP

# Update system packages
apt update && apt upgrade -y

# Restart RiskBot
systemctl restart riskbot
```

### Clean Up Old Data

RiskBot automatically cleans up old screenshots and analyses, but you can manually:

```bash
su - riskbot
cd /opt/riskbot
source venv/bin/activate
python main.py --cleanup
```

---

## Part 8: Security Best Practices

### 1. Use SSH Keys (More Secure Than Password)

**On your local machine:**

```bash
# Generate SSH key
ssh-keygen -t ed25519

# Copy key to server
ssh-copy-id root@YOUR_SERVER_IP
```

Now you can login without password!

### 2. Disable Password Login (After Setting Up SSH Keys)

```bash
# On server
nano /etc/ssh/sshd_config

# Find and change these lines:
PasswordAuthentication no
PermitRootLogin prohibit-password

# Save and restart SSH
systemctl restart sshd
```

### 3. Enable Automatic Security Updates

```bash
apt install unattended-upgrades
dpkg-reconfigure -plow unattended-upgrades
```

Select "Yes".

### 4. Monitor Failed Login Attempts

```bash
# Install fail2ban
apt install fail2ban

# It automatically blocks repeated failed logins
```

---

## Part 9: Troubleshooting

### Problem: Can't Connect via SSH

**Solutions:**
1. Check your server is running in Linode dashboard
2. Verify the IP address is correct
3. Check if you're using the right password
4. Try rebooting server from Linode dashboard

### Problem: Service Won't Start

```bash
# Check status
systemctl status riskbot

# View detailed logs
journalctl -u riskbot -n 50 --no-pager

# Common issues:
# - Python path wrong
# - Missing .env file
# - Wrong permissions
```

**Fix permissions:**
```bash
chown -R riskbot:riskbot /opt/riskbot
```

### Problem: RiskBot Stops Running

```bash
# Check logs
journalctl -u riskbot -n 100

# Restart service
systemctl restart riskbot

# If it keeps stopping, check for errors in logs
```

### Problem: Telegram Notifications Not Received

1. Check bot token is correct
2. Check chat ID is correct (numeric)
3. Make sure you've sent `/start` to your bot
4. Test manually:
   ```bash
   su - riskbot
   cd /opt/riskbot
   source venv/bin/activate
   python main.py --test
   ```

### Problem: Screenshots Failing

- Playwright might need reinstalling:
  ```bash
  su - riskbot
  cd /opt/riskbot
  source venv/bin/activate
  playwright install chromium
  playwright install-deps
  ```

### Problem: Out of Memory

The 1GB server might run out of RAM. Check with:

```bash
free -h
```

**Solutions:**
1. Upgrade to 2GB plan ($10/month)
2. Add swap space:
   ```bash
   fallocate -l 2G /swapfile
   chmod 600 /swapfile
   mkswap /swapfile
   swapon /swapfile
   echo '/swapfile none swap sw 0 0' >> /etc/fstab
   ```

---

## Part 10: Cost Management

### Current Plan: $5/month

- **Linode Nanode 1GB:** $5/month
- **Transfer:** 1TB included (more than enough)
- **Backups:** $2/month extra (optional but recommended)

### Enabling Backups

1. Go to Linode dashboard
2. Click on your server
3. Go to "Backups" tab
4. Click "Enable Backups"
5. $2/month extra, but you can restore if something breaks

### Monitoring Costs

1. Linode dashboard shows current bill
2. You can set up billing alerts
3. API costs (Anthropic) are separate - monitor at console.anthropic.com

### Reducing API Costs

In `config/config.yaml`:

```yaml
# Reduce analysis frequency
analysis:
  schedule:
    - "16:00"  # Only once per day

# Reduce token usage
analysis:
  max_tokens: 2048  # Instead of 4096
```

---

## Part 11: Backing Up Your Data

### Manual Backup

**Download all data from server:**

```bash
# On your LOCAL machine
scp -r root@YOUR_SERVER_IP:/opt/riskbot/data ./riskbot-backup
```

### Automated Linode Backups

1. Enable backups in Linode dashboard ($2/month)
2. Backups happen daily
3. Can restore entire server if needed

### Config Backup

**Important: Back up your .env file locally (but keep it secure!):**

```bash
# Download from server
scp root@YOUR_SERVER_IP:/opt/riskbot/.env ./riskbot-env-backup.txt
```

Store this in a password manager or encrypted file.

---

## Part 12: Advanced: Running Multiple Symbols

Want to analyze both XAUUSD and EURUSD?

### Option 1: Multiple Config Files

1. Create `config/config_eurusd.yaml`
2. Start second instance:
   ```bash
   python main.py --config config/config_eurusd.yaml --start
   ```

### Option 2: Single Analysis, Multiple Symbols

Modify `config/config.yaml`:

```yaml
trading:
  symbols:
    - "XAUUSD"
    - "EURUSD"
```

And update code to loop through symbols (requires code modification).

---

## Quick Reference Commands

### Essential Commands

```bash
# Connect to server
ssh root@YOUR_SERVER_IP

# Check RiskBot status
systemctl status riskbot

# View logs
journalctl -u riskbot -f

# Restart RiskBot
systemctl restart riskbot

# Stop RiskBot
systemctl stop riskbot

# Start RiskBot
systemctl start riskbot

# Update system
apt update && apt upgrade -y
```

### Useful File Locations

- **RiskBot code:** `/opt/riskbot/`
- **Configuration:** `/opt/riskbot/config/config.yaml`
- **Environment:** `/opt/riskbot/.env`
- **Screenshots:** `/opt/riskbot/data/screenshots/`
- **Analyses:** `/opt/riskbot/data/analysis/`
- **Logs:** `/opt/riskbot/logs/`
- **Systemd service:** `/etc/systemd/system/riskbot.service`

---

## Summary Checklist

- [ ] Created Linode account
- [ ] Created Ubuntu 22.04 server
- [ ] Connected via SSH
- [ ] Ran setup_linode.sh script
- [ ] Installed RiskBot
- [ ] Configured .env file
- [ ] Tested with `--test` flag
- [ ] Started systemd service
- [ ] Enabled auto-start
- [ ] Received test Telegram notification
- [ ] Enabled Linode backups
- [ ] Set up SSH keys
- [ ] Bookmarked this guide

---

## Getting Help

If you're stuck:

1. Check the logs: `journalctl -u riskbot -n 100`
2. Look for ERROR messages
3. Google the specific error message
4. Check RiskBot GitHub issues
5. Review the INSTALLATION.md guide

---

**Congratulations! Your RiskBot is now running 24/7 in the cloud!** 🎉

You'll receive:
- Daily trading analysis via Telegram (at scheduled times)
- Position monitoring alerts every 15 minutes
- Key level notifications
- Error alerts if something goes wrong

Just check your Telegram regularly and adjust your trading based on the AI analysis! 