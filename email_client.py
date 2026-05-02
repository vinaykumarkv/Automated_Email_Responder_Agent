# email_client.py
import requests
import json
import base64
import config
from auth import get_access_token

GRAPH_BASE = "https://graph.microsoft.com/v1.0/me"

class EmailClient:
    def __init__(self):
        self.access_token = None
        self.refresh_token()

    def refresh_token(self):
        """Get fresh access token"""
        self.access_token = get_access_token()
        self.headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
        print("✅ Graph API connected")

    def get_unread_emails(self):
        """Fetch unread emails from inbox via Graph API"""
        emails = []
        try:
            # Refresh token before every call — no recursive retry
            self.refresh_token()
            
            response = requests.get(
                f"{GRAPH_BASE}/mailFolders/inbox/messages"
                f"?$filter=isRead eq false"
                f"&$select=id,subject,from,body,receivedDateTime"
                f"&$top=10"
                f"&$orderby=receivedDateTime desc",
                headers=self.headers
            )

            if response.status_code == 401:
                print(f"❌ Auth failed — check Azure API permissions")
                print(f"   Response: {response.json().get('error', {}).get('message', '')}")
                return emails

            if response.status_code == 403:
                print(f"❌ Permission denied — Mail.Read not granted in Azure portal")
                return emails

            if response.status_code != 200:
                print(f"❌ Failed to fetch emails: {response.status_code}")
                print(f"   {response.text[:200]}")
                return emails

            data = response.json()
            messages = data.get("value", [])

            for msg in messages:
                body_content = msg.get("body", {}).get("content", "")
                body_type = msg.get("body", {}).get("contentType", "text")

                if body_type == "html":
                    import re
                    body_content = re.sub(r'<[^>]+>', ' ', body_content)
                    body_content = ' '.join(body_content.split())

                emails.append({
                    "id": msg["id"],
                    "subject": msg.get("subject", "(no subject)"),
                    "sender": msg.get("from", {})
                                .get("emailAddress", {})
                                .get("address", ""),
                    "sender_name": msg.get("from", {})
                                    .get("emailAddress", {})
                                    .get("name", ""),
                    "body": body_content[:2000]
                })

            print(f"📬 Found {len(emails)} unread email(s)")

        except Exception as e:
            print(f"❌ Error fetching emails: {e}")

        return emails

    def send_email(self, to, to_name, subject, body):
        """Send email via Graph API"""
        try:
            payload = {
                "message": {
                    "subject": f"Re: {subject}",
                    "body": {
                        "contentType": "Text",
                        "content": body
                    },
                    "toRecipients": [
                        {
                            "emailAddress": {
                                "address": to,
                                "name": to_name
                            }
                        }
                    ]
                },
                "saveToSentItems": True
            }

            response = requests.post(
                f"{GRAPH_BASE}/sendMail",
                headers=self.headers,
                json=payload
            )

            if response.status_code == 401:
                self.refresh_token()
                return self.send_email(to, to_name, subject, body)

            if response.status_code == 202:
                print(f"✅ Auto-reply sent to {to}")
                return True
            else:
                print(f"❌ Send failed: {response.status_code} {response.text}")
                return False

        except Exception as e:
            print(f"❌ Failed to send email: {e}")
            return False

    def save_draft(self, to, to_name, subject, body):
        """Save response as draft via Graph API"""
        try:
            payload = {
                "subject": f"Re: {subject}",
                "body": {
                    "contentType": "Text",
                    "content": body
                },
                "toRecipients": [
                    {
                        "emailAddress": {
                            "address": to,
                            "name": to_name
                        }
                    }
                ]
            }

            response = requests.post(
                f"{GRAPH_BASE}/mailFolders/Drafts/messages",
                headers=self.headers,
                json=payload
            )

            if response.status_code == 401:
                self.refresh_token()
                return self.save_draft(to, to_name, subject, body)

            if response.status_code == 201:
                print(f"✅ Draft saved for {to}")
                return True
            else:
                print(f"❌ Draft failed: {response.status_code} {response.text}")
                return False

        except Exception as e:
            print(f"❌ Failed to save draft: {e}")
            return False

    def mark_as_read(self, msg_id):
        """Mark email as read via Graph API"""
        try:
            response = requests.patch(
                f"{GRAPH_BASE}/messages/{msg_id}",
                headers=self.headers,
                json={"isRead": True}
            )

            if response.status_code == 200:
                print("   ✅ Marked as read")
            else:
                print(f"   ⚠️ Could not mark as read: {response.status_code}")

        except Exception as e:
            print(f"❌ Mark as read failed: {e}")