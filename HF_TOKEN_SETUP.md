# HuggingFace Token Setup

## Get Your Token

1. Go to https://huggingface.co/settings/tokens
2. Create a new token (Read access is sufficient)
3. Accept the Mistral license at https://huggingface.co/mistralai/Mistral-7B-Instruct-v0.2

## Set Up Environment

**Option 1: Create .env file (Recommended)**

```bash
# Copy the example file
cp .env.example .env

# Edit .env and replace with your token
HF_TOKEN=hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

**Option 2: Set environment variable**

**Windows PowerShell:**
```powershell
$env:HF_TOKEN="hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

**Windows CMD:**
```cmd
set HF_TOKEN=hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

**Linux/Mac:**
```bash
export HF_TOKEN=hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

## Security Note

✅ `.env` is already in `.gitignore` - your token will NOT be committed to git

⚠️ Never commit your HuggingFace token to version control!
