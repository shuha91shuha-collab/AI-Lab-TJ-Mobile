import json
import os
import urllib.request
import urllib.error
from .prompts import BASE_PROMPT, MODE_PROMPTS

class AIProviderError(RuntimeError):
    pass

def generate_reply(mode, language, history, message):
    key = os.getenv("GEMINI_API_KEY", "").strip()
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
    if not key:
        raise AIProviderError("На сервере не задан GEMINI_API_KEY.")
    lang_rule = {
        "ru": "Отвечай только на русском языке.",
        "tg": "Ба забони тоҷикӣ ҷавоб деҳ.",
        "auto": "Отвечай на языке сообщения пользователя: русском или таджикском."
    }[language]
    contents = []
    for item in history:
        role = "model" if item["role"] in ("model", "assistant") else "user"
        contents.append({"role": role, "parts": [{"text": item["content"]}]})
    contents.append({"role": "user", "parts": [{"text": message}]})
    body = {
        "systemInstruction": {"parts": [{"text": BASE_PROMPT + "\n\n" + MODE_PROMPTS[mode] + "\n\n" + lang_rule}]},
        "contents": contents,
        "generationConfig": {"temperature": 0.55, "maxOutputTokens": 4096}
    }
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
    req = urllib.request.Request(url, data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=90) as response:
            data = json.loads(response.read().decode("utf-8"))
        candidates = data.get("candidates") or []
        if not candidates:
            raise AIProviderError("Gemini вернул пустой ответ. Проверьте доступность модели и квоту API.")
        parts = candidates[0].get("content", {}).get("parts", [])
        answer = "\n".join(p.get("text", "") for p in parts if p.get("text"))
        if not answer:
            raise AIProviderError("Gemini не вернул текстовый ответ.")
        return answer
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:1200]
        raise AIProviderError(f"Gemini HTTP {exc.code}: {detail}") from exc
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise AIProviderError(f"Ошибка соединения с Gemini API: {exc}") from exc
