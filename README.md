# Site monitor

A script that checks a list of websites and posts to Discord when one goes down or comes back. There are two versions that do the same job: `monitor.py` and `monitor.sh`.

## What it does

Each run checks every site once, writes the result to `site_monitor.log`, and compares it with the state saved in `site_status.json` by the previous run.

| Change since the last run | Discord message |
|---|---|
| Up to down | "A page went missing", with the status code and reason |
| Still down | A reminder, on every run until it recovers |
| Down to up | "Back in business" |

A site is down when it answers with a 4xx or 5xx status, or does not answer within 15 seconds. The message says which it was: name lookup or connection failure, TLS error, timeout, or the HTTP status. If an error page contains a known message, such as "Error establishing a database connection", that is given as the reason.

## The two versions

| | `monitor.py` | `monitor.sh` |
|---|---|---|
| Sites at once | 10 | 1 |
| Tries per site after a failed connection | 2 | 1 |
| Invalid certificate | Counts as down | Ignored (`curl -k`) |
| Needs | Python 3.9+, `requests` | `bash`, `curl`, `jq` |

## Run it

Put your sites in the `SITES` list at the top of the script, then:

```bash
export DISCORD_WEBHOOK_URL="https://discord.com/api/webhooks/..."

pip install -r requirements.txt
python3 monitor.py

# or
bash monitor.sh
```

Without a webhook it still checks and logs, but sends nothing.

To run it every five minutes with cron, change to the folder first, because the state and log files are written to the current folder:

```
*/5 * * * * cd /home/you/site-monitor && DISCORD_WEBHOOK_URL="..." python3 monitor.py
```

## Limits

- It does not warn before a certificate expires.
- A page that loads with status 200 but shows an error is treated as up.
- The log file is not rotated.
- It cannot report that the machine it runs on is down.
