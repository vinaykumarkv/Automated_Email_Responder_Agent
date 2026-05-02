# test_imap.py - temporary debug script
import imaplib
import base64
from auth import get_access_token
import config

print("Getting token...")
token = get_access_token()
print(f"Token received: {token[:50]}...")
import json, base64
token_parts = token.split(".")
if len(token_parts) > 1:
    padding = 4 - len(token_parts[1]) % 4
    padded = token_parts[1] + "=" * padding
    payload = json.loads(base64.b64decode(padded).decode("utf-8"))
    print(f"Token audience: {payload.get('aud')}")
    print(f"Token scopes:   {payload.get('scp')}")
# Build and print auth string for inspection
auth_string = f"user={config.EMAIL}\x01auth=Bearer {token}\x01\x01"
auth_bytes = base64.b64encode(auth_string.encode("ascii"))
print(f"Auth string encoded: {auth_bytes[:50]}...")

# Try IMAP connection
print("\nConnecting to IMAP...")
try:
    imap = imaplib.IMAP4_SSL("outlook.office365.com", 993)
    print("✅ IMAP SSL connected")
    
    # Print server capabilities
    print(f"Server capabilities: {imap.capabilities}")
    
    # Try authentication
    imap.authenticate("XOAUTH2", lambda x: auth_bytes)
    print("✅ XOAUTH2 authenticated")
    
except imaplib.IMAP4.error as e:
    print(f"❌ IMAP error: {e}")
    
    # Try alternative server
    print("\nTrying alternative server: imap-mail.outlook.com")
    try:
        imap2 = imaplib.IMAP4_SSL("imap-mail.outlook.com", 993)
        print("✅ Connected to alternative server")
        print(f"Capabilities: {imap2.capabilities}")
        imap2.authenticate("XOAUTH2", lambda x: auth_bytes)
        print("✅ XOAUTH2 authenticated on alternative server")
    except Exception as e2:
        print(f"❌ Alternative server also failed: {e2}")