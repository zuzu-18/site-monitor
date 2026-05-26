# Website Monitoring System

A lightweight website uptime monitoring system written in:

- Python
- Bash/Shell

Supports:
- Website health checks
- Discord webhook alerts
- Persistent UP/DOWN state
- Response time monitoring
- DNS failure detection
- SSL failure detection
- Logging
- Cron job support

---

# Features

✅ Website uptime monitoring  
✅ Discord notifications  
✅ Friendly alert messages  
✅ Detects DNS failures  
✅ Detects SSL failures  
✅ Detects timeouts  
✅ Detects 403 / 404 / 500 / 502 / 503 / 504 errors  
✅ Detects database connection failures  
✅ Multi-threaded Python version  
✅ Lightweight shell version  
✅ Cron compatible  
✅ Logging support  
✅ Persistent state tracking  

---

# Repository Structure

```bash
.
├── monitor.py
├── monitor.sh
├── requirements.txt
├── README.md
├── .gitignore
├── site_status.json
└── site_monitor.log
```

---

# Python Version

Recommended for production use.

## Features

- Multi-threaded monitoring
- Faster checks
- Better SSL handling
- Retry mechanism
- Better exception handling
- Response time tracking

---

# Install Python Dependencies

```bash
pip install -r requirements.txt
```

---

# Run Python Monitor

```bash
python3 monitor.py
```

---

# Shell Version

Lightweight alternative using:
- curl
- jq

---

# Install Shell Dependencies

## Ubuntu/Debian

```bash
sudo apt install curl jq
```

---

# Run Shell Monitor

```bash
chmod +x monitor.sh
./monitor.sh
```

---

# Discord Webhook Setup

1. Open Discord
2. Server Settings
3. Integrations
4. Webhooks
5. Create Webhook
6. Copy Webhook URL

Update:

## Python

```python
DISCORD_WEBHOOK_URL = "YOUR_WEBHOOK"
```

## Shell

```bash
DISCORD_WEBHOOK_URL="YOUR_WEBHOOK"
```

---

# Example Alerts

## Site Down

```text
🚨 Uh oh, looks like a page went missing!

Site: https://example.com

Status: 502

Reason:
Bad Gateway (502)
```

---

## Still Down

```text
⏰ Still waiting on this one...

Site: https://example.com

Status: 502
```

---

## Site Recovered

```text
🎉 And we're back in business!

Site: https://example.com

Status: 200
```

---

# Supported Error Detection

The monitor can detect:

| Error | Example |
|---|---|
| DNS Failure | ERR_NAME_NOT_RESOLVED |
| Connection Failed | Connection refused |
| SSL Errors | TLS/SSL issues |
| Timeout | Slow/unreachable server |
| 403 | Forbidden |
| 404 | Not Found |
| 500 | Internal Server Error |
| 502 | Bad Gateway |
| 503 | Service Unavailable |
| 504 | Gateway Timeout |
| DB Errors | WordPress DB failures |

---

# Cron Job Setup

Open crontab:

```bash
crontab -e
```

## Python Every 5 Minutes

```bash
*/5 * * * * /usr/bin/python3 /home/user/site-monitor/monitor.py
```

## Shell Every 5 Minutes

```bash
*/5 * * * * /home/user/site-monitor/monitor.sh
```

---

# Logs

Logs stored in:

```bash
site_monitor.log
```

---

# Status Persistence

Current states stored in:

```bash
site_status.json
```

This prevents repeated spam alerts.

---

# Recommended Deployment

You can run this on:

- VPS
- Ubuntu Server
- Raspberry Pi
- Docker
- Kubernetes CronJob
- Cloud VM

---

# Security Notes

⚠️ Never commit real Discord webhook URLs.

Use environment variables in production.

---

# Future Improvements

- Telegram alerts
- Slack alerts
- Email notifications
- Docker support
- Kubernetes deployment
- SSL expiry checks
- Domain expiry checks
- Grafana dashboard
- Prometheus metrics

---

# License

MIT License

---

# Author

Pradeep G