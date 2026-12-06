# Hermes Personal Agents

Five always-on AI agents running on one small VPS with [Hermes Agent](https://github.com/NousResearch/hermes-agent), reachable from Discord and WhatsApp.

| Agent | What it does | Model (cost-tuned) |
|---|---|---|
| **Leo** (default profile) | General assistant | Venice `glm-5-3-flash-uncensored` via the official Venice plugin |
| **NutriCoach** | Logs meals from photos, text or voice notes, tracks kcal and macros, plans the day around shifts | DeepSeek V4.1 Flash (OpenRouter), native vision |
| **OpsMentor** | DevOps/SRE mentor: 24-week roadmap, daily lessons, quizzes with spaced repetition, weekly assessments, mock interviews, hands-on labs, Telegram study calls | DeepSeek V4.1 Flash; interviews and assessments on Kimi K3.1 Pro |
| **MailPilot** | Triages Gmail and writes ready-to-send reply drafts in your voice. **Cannot send** (IMAP only) | DeepSeek V4.1 Flash on Venice (private, zero retention) |
| **JobHunter** | Finds Irish DevOps/SRE/support jobs, tailors truthful one-page CVs and cover letters, runs a deterministic ATS check plus a humanize filter, tracks applications. **Never submits** | DeepSeek V4.1 Flash |

Running cost for everything: roughly €5–10/month on top of the VPS.

## Architecture

```
                 ┌──────────────── VPS (Ubuntu, 2 vCPU / 8 GB) ────────────────┐
 Discord ───────▶│  hermes-gateway (one multiplexed systemd service)          │
 (bots + routed  │   ├─ default  → Leo          (Discord bot)                   │
  threads)       │   ├─ nutri    → NutriCoach   (Discord bot + WhatsApp link)   │
 WhatsApp ──────▶│   ├─ devops   → OpsMentor    (thread routed via Leo's bot)   │
 (Baileys link)  │   ├─ mail     → MailPilot    (thread + WhatsApp group route) │
                 │   └─ jobs     → JobHunter    (thread routed via Leo's bot)   │
                 │  cron scheduler · local Whisper STT · Docker/kind labs      │
                 └─────────────────────────────────────────────────────────────┘
```

* One gateway serves every profile. Extra agents without their own bot get a Discord thread and a `gateway.profile_routes` entry, so you don't need a new bot (and its CAPTCHAs) per agent.
* Scheduled jobs are **gated by scripts**: a cheap script checks for new mail or jobs and returns `{"wakeAgent": false}` when there's nothing to do, so the LLM only runs when there is work.
* Quality and safety live in **code, not prompts**: `lint-draft.py` (no AI-sounding email drafts), `cv_lint.py` + `check_preserve.py` (humanized CVs keep every keyword and number), `ats_check.py` (real parse + keyword coverage), WhatsApp `dm_policy: allowlist` (never replies to strangers).

## Repo layout

```
agents/<name>/SOUL.md          personality + operating rules (placeholders like <YOUR_NAME>)
agents/<name>/config.yaml      model, fallbacks, aux models, STT
agents/<name>/scripts/         cron gate scripts and helpers
agents/jobhunter/skill/        job-search-agent skill (3-pass ATS → rebuild → humanize)
gateway/                       profile routes example, WhatsApp→group relay
setup/install.sh               tools: Hermes, himalaya v1.2, LibreOffice, Docker, kind, …
setup/crons.sh                 recreates all scheduled jobs
setup/hardening.sh             fail2ban + nightly backups (systemd timer, 14 days kept)
docs/setup.md                  step-by-step install
docs/lessons-learned.md        gotchas that cost hours
```

## Quick start

See **[docs/setup.md](docs/setup.md)**. In short: install Hermes → create the profiles → copy each `agents/<name>` into `~/.hermes/profiles/<name>` → fill in `.env` from `.env.example` → connect Discord/WhatsApp → run `setup/crons.sh`.

## Principles

* **Prepare, don't act:** MailPilot only writes drafts; JobHunter only prepares applications. A human sends and submits.
* **Honest CVs:** no invented skills, no hidden keywords, no fake metrics. Tailoring only reorders and rephrases what is true.
* **Private by default:** secrets live only in `~/.hermes/profiles/*/.env` on the server. Emails go to a zero-retention model.

## License
MIT
