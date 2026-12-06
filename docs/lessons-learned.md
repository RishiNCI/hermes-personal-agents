# Lessons learned

Things that broke, and the fix.

**WhatsApp**
* The adapter's `dm_policy` defaults to `pairing`: the bridge forwards *every* DM and the gateway replies to strangers with a pairing code — from your own number. Set `WHATSAPP_DM_POLICY=allowlist` (and `unauthorized_dm_behavior: ignore`). Verify with `cat /proc/<bridge-pid>/environ`.
* Self-chat mode ignores everyone but you. To message the bot from a second number, use `WHATSAPP_MODE=bot` + `WHATSAPP_FORWARD_OWNER_MESSAGES=true`.
* Cron jobs of a profile without its own WhatsApp adapter can't deliver to WhatsApp, even with a route. Use a no-agent relay job on the profile that owns the link (`gateway/relay-mail.py`).
* The reply prefix belongs to the adapter, so routed profiles inherit it. Use an empty prefix when the link is shared.

**Email (himalaya)**
* Use **v1.2.0**. v3 changed the config schema and CLI; the Hermes skill expects v1.
* `himalaya message read` marks mail as read — always use `-p`. `template reply` marks the original as read too; restore the flag afterwards.
* `template reply` can leave `To:` empty; fill it from Reply-To/From.
* Draft listing order isn't "newest first". Only delete a draft you've verified by exact subject plus a unique marker.

**Monitoring**
* A gate script that crashes can still be recorded as a successful run. MailPilot failed to log in to Gmail for a day while every run showed "ok". Gate scripts now turn a failure into a single alert (rate-limited to once per 12 hours) instead of exiting quietly.
* Revoked Gmail app passwords fail with `AUTHENTICATIONFAILED / Invalid credentials`; changing your Google password revokes them all.

**Agents and models**
* AI-sounding drafts (em dashes, "genuinely", "flag up front", parroting the sender) are best stopped by a **linter the save path enforces**, not by prompt rules alone.
* Script-gated crons (`--script` printing `{"wakeAgent": false}`) cut costs to near zero on quiet days.
* `hermes cron create "1m"` repeats every minute; add `--repeat 1` for one-shots.
* Cron `--script` paths must be relative to `~/.hermes/profiles/<p>/scripts/`.
* Profile named `jobs` collides with the bash builtin: call `hermes -p jobs`.

**Secrets handling**
* Output captured from a Windows browser has CRLF line endings: strip `\r` before writing tokens to `.env`.
* Never print a token in an error path. If one leaks into a log or chat, rotate it immediately.
* The default `.env` template contains commented examples; parse with `^KEY=` anchors.
* Docker-published ports bypass UFW: bind lab ports to `127.0.0.1` and use `ssh -L`.

**Venice**
* IP-restricted keys: the server reached `api.venice.ai` over IPv6, so allow the IPv6 address as well as the IPv4 one.
