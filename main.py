# main.py
import time
import json
from datetime import datetime
from email_client import EmailClient
from classifier import EmailClassifier
from responder import EmailResponder
import config

email_client = EmailClient()
classifier = EmailClassifier()
responder = EmailResponder()

LOG_PATH = "logs/audit.jsonl"

def log_action(email_data, complexity, action, response):
    entry = {
        "timestamp": datetime.now().isoformat(),
        "from": email_data["sender"],
        "subject": email_data["subject"],
        "complexity": complexity,
        "action": action,
        "response_preview": response[:100] if response else ""
    }
    with open(LOG_PATH, "a") as f:
        f.write(json.dumps(entry) + "\n")

# main.py — update process_emails() function only
def process_emails():
    print(f"\n🔍 Checking for new emails at {datetime.now().strftime('%H:%M:%S')}")

    unread = email_client.get_unread_emails()

    if not unread:
        print("📭 No new emails")
        return

    for em in unread:
        print(f"\n📧 Processing: {em['subject']} from {em['sender']}")

        # Step 1 — Classify
        complexity = classifier.classify(
            em["sender"], em["subject"], em["body"]
        )
        print(f"   Classification: {complexity.upper()}")

        # Step 2 — Skip ignored emails
        if complexity == "ignore":
            print("   ⏭️  Skipping — automated/notification email")
            email_client.mark_as_read(em["id"])
            log_action(em, "ignore", "skipped", "")
            continue

        # Step 3 — Generate response
        response = responder.generate_response(
            em["sender"],
            em.get("sender_name", ""),
            em["subject"],
            em["body"]
        )

        if not response:
            print("   ⚠️  Could not generate response — skipping")
            continue

        print(f"   Response preview: {response[:100]}...")

        # Step 4 — Act based on complexity
        if complexity == "simple":
            success = email_client.send_email(
                em["sender"],
                em.get("sender_name", ""),
                em["subject"],
                response
            )
            action = "auto_sent" if success else "send_failed"
        else:
            success = email_client.save_draft(
                em["sender"],
                em.get("sender_name", ""),
                em["subject"],
                response
            )
            action = "draft_saved" if success else "draft_failed"

        # Step 5 — Mark as read + log
        email_client.mark_as_read(em["id"])
        log_action(em, complexity, action, response)

    print("\n✅ Processing complete")

def main():
    print("🚀 Email Responder started")
    print(f"   Polling every {config.POLL_INTERVAL} seconds")
    print(f"   Logged in as: {config.EMAIL}")
    print("   Press Ctrl+C to stop\n")

    process_emails()

    while True:
        time.sleep(config.POLL_INTERVAL)
        process_emails()

if __name__ == "__main__":
    main()