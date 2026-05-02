# classifier.py
from llm_client import LLMClient

# Senders and subjects to always ignore
IGNORE_SENDERS = [
    "noreply", "no-reply", "donotreply", "do-not-reply",
    "notifications", "alerts", "mailer", "newsletter",
    "linkedin.com", "twitter.com", "facebook.com",
    "google.com", "microsoft.com", "amazon.com",
    "automated", "system", "support", "info@",
    "subscriptions", "digest"
]

IGNORE_SUBJECTS = [
    "accepted your invitation",
    "connected with you",
    "viewed your profile",
    "newsletter",
    "unsubscribe",
    "notification",
    "alert",
    "verify your",
    "confirm your",
    "password reset",
    "sign in",
    "invoice",
    "receipt",
    "order confirmation",
    "your account",
    "weekly digest",
    "daily digest",
    "new message on",
    "commented on",
    "liked your"
]

class EmailClassifier:
    def __init__(self):
        self.llm = LLMClient()

    def is_automated(self, sender, subject):
        """Check if email is automated/notification — should be ignored"""
        sender_lower = sender.lower()
        subject_lower = subject.lower()

        for pattern in IGNORE_SENDERS:
            if pattern in sender_lower:
                return True

        for pattern in IGNORE_SUBJECTS:
            if pattern in subject_lower:
                return True

        return False

    def classify(self, sender, subject, body):
        """
        Returns 'simple', 'complex', or 'ignore'
        """
        # Pre-filter — skip automated emails entirely
        if self.is_automated(sender, subject):
            return "ignore"

        prompt = f"""Classify this email as SIMPLE, COMPLEX or IGNORE.

IGNORE:  automated notifications, newsletters, LinkedIn alerts,
         social media updates, marketing emails, receipts,
         any email that does not require a personal reply

SIMPLE:  meeting confirmations, thank you notes, basic questions
         with clear answers, short acknowledgements from real people

COMPLEX: complaints, sensitive topics, multi-part questions,
         emails needing careful personal judgement

Respond with exactly one word: SIMPLE, COMPLEX or IGNORE

Sender: {sender}
Subject: {subject}
Body: {body[:300]}

Classification:"""

        result = self.llm.generate(prompt)

        if result:
            result_upper = result.upper()
            if "IGNORE" in result_upper:
                return "ignore"
            if "SIMPLE" in result_upper:
                return "simple"

        return "complex"  # default to complex if unsure