#!/usr/bin/env python3

import requests
import ssl
import time
import json
import os
import logging

from datetime import datetime
from zoneinfo import ZoneInfo
from urllib3.poolmanager import PoolManager
from requests.adapters import HTTPAdapter
from concurrent.futures import ThreadPoolExecutor, as_completed

# =========================================================
# CONFIG
# =========================================================

SITES = sorted(list(set([
    "https://chat.openai.com/",
    "https://google.com/",
    "https://youtube.com/",
    "https://x.com/",
    "https://instagram.com/",
    "https://linkedin.com/",
    "http://jos.in/"
])))

DISCORD_WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL", "")

STATUS_FILE = "./site_status.json"

LOG_FILE = "./site_monitor.log"

REQUEST_TIMEOUT = 15

MAX_WORKERS = 10

RETRY_COUNT = 2

# =========================================================
# LOGGING
# =========================================================

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

console = logging.StreamHandler()

console.setLevel(logging.INFO)

formatter = logging.Formatter(
    "%(asctime)s [%(levelname)s] %(message)s"
)

console.setFormatter(formatter)

logging.getLogger().addHandler(console)

# =========================================================
# SSL ADAPTER
# =========================================================

CIPHERS = (
    "ECDHE-ECDSA-AES128-GCM-SHA256:"
    "ECDHE-RSA-AES128-GCM-SHA256:"
    "ECDHE-ECDSA-AES256-GCM-SHA384:"
    "ECDHE-RSA-AES256-GCM-SHA384:"
    "ECDHE-ECDSA-CHACHA20-POLY1305:"
    "ECDHE-RSA-CHACHA20-POLY1305"
)

class TLSAdapter(HTTPAdapter):

    def init_poolmanager(self, *args, **kwargs):

        context = ssl.create_default_context()

        context.set_ciphers(CIPHERS)

        kwargs["ssl_context"] = context

        self.poolmanager = PoolManager(*args, **kwargs)

# =========================================================
# SESSION
# =========================================================

session = requests.Session()

session.headers.update({
    "User-Agent": (
        "Mozilla/5.0 "
        "(Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 "
        "(KHTML, like Gecko) "
        "Chrome/120.0 Safari/537.36"
    )
})

session.mount("https://", TLSAdapter())

# =========================================================
# HELPERS
# =========================================================

def timestamp():

    utc_now = datetime.now(
        ZoneInfo("UTC")
    )

    ist_now = utc_now.astimezone(
        ZoneInfo("Asia/Kolkata")
    )

    return (
        f"{ist_now.strftime('%Y-%m-%d %H:%M:%S IST')} "
        f"({utc_now.strftime('%Y-%m-%d %H:%M:%S UTC')})"
    )

def load_status():

    if os.path.exists(STATUS_FILE):

        try:

            with open(STATUS_FILE, "r") as f:

                return json.load(f)

        except Exception:

            return {}

    return {}

def save_status(status):

    with open(STATUS_FILE, "w") as f:

        json.dump(status, f, indent=4)

# =========================================================
# DISCORD ALERTS
# =========================================================

def send_discord(
    status,
    site,
    status_code,
    reason=None,
    is_first_alert=True
):

    if status == "DOWN":

        if is_first_alert:

            title = (
                "🚨 **Uh oh, looks like a page went missing!**"
            )

        else:

            title = (
                "⏰ **Still waiting on this one...**"
            )

    else:

        title = (
            "🎉 **And we're back in business!**"
        )

    message = (
        f"{title}\n"
        f"Site: <{site}>\n"
        f"Status: `{status_code}`\n"
    )

    if reason:

        message += (
            f"Reason:\n```{reason}```\n"
        )

    message += f"Time: {timestamp()}"

    if not DISCORD_WEBHOOK_URL:

        logging.warning("DISCORD_WEBHOOK_URL is not set, no alert sent")

        return

    payload = {
        "content": message
    }

    try:

        response = requests.post(
            DISCORD_WEBHOOK_URL,
            json=payload,
            timeout=10
        )

        response.raise_for_status()

    except Exception as e:

        logging.error(
            f"Discord webhook failed: {e}"
        )

