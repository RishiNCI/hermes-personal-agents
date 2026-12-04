# Setup

Tested on Ubuntu 26.04, 2 vCPU / 8 GB RAM, Hermes Agent v0.23.

## 1. Server and tools
```bash
ufw allow OpenSSH && ufw --force enable
bash setup/install.sh            # Hermes, himalaya v1.2.0, LibreOffice, poppler, Docker, kubectl, kind, helm, terraform, ffmpeg
```

## 2. Profiles
```bash
hermes profile create nutri  --no-credentials
hermes profile create devops --no-credentials
hermes profile create mail   --no-credentials
hermes profile create jobs   --no-credentials     # use `hermes -p jobs …` (bare `jobs` is a bash builtin)
```
Copy files (adjust names):

| repo folder | goes to |
|---|---|
| `agents/nutricoach/*` | `~/.hermes/profiles/nutri/` |
| `agents/opsmentor/{SOUL.md,config.yaml,scripts/}` | `~/.hermes/profiles/devops/`, and `roadmap.md` → `/root/opsmentor/` |
| `agents/mailpilot/{SOUL.md,config.yaml}` | `~/.hermes/profiles/mail/`, `scripts/check-new.py` → `~/.hermes/profiles/mail/scripts/`, `draft-reply.sh` + `lint-draft.py` → `/root/mailpilot/` |
| `agents/jobhunter/{SOUL.md,config.yaml}` | `~/.hermes/profiles/jobs/`, `skill/SKILL.md` → `~/.hermes/profiles/jobs/skills/productivity/job-search-agent/`, `scripts/*` + `config/*` → `/root/job-agent/` |
| `gateway/relay-mail.py` | `~/.hermes/profiles/nutri/scripts/` |

Replace every `<PLACEHOLDER>` in the SOUL files.

## 3. Keys (`~/.hermes/profiles/<p>/.env`, chmod 600)
See `.env.example`. Never commit these.
* Venice: `hermes plugins install venice --enable` (per profile that uses it), key in `VENICE_API_KEY`. If you restrict the key by IP, allow **both** the server's IPv4 and IPv6 (`api.venice.ai` resolves IPv6 first).
* Gmail: create an App Password (2-Step Verification required) → `GMAIL_APP_PASSWORD`; copy `agents/mailpilot/himalaya.config.example.toml` to `~/.config/himalaya/config.toml`.

## 4. Discord
* One bot per profile that should have its own DM (Leo, NutriCoach). Enable **Message Content** and **Server Members** intents.
* Other agents: create a thread with the default bot and add a route — see `gateway/profile_routes.example.yaml`. Add the thread IDs to `DISCORD_FREE_RESPONSE_CHANNELS` so you don't need to @mention.

## 5. WhatsApp (optional, unofficial Baileys link)
```bash
hermes -p nutri whatsapp          # scan the QR from WhatsApp → Linked devices
```
Then set in the profile `.env`: `WHATSAPP_MODE=bot`, `WHATSAPP_ALLOWED_USERS=<numbers>`, **`WHATSAPP_DM_POLICY=allowlist`** (otherwise strangers get pairing-code replies).

## 6. Services and schedules
```bash
hermes gateway install --system --run-as-user root --start-now --start-on-login
export OPSMENTOR_THREAD_ID=… MAILPILOT_THREAD_ID=… JOBHUNTER_THREAD_ID=… WHATSAPP_GROUP_JID=…
bash setup/crons.sh
```
