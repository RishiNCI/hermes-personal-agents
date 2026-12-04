#!/usr/bin/env bash
# Recreates every scheduled job. Fill in the IDs first (see docs/setup.md).
set -euo pipefail
: "${OPSMENTOR_THREAD_ID:?}" "${MAILPILOT_THREAD_ID:?}" "${JOBHUNTER_THREAD_ID:?}" "${WHATSAPP_GROUP_JID:?}"
H="hermes"  # profile flag added per job

$H -p nutri cron create '5,35 8-22 * * *' \
  --name 'MailPilot → WhatsApp relay' \
  --timezone Europe/Dublin \
  --deliver "whatsapp:$WHATSAPP_GROUP_JID" \
  --script relay-mail.py \
  --no-agent

# ---- profile: devops
$H -p devops cron create '0 9 * * *' \
  --name 'Morning lesson' \
  --timezone Europe/Dublin \
  --deliver "discord:$OPSMENTOR_THREAD_ID" \
  --no-wrap-response \
  'Morning lesson time. Read /root/opsmentor/state.md and roadmap.md. If onboarding is not complete yet (no profile in state.md), do NOT send a lesson: send a short, friendly good-morning that restarts onboarding — repeat the onboarding questions he has not answered yet. Otherwise deliver today'"'"'s lesson following the Lesson format in your instructions (adapted to his level and progress), save it to /root/opsmentor/lessons/, and update state.md (lesson delivered, date).'

$H -p devops cron create '0 19 * * *' \
  --name 'Evening nudge' \
  --timezone Europe/Dublin \
  --deliver "discord:$OPSMENTOR_THREAD_ID" \
  --no-wrap-response \
  'Evening accountability check. Read /root/opsmentor/state.md. If today'"'"'s lesson/task is already marked done, reply with only [SILENT]. If onboarding is incomplete, send one short nudge to finish onboarding. Otherwise send a short motivating reminder (max 5 lines): current streak, the single smallest next step for today'"'"'s task, and a 15-minute minimum option.'

$H -p devops cron create '30 21 * * *' \
  --name 'Night quiz' \
  --timezone Europe/Dublin \
  --deliver "discord:$OPSMENTOR_THREAD_ID" \
  --no-wrap-response \
  'Night quiz. Read /root/opsmentor/state.md and review-queue.csv. If onboarding is incomplete, reply only [SILENT]. Otherwise send 5 questions: 3 on today'"'"'s topic and 2 that are due in review-queue.csv (or from earlier topics if none are due). Number them, mix short-answer and one scenario. Save them to /root/opsmentor/quizzes/ with answer keys and add new items to review-queue.csv. Tell him to reply with his answers (text or voice note).'

$H -p devops cron create '0 11 * * 0' \
  --name 'Weekly assessment' \
  --timezone Europe/Dublin \
  --deliver "discord:$OPSMENTOR_THREAD_ID" \
  --model moonshotai/kimi-k3.1-pro \
  --provider openrouter \
  --no-wrap-response \
  'Sunday weekly assessment. Read state.md, this week'"'"'s lessons and review-queue.csv. If onboarding is incomplete, reply only [SILENT]. Otherwise send this week'"'"'s 15-question assessment as defined in your instructions (MCQ, short answer, 3 scenarios, 1 practical task to verify on the server), in 2–3 messages. Save it with an answer key to /root/opsmentor/quizzes/. Ask him to answer when ready; grade and adapt next week when he replies.'

$H -p devops cron create '0 15 * * 6' \
  --name 'Mock interview' \
  --timezone Europe/Dublin \
  --deliver "discord:$OPSMENTOR_THREAD_ID" \
  --model moonshotai/kimi-k3.1-pro \
  --provider openrouter \
  --no-wrap-response \
  'Saturday mock interview. Read state.md and interviews/. If onboarding is incomplete, reply only [SILENT]. Otherwise invite him to a 30–40 minute mock interview for his target role and level, explain the format in 3 lines, and ask the FIRST question only (realistic, matched to what he has studied so far plus one stretch question later). Voice-note answers welcome.'

$H -p devops cron create '5 9 * * *' \
  --name 'Study call (morning)' \
  --timezone Europe/Dublin \
  --deliver "discord:$OPSMENTOR_THREAD_ID" \
  --script study_call.py \
  --no-agent

$H -p devops cron create '0 19 * * *' \
  --name 'Study call (evening)' \
  --timezone Europe/Dublin \
  --deliver "discord:$OPSMENTOR_THREAD_ID" \
  --script study_call.py \
  --no-agent

# ---- profile: mail
$H -p mail cron create '*/30 8-22 * * *' \
  --name 'Inbox check' \
  --timezone Europe/Dublin \
  --deliver "discord:$MAILPILOT_THREAD_ID" \
  --script check-new.py \
  --no-wrap-response \
  'The script output above lists new emails in the owner'"'"'s INBOX. Follow your Triage and Reporting rules: open (with -p) only the emails that may matter, classify every listed email, save reply drafts with /root/mailpilot/draft-reply.sh for urgent/reply items (calibrate his voice first if voice.md does not exist yet), append to /root/mailpilot/log.md, then send the inbox update. If nothing needs his attention (only noise/automated mail), reply with only [SILENT].'

# ---- profile: jobs
$H -p jobs cron create '15 9,17 * * *' \
  --name 'Discover & tailor' \
  --timezone Europe/Dublin \
  --deliver "discord:$JOBHUNTER_THREAD_ID" \
  --script discover.py \
  --no-wrap-response \
  'The script output above lists new vacancies saved in /root/job-agent/jobs/inbox/. Read each, score fit with eligibility checks, add them to the tracker, and fully tailor (3-pass workflow, ATS 85+, cv_lint and cover-letter lint passing) the best ones above the shortlist threshold, max 3 per run. Report as your instructions say, with MEDIA attachments. If none reach the threshold, send a 3-line note listing the top 3 scores and why, nothing more.'

$H -p jobs cron create '0 21 * * *' \
  --name 'Daily summary' \
  --timezone Europe/Dublin \
  --deliver "discord:$JOBHUNTER_THREAD_ID" \
  --model deepseek/deepseek-v4.1-flash-1017 \
  --provider openrouter \
  --no-wrap-response \
  'Daily job-search summary. Check Gmail with himalaya (always read with -p) in INBOX, Jobs/Applications, Jobs/Interviews and Jobs/Assessments for replies related to employers in applications/job-tracker.csv and update statuses. Then send a short summary: interviews/assessments (top, bold), new replies, applications waiting on him to apply, follow-ups due (submitted 7+ days ago with no reply: include a short ready-to-send follow-up draft), and today'"'"'s funnel numbers. If nothing changed and nothing is due, reply only [SILENT].'

