# test_token.py
import json
import base64
from auth import get_access_token

token = get_access_token()
print(f"\nToken length: {len(token)}")
print(f"Token format: {'JWT' if token.count('.') == 2 else 'Opaque'}")
print(f"Token start: {token[:80]}")

# Only decode if JWT
if token.count(".") == 2:
    try:
        parts = token.split(".")
        padding = 4 - len(parts[1]) % 4
        padded = parts[1] + "=" * padding
        payload = json.loads(base64.b64decode(padded).decode("utf-8"))
        print(f"\nToken audience : {payload.get('aud')}")
        print(f"Token scopes   : {payload.get('scp')}")
        print(f"Token issuer   : {payload.get('iss')}")
    except Exception as e:
        print(f"Decode error: {e}")
else:
    print("\n⚠️ Opaque token — not JWT")
    print("This token format does NOT work with IMAP XOAUTH2")
    print("Need JWT token with audience: https://outlook.office.com")