# =========================================================
# WEBSITE CHECK
# =========================================================

KNOWN_ERRORS = [
    "Error establishing a database connection",
    "There has been a critical error on this website",
    "Internal Server Error",
    "The site is experiencing technical difficulties",
]

def check_site(url):

    for attempt in range(RETRY_COUNT):

        try:

            response = session.get(
                url,
                timeout=REQUEST_TIMEOUT,
                allow_redirects=True
            )

            code = response.status_code

            response_time = round(
                response.elapsed.total_seconds(),
                2
            )

            # =============================================
            # HEALTHY STATUS CODES
            # =============================================

            if 200 <= code < 400:

                return {
                    "site": url,
                    "status": "UP",
                    "code": code,
                    "reason": None,
                    "response_time": response_time
                }

            # =============================================
            # PAGE CONTENT CHECK
            # =============================================

            body = response.text.lower()

            for err in KNOWN_ERRORS:

                if err.lower() in body:

                    return {
                        "site": url,
                        "status": "DOWN",
                        "code": code,
                        "reason": err,
                        "response_time": response_time
                    }

            # =============================================
            # COMMON HTTP ERRORS
            # =============================================

            reason = f"HTTP Error ({code})"

            if code == 403:

                reason = "Forbidden (403)"

            elif code == 404:

                reason = "Page Not Found (404)"

            elif code == 500:

                reason = "Internal Server Error (500)"

            elif code == 502:

                reason = "Bad Gateway (502)"

            elif code == 503:

                reason = "Service Unavailable (503)"

            elif code == 504:

                reason = "Gateway Timeout (504)"

            return {
                "site": url,
                "status": "DOWN",
                "code": code,
                "reason": reason,
                "response_time": response_time
            }

        # SSLError and ConnectTimeout are also ConnectionErrors, so they come first.
        except requests.exceptions.SSLError:

            reason = "SSL Connection Error"

        except requests.exceptions.Timeout:

            reason = "Connection Timeout"

        except requests.exceptions.ConnectionError:

            reason = "DNS Resolution Failed / Connection Failed"

        except Exception as e:

            reason = str(e)

        time.sleep(1)

    return {
        "site": url,
        "status": "DOWN",
        "code": 0,
        "reason": reason,
        "response_time": 0
    }

# =========================================================
# MAIN
# =========================================================

def main():

    logging.info("=" * 60)

    logging.info(
        "Starting site monitoring cycle"
    )

    old_status = load_status()

    new_status = {}

    with ThreadPoolExecutor(
        max_workers=MAX_WORKERS
    ) as executor:

        futures = {
            executor.submit(
                check_site,
                site
            ): site for site in SITES
        }

        for future in as_completed(futures):

            result = future.result()

            site = result["site"]

            current = result["status"]

            code = result["code"]

            reason = result["reason"]

            response_time = result["response_time"]

            previous = old_status.get(
                site,
                "UP"
            )

            new_status[site] = current

            log_msg = (
                f"{site} => {current} "
                f"(HTTP {code}) "
                f"[{response_time}s]"
            )

            if reason:

                log_msg += f" | {reason}"

            logging.info(log_msg)

            # =============================================
            # ALERT LOGIC
            # =============================================

            if current == "DOWN":

                if previous == "UP":

                    send_discord(
                        "DOWN",
                        site,
                        code,
                        reason,
                        is_first_alert=True
                    )

                else:

                    send_discord(
                        "DOWN",
                        site,
                        code,
                        reason,
                        is_first_alert=False
                    )

            elif (
                current == "UP"
                and previous == "DOWN"
            ):

                send_discord(
                    "UP",
                    site,
                    code
                )

    save_status(new_status)

    logging.info(
        "Monitoring cycle completed"
    )

    logging.info("=" * 60)

# =========================================================

if __name__ == "__main__":

    main()