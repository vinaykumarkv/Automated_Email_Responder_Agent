# 📧 Automated Email Responder

> A fully local, privacy-first automated email assistant that reads your Outlook inbox, classifies emails using a local LLM, and either auto-replies to simple emails or saves drafts for complex ones — with zero cloud dependency except Microsoft OAuth2 authentication.

---

## Overview

This project uses **Microsoft Graph API** to monitor your Outlook inbox and **Ollama + Phi-3 Mini** (running fully locally) to generate contextual email responses. Every inference is logged for auditability. No email content ever leaves your machine.

```
Outlook Web (outlook.com)
        ↓
Microsoft Graph API (OAuth2)
        ↓
Python polling service (local, always on)
        ↓
Ollama + Phi-3 Mini (local LLM)
        ↓
    ┌───┴───┐
Simple?     Complex?
    ↓           ↓
Auto-send    Save as
via Graph    Draft in
API          Outlook
```

---

## Features

- **Automated email classification** — simple vs complex vs ignore using local LLM
- **Smart ignore filter** — skips LinkedIn notifications, newsletters, automated alerts
- **Context-aware responses** — generates replies based only on email content
- **Draft mode for complex emails** — saves to Outlook Drafts for your review
- **Auto-send for simple emails** — meeting confirmations, acknowledgements, quick replies
- **Full audit logging** — every action logged to `logs/audit.jsonl`
- **Token caching** — OAuth2 token cached locally, silent refresh after first login
- **Force draft mode** — safety switch to disable auto-send during testing
- **Fully local LLM** — Phi-3 Mini via Ollama, no data sent to external AI services

---

## Tech Stack

| Component | Technology |
|---|---|
| Email provider | Microsoft Outlook (outlook.com) |
| Email API | Microsoft Graph API v1.0 |
| Authentication | OAuth2 device flow via MSAL |
| Local LLM | Phi-3 Mini via Ollama |
| Language | Python 3.10+ |
| Key packages | `msal`, `requests`, `ollama`, `python-dotenv`, `schedule` |

---

## Project Structure

```
email_responder/
├── .env                  ← credentials (never commit)
├── config.py             ← settings and thresholds
├── auth.py               ← Microsoft OAuth2 token flow
├── email_client.py       ← Graph API read/send/draft
├── classifier.py         ← email classification (simple/complex/ignore)
├── responder.py          ← LLM response generation
├── main.py               ← main polling loop
├── token_cache.json      ← auto-created on first login (never commit)
├── logs/
│   └── audit.jsonl       ← action audit trail
└── tests/
    ├── test_imap.py       ← IMAP debug script
    ├── test_token.py      ← OAuth2 token debug script
    └── test_responder.py  ← LLM response testing
```

---

## Prerequisites

