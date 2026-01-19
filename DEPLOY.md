# MMRaster Futures Arbitrage Bot - Deployment Guide

## 📦 Deploy to Server

### Step 1: Clone Repository

```bash
cd /root
git clone https://github.com/qazqwerty617/MMRaster.git
cd MMRaster
```

### Step 2: Install Dependencies

```bash
pip3 install -r requirements.txt
```

### Step 3: Configure Bot

Edit `config.yaml` if needed (already configured):

```bash
nano config.yaml
```

### Step 4: Test Bot

```bash
python3 main.py
```

Press `Ctrl+C` to stop after verifying it works.

### Step 5: Run in Background (screen)

```bash
# Create new screen session
screen -S arbitrage

# Start bot
python3 main.py

# Detach from screen: Ctrl+A then D
```

### Step 6: Manage Bot

**View bot logs:**

```bash
# Attach to screen
screen -r arbitrage

# Or view log file
tail -f arbitrage_bot.log
```

**Stop bot:**

```bash
# Attach to screen
screen -r arbitrage

# Press Ctrl+C

# Or kill screen
screen -X -S arbitrage quit
```

**Restart bot:**

```bash
cd /root/MMRaster
git pull  # Get latest updates
screen -S arbitrage
python3 main.py
```

## 🔄 Update Bot

```bash
cd /root/MMRaster
git pull
screen -X -S arbitrage quit  # Stop old bot
screen -S arbitrage
python3 main.py
```

## 📊 Monitor Performance

**Check if bot is running:**

```bash
screen -ls
```

**View recent alerts:**

```bash
tail -n 50 arbitrage_bot.log | grep OPPORTUNITY
```

**Check resource usage:**

```bash
top -p $(pgrep -f main.py)
```

## ⚙️ Configuration

Edit `config.yaml` to adjust:

- `min_threshold_percent`: Minimum spread % (default: 0.5%)
- `alert_cooldown_seconds`: Time between alerts for same pair (default: 60s)
- `interval_seconds`: Polling interval (default: 2s)

## 🛠️ Troubleshooting

**Bot not sending messages:**

- Check Telegram bot token
- Verify chat_id and topic_id
- Check bot has permission to post in topic

**Rate limit errors (418/429):**

- Increase `interval_seconds` in config
- Bot already optimized to cache AsterDEX data

**High memory usage:**

- Restart bot: `screen -X -S arbitrage quit && screen -S arbitrage python3 main.py`

## 📱 Telegram Commands

Bot sends alerts in format:

```
SYMBOLUSDT
 1.5%
MEXC Short $0.1234🔴
AsterDEX Long $0.1215🟢
```

## ✅ System Requirements

- Python 3.8+
- 100MB RAM
- Stable internet connection
- Screen or tmux for background execution
