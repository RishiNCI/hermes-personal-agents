#!/bin/bash
# Usage: draft-reply.sh <message-id> <body-file> [source-folder]
# Saves a ready-to-send reply draft (body only, threaded) to Gmail Drafts. Never sends. Keeps the original's unread status.
set -uo pipefail
id="$1"; body="$2"; folder="${3:-INBOX}"
[ -s "$body" ] || { echo "ERROR: body file empty: $body" >&2; exit 1; }
python3 /root/mailpilot/lint-draft.py "$body" || exit 1
was_unread=$(himalaya envelope list -f "$folder" -o json --page-size 200 2>/dev/null | python3 -c 'import json,sys; l=[e for e in json.load(sys.stdin) if str(e["id"])==sys.argv[1]]; print("yes" if l and "Seen" not in (l[0].get("flags") or []) else "no")' "$id")
tpl=$(himalaya template reply -f "$folder" "$id" 2>/dev/null) || { echo "ERROR: cannot build reply template for $id" >&2; exit 1; }
[ "$was_unread" = yes ] && himalaya flag remove -f "$folder" "$id" seen >/dev/null 2>&1
orig=$(himalaya message read -p -f "$folder" -H Reply-To -H From "$id" 2>/dev/null | sed "/^$/q")
rcpt=$(printf "%s\n" "$orig" | grep -i "^Reply-To:" | head -1 | sed "s/^[^:]*: *//")
[ -n "$rcpt" ] || rcpt=$(printf "%s\n" "$orig" | grep -i "^From:" | head -1 | sed "s/^[^:]*: *//")
headers=$(printf "%s\n" "$tpl" | sed -n "1,/^$/p" | sed "/^$/d")
if printf "%s\n" "$headers" | grep -qiE "^To:[[:space:]]*$"; then
  headers=$(printf "%s\n" "$headers" | sed -E "s|^[Tt][Oo]:[[:space:]]*$|To: ${rcpt//|/\\|}|")
fi
printf "%s\n\n%s\n" "$headers" "$(cat "$body")" | himalaya template save -f "[Gmail]/Drafts" >/dev/null 2>/tmp/draft-err.log || { echo "ERROR: save failed: $(tail -2 /tmp/draft-err.log)" >&2; exit 1; }
echo "Draft saved to Gmail Drafts -> $(printf "%s\n" "$headers" | grep -i "^To:") | $(printf "%s\n" "$headers" | grep -i "^Subject:")"
