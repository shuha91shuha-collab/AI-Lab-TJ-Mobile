# AI Assistant TJ — Backend deployment

## Render service settings
- Repository: shuha91shuha-collab/AI-Lab-TJ-Mobile
- Branch: main
- Root Directory: backend
- Runtime: Python 3
- Build: pip install -r requirements.txt
- Start: uvicorn app.main:app --host 0.0.0.0 --port $PORT
- Health check: /health

## Environment
Required: GEMINI_API_KEY.
Recommended: GEMINI_MODEL=gemini-2.5-flash.
For persistent chat history, set DATABASE_URL to the Internal Database URL of the existing Render PostgreSQL service ai-assistant-tj-db. Without it the service uses temporary SQLite storage, which is not persistent across instance replacement.

Never put API keys in the repository or Android app.

## Verification
GET /health should return {"status":"ok","service":"AI Assistant TJ API"}.
POST /v1/chat accepts user_id, mode, language, message and optional conversation_id.
