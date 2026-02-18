import os
from dotenv import load_dotenv
from pathlib import Path

# Load .env
env_path = Path('.env')
print(f".env exists: {env_path.exists()}")
load_dotenv(env_path)

# Check token
token = os.getenv('HF_TOKEN')
print(f"HF_TOKEN loaded: {bool(token)}")
if token:
    print(f"Token starts with: {token[:15]}...")
else:
    print("Token is None or empty")
