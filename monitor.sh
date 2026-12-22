#!/bin/bash

# =========================================================
# WEBSITE MONITOR
# =========================================================

SITES=(
"https://chat.openai.com/"
"https://google.com/"
"https://youtube.com/"
"https://x.com/"
"https://instagram.com/"
"https://linkedin.com/"
"http://jos.in/"
)

DISCORD_WEBHOOK_URL="${DISCORD_WEBHOOK_URL:-}"

STATUS_FILE="./site_status.json"

LOG_FILE="./site_monitor.log"

# =========================================================
# SETUP
# =========================================================

touch "$LOG_FILE"

if [ ! -f "$STATUS_FILE" ]; then
    echo "{}" > "$STATUS_FILE"
fi

# =========================================================
# TIMESTAMP
# =========================================================

timestamp() {

    TZ=Asia/Kolkata date '+%Y-%m-%d %H:%M:%S IST'
}

# =========================================================
# DISCORD ALERT
# =========================================================

send_discord() {

    local status="$1"
    local site="$2"
    local code="$3"
    local reason="$4"
    local first="$5"

    if [[ -z "$DISCORD_WEBHOOK_URL" ]]; then
        echo "DISCORD_WEBHOOK_URL is not set, no alert sent" | tee -a "$LOG_FILE"
        return
    fi

    if [[ "$status" == "DOWN" ]]; then

        if [[ "$first" == "true" ]]; then

            title="🚨 **Uh oh, looks like a page went missing!**"

        else

            title="⏰ **Still waiting on this one...**"

        fi

    else

        title="🎉 **And we're back in business!**"

    fi

    message="$title
Site: <$site>
Status: \`$code\`"

    if [ ! -z "$reason" ]; then

        message="$message
Reason:
\`\`\`
$reason
\`\`\`"
    fi

    message="$message
Time: $(timestamp)"

    curl -s \
        -H "Content-Type: application/json" \
        -X POST \
        -d "$(jq -n \
        --arg content "$message" \
        '{content: $content}')" \
        "$DISCORD_WEBHOOK_URL" > /dev/null
}

# =========================================================
# WEBSITE CHECK
# =========================================================

check_site() {

    local url="$1"

    response=$(curl -L -k -s \
        --max-time 15 \
        -A "Mozilla/5.0" \
        -w "HTTPSTATUS:%{http_code}" \
        "$url" 2>&1)

    curl_exit=$?

    body=$(echo "$response" | sed -e 's/HTTPSTATUS\:.*//g')

    code=$(echo "$response" | tr -d '\n' | sed -e 's/.*HTTPSTATUS://')

    # =====================================================
    # HEALTHY STATUS CODES
    # =====================================================

    if [[ "$code" -ge 200 && "$code" -lt 400 ]]; then

        echo "UP|$code|"

        return
    fi

    # =====================================================
    # ERROR DETECTION
    # =====================================================

    reason="Unknown Error"

    # DNS failure
    if [[ "$curl_exit" -eq 6 ]]; then

        reason="DNS Resolution Failed"

    # Connection refused
    elif [[ "$curl_exit" -eq 7 ]]; then

        reason="Connection Failed"

    # Timeout
    elif [[ "$curl_exit" -eq 28 ]]; then

        reason="Connection Timeout"

    # SSL issue
    elif [[ "$curl_exit" -eq 35 ]]; then

        reason="SSL Connection Error"

    # Database issue
    elif echo "$body" | grep -qi \
        "Error establishing a database connection"; then

        reason="Database Connection Error"

    # Internal server error
    elif echo "$body" | grep -qi \
        "Internal Server Error"; then

        reason="Internal Server Error"

    # Generic HTTP failures
    elif [[ "$code" == "403" ]]; then

        reason="Forbidden (403)"

    elif [[ "$code" == "404" ]]; then

        reason="Page Not Found (404)"

    elif [[ "$code" == "500" ]]; then

        reason="Internal Server Error (500)"

    elif [[ "$code" == "502" ]]; then

        reason="Bad Gateway (502)"

    elif [[ "$code" == "503" ]]; then

        reason="Service Unavailable (503)"

    elif [[ "$code" == "504" ]]; then

        reason="Gateway Timeout (504)"

    fi

    echo "DOWN|$code|$reason"
}

# =========================================================
# START
# =========================================================

echo "[$(timestamp)] Starting checks..." \
    | tee -a "$LOG_FILE"

# =========================================================
# MAIN LOOP
# =========================================================

for site in "${SITES[@]}"
do

    previous=$(jq -r \
        --arg site "$site" \
        '.[$site] // "UP"' \
        "$STATUS_FILE")

    result=$(check_site "$site")

    current=$(echo "$result" | cut -d'|' -f1)

    code=$(echo "$result" | cut -d'|' -f2)

    reason=$(echo "$result" | cut -d'|' -f3)

    echo "[$(timestamp)] $site => $current ($code)" \
        | tee -a "$LOG_FILE"

    # =====================================================
    # ALERT LOGIC
    # =====================================================

    if [[ "$current" == "DOWN" ]]; then

        if [[ "$previous" == "UP" ]]; then

            send_discord \
                "DOWN" \
                "$site" \
                "$code" \
                "$reason" \
                "true"

        else

            send_discord \
                "DOWN" \
                "$site" \
                "$code" \
                "$reason" \
                "false"

        fi

    elif [[ "$current" == "UP" && "$previous" == "DOWN" ]]; then

        send_discord \
            "UP" \
            "$site" \
            "$code"
    fi

    # =====================================================
    # SAVE STATUS
    # =====================================================

    tmp=$(mktemp)

    jq --arg site "$site" \
       --arg status "$current" \
       '.[$site]=$status' \
       "$STATUS_FILE" > "$tmp" \
       && mv "$tmp" "$STATUS_FILE"

done

# =========================================================
# END
# =========================================================

echo "[$(timestamp)] All checks complete." \
    | tee -a "$LOG_FILE"