# Example Gmail Credentials

This file (`credentials.json`) should be downloaded from Google Cloud Console.

## Steps to Get Gmail Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com)

2. Create a new project:
   - Click dropdown at top
   - Click "NEW PROJECT"
   - Name it "AI Employee"

3. Enable Gmail API:
   - Search for "Gmail API"
   - Click "Enable"

4. Create OAuth 2.0 Credentials:
   - Go to "Credentials" on left sidebar
   - Click "Create Credentials" → "OAuth 2.0 Client IDs"
   - Application type: "Desktop application"
   - Download JSON

5. Save as `credentials.json` in project root:
   ```bash
   cp ~/Downloads/credentials.json ~/ai-employee/credentials.json
   ```

6. First run will open browser for authorization:
   ```bash
   python -m ai_employee.orchestrator
   # Follow browser prompts to authorize
   ```

## Example credentials.json Structure

```json
{
  "installed": {
    "client_id": "1234567890-abc...xyz.apps.googleusercontent.com",
    "project_id": "ai-employee-123456",
    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
    "token_uri": "https://oauth2.googleapis.com/token",
    "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
    "client_secret": "GOCSPX-abc...xyz",
    "redirect_uris": ["http://localhost"]
  }
}
```

**Never commit this file to git!**