- Python 3.10+
- Windows / Mac / Linux
- Personal Microsoft account (outlook.com / hotmail / live)
- [Ollama](https://ollama.com) installed locally
- Phi-3 Mini pulled via Ollama
- Microsoft Azure app registration (free, personal account)

---

## Setup

### Step 1 — Install Ollama and Phi-3 Mini

Download and install Ollama from [ollama.com](https://ollama.com/download), then pull the model:

```bash
ollama pull phi3:mini
```

Verify it works:

```bash
ollama run phi3:mini "Reply to: Can we meet tomorrow?"
```

### Step 2 — Register Microsoft Azure App

1. Go to [portal.azure.com](https://portal.azure.com)
2. Search **App registrations** → **New registration**
   - Name: `email-responder`
   - Supported account types: **Personal Microsoft accounts only**
   - Redirect URI: Platform = `Public client/native`, URI = `http://localhost`
3. Copy the **Application (client) ID** from the overview page
4. Go to **API Permissions** → **Add a permission** → **Microsoft Graph** → **Delegated**:
   - `Mail.Read`
   - `Mail.Send`
   - `Mail.ReadWrite`
   - `User.Read`
5. Go to **Authentication** → **Advanced settings** → Enable **Allow public client flows** → Save

> ⚠️ **Note:** If your personal Microsoft account was previously linked to a company Azure tenant, go to [myaccount.microsoft.com/organizations](https://myaccount.microsoft.com/organizations) and leave the company organisation before registering the app.

### Step 3 — Install Python Dependencies

```bash
pip install msal requests python-dotenv schedule
```

### Step 4 — Configure Environment

Create a `.env` file in the project root:

```env
EMAIL=your_email@outlook.com
CLIENT_ID=your_azure_application_client_id
TENANT_ID=consumers
IMAP_SERVER=outlook.office365.com
SMTP_SERVER=smtp-mail.outlook.com
SMTP_PORT=587
POLL_INTERVAL=60
YOUR_NAME=Your Name
```

> ⚠️ Never commit `.env` or `token_cache.json` to version control.

---

## Usage

### Run the responder

```bash
python main.py
```

**First run only** — you will be prompted to authenticate:

```
🔐 Authentication required
==================================================
  ACTION REQUIRED — Login to Microsoft
==================================================
  1. Open browser and go to: https://www.microsoft.com/link
  2. Enter this code:         XXXXXXXX
  3. Sign in with:            your_email@outlook.com
==================================================
```

Complete the login in browser, accept the permissions, and the service starts automatically. The token is cached locally — subsequent runs authenticate silently for up to 90 days.

### Normal operation

```
🚀 Email Responder started
   Polling every 60 seconds
   Logged in as: your_email@outlook.com

🔍 Checking for new emails at 14:32:01
📬 Found 2 unread email(s)

📧 Processing: Quick question from john@example.com
   Classification: SIMPLE
   Response preview: Hi John, thank you for your email...
   ✅ Auto-reply sent to john@example.com
   ✅ Marked as read

📧 Processing: Project proposal from client@company.com
   Classification: COMPLEX
   Response preview: Dear Sarah, thank you for sending...
   ✅ Draft saved for client@company.com
   ✅ Marked as read

✅ Processing complete
```

---

## Configuration Options

| Setting | Default | Description |
|---|---|---|
| `POLL_INTERVAL` | `60` | Seconds between inbox checks |
| `YOUR_NAME` | `""` | Name used in email sign-offs |
| `OLLAMA_MODEL` | `phi3:mini` | Local LLM model via Ollama |
| `FORCE_DRAFT_MODE` | `False` | Set `True` to disable auto-send during testing |

### Force Draft Mode (recommended during testing)

Set in `config.py` to save all responses as drafts regardless of classification:

```python
FORCE_DRAFT_MODE = True
```

---

## Email Classification Logic

| Classification | Action | Examples |
|---|---|---|
| `IGNORE` | Mark as read, skip | LinkedIn notifications, newsletters, automated alerts, noreply senders |
| `SIMPLE` | Auto-send reply | Meeting confirmations, thank you notes, quick acknowledgements |
| `COMPLEX` | Save as draft | Complaints, multi-part questions, sensitive topics, unknown senders |

---

## Audit Log

Every action is logged to `logs/audit.jsonl`:

```json
{
  "timestamp": "2026-05-02T14:32:01",
  "from": "john@example.com",
  "subject": "Quick question",
  "complexity": "simple",
  "action": "auto_sent",
  "response_preview": "Hi John, thank you for your email..."
}
```

---

## Safety and Limitations

- **Enable `FORCE_DRAFT_MODE = True`** during initial testing — review at least 20 consecutive drafts before enabling auto-send
- The local LLM may occasionally hallucinate details not present in the email — the strict prompt mitigates this but does not eliminate it entirely
- Auto-send is only triggered for emails classified as SIMPLE — all others are saved as drafts
- No email content is sent to external services — the LLM runs entirely on your local machine
- `token_cache.json` contains your OAuth2 refresh token — keep it secure and never commit it

---

## Known Issues

- Microsoft personal accounts do not support IMAP with app passwords (deprecated October 2024) — this project uses Graph API as a workaround
- Personal accounts linked to a company Azure tenant may experience login redirection — see setup note in Step 2
- Phi-3 Mini may produce verbose responses — reduce `max_tokens` in `llm_client.py` if needed

---

## Roadmap

- [ ] Attachment handling — summarise and reference attachments in replies
- [ ] Sender whitelist / blacklist — always auto-reply or always draft for specific senders
- [ ] Web UI dashboard — view logs, pending drafts, and classification history
- [ ] Swap LLM backend — support Mistral 7B or Llama 3.2 for better response quality
- [ ] Calendar integration — check availability before suggesting meeting times
- [ ] Multi-account support — monitor multiple inboxes simultaneously

---

## Related Projects

This project is a standalone utility built alongside **[VATSA](https://github.com/vinaykumarkv/VATSA)** — a unified five-modality AI architecture (Video, Audio, Text, Sensory, Action). The email responder demonstrates practical agentic AI applied to a real-world task, using the same local-first, privacy-preserving principles that guide the VATSA project.

---

## License

MIT License — see [LICENSE](LICENSE) for details.

---

## Author

**Vinay Kumar K V** — London, UK

DBA in AI & ML — Walsh College | PGP in AI & ML — Texas McCombs School of Business

[GitHub](https://github.com/vinaykumarkv) · [VATSA Project](https://github.com/vinaykumarkv/VATSA)

---

*Built with local-first AI principles — your data stays on your machine.*
