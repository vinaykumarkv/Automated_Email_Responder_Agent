# auth.py
import msal
import os
import config

SCOPES = [
    "https://graph.microsoft.com/Mail.Read",
    "https://graph.microsoft.com/Mail.Send",
    "https://graph.microsoft.com/Mail.ReadWrite",
    "https://graph.microsoft.com/User.Read"
]

TOKEN_CACHE_FILE = "token_cache.json"

def load_cache():
    cache = msal.SerializableTokenCache()
    if os.path.exists(TOKEN_CACHE_FILE):
        with open(TOKEN_CACHE_FILE, "r") as f:
            cache.deserialize(f.read())
    return cache

def save_cache(cache):
    if cache.has_state_changed:
        with open(TOKEN_CACHE_FILE, "w") as f:
            f.write(cache.serialize())

def get_app(cache):
    # PublicClientApplication is correct for device flow
    # client_secret is not used here — personal accounts
    # use delegated permissions via device flow only
    return msal.PublicClientApplication(
        client_id=config.CLIENT_ID,
        authority="https://login.microsoftonline.com/consumers",
        token_cache=cache
    )

def get_access_token():
    cache = load_cache()
    app = get_app(cache)

    # Try silent refresh first
    accounts = app.get_accounts()
    if accounts:
        result = app.acquire_token_silent(SCOPES, account=accounts[0])
        if result and "access_token" in result:
            save_cache(cache)
            print("✅ Token refreshed silently")
            return result["access_token"]

    # Fall back to device flow
    print("\n🔐 Authentication required")
    flow = app.initiate_device_flow(scopes=SCOPES)

    if "user_code" not in flow:
        raise Exception(f"❌ Device flow failed: {flow.get('error_description')}")

    print("\n" + "="*50)
    print("  ACTION REQUIRED — Login to Microsoft")
    print("="*50)
    print(f"  1. Open browser and go to: {flow['verification_uri']}")
    print(f"  2. Enter this code:         {flow['user_code']}")
    print(f"  3. Sign in with:            {config.EMAIL}")
    print("="*50 + "\n")

    result = app.acquire_token_by_device_flow(flow)

    if "access_token" in result:
        save_cache(cache)
        print("✅ Authentication successful")
        return result["access_token"]
    else:
        raise Exception(f"❌ Auth failed: {result.get('error_description')}")

def get_oauth2_string(email, access_token):
    return f"user={email}\x01auth=Bearer {access_token}\x01\x01"