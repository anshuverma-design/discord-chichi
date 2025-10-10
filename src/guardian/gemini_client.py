import json
import logging
import requests
from typing import Any, Dict

logger = logging.getLogger(__name__)

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"

PROMPT_TEMPLATE = (
    "You are a content moderation and positivity detector for a Discord server.\n"
    "Classify the following message and return STRICT JSON with these fields: \n"
    "{\n"
    "  \"flagged\": boolean, // true if harmful/abusive/profane\n"
    "  \"reasons\": string[], // reasons like ['abuse','profanity','harassment']\n"
    "  \"good_advice\": boolean, // true if the message gives polite, helpful advice\n"
    "  \"problem_solved\": boolean, // true if the message solves someone's problem\n"
    "  \"praise\": boolean, // true if the message praises or thanks someone for help\n"
    "  \"language\": string // detected language code (e.g., 'en', 'es', 'hi', 'fr', etc.)\n"
    "}\n"
    "Do not include any extra commentary, only raw JSON.\n"
    "Message: \n" 
)

FATHERLY_RESPONSE_PROMPT = (
    "You are a wise, caring father figure (父) for a Discord community. A user has used inappropriate language.\n"
    "Create a SHORT, warm, and fatherly response (2-3 sentences max) that:\n"
    "1. Shows you care about them and their growth\n"
    "2. Gently explains why their words were hurtful\n"
    "3. Encourages them to do better\n"
    "4. Is specific to their violation reasons\n"
    "5. MUST be written in the SAME language as the user's message\n\n"
    "Return ONLY JSON with this structure:\n"
    "{{\n"
    "  \"response\": \"your fatherly message here\"\n"
    "}}\n\n"
    "User's message: {message}\n"
    "Violation reasons: {reasons}\n"
    "Detected language: {language}\n"
    "Hearts deducted: {penalty}\n"
    "Remaining hearts: {hearts_now}\n\n"
    "Remember: Be warm, brief, and speak in their language. Show disappointment but also hope.\n"
)


def analyze_message(api_key: str, text: str) -> Dict[str, Any]:
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": PROMPT_TEMPLATE + text}
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0,
            "topP": 0.1,
            "topK": 32,
            "maxOutputTokens": 256,
            "responseMimeType": "application/json"
        }
    }
    headers = {
        "Content-Type": "application/json",
        "X-goog-api-key": api_key,
    }
    try:
        res = requests.post(GEMINI_URL, headers=headers, json=payload, timeout=15)
        res.raise_for_status()
        data = res.json()
        # The response JSON may include candidates -> content -> parts -> text
        text_out = None
        try:
            text_out = data["candidates"][0]["content"]["parts"][0]["text"]
        except Exception:
            # Fallback to raw
            text_out = json.dumps(data)
        result = {
            "flagged": False,
            "reasons": [],
            "good_advice": False,
            "problem_solved": False,
            "praise": False,
            "language": "en",
        }
        if text_out:
            try:
                parsed = json.loads(text_out)
                result.update({
                    "flagged": bool(parsed.get("flagged", False)),
                    "reasons": list(parsed.get("reasons", []) or []),
                    "good_advice": bool(parsed.get("good_advice", False)),
                    "problem_solved": bool(parsed.get("problem_solved", False)),
                    "praise": bool(parsed.get("praise", False)),
                    "language": str(parsed.get("language", "en")),
                })
            except json.JSONDecodeError:
                logger.warning("Gemini non-JSON output, treating as not flagged")
        return result
    except requests.HTTPError as e:
        logger.error("Gemini API HTTP error: %s", e)
    except Exception as e:
        logger.error("Gemini API error: %s", e)
    return {"flagged": False, "reasons": [], "good_advice": False, "problem_solved": False, "language": "en"}


def generate_fatherly_response(
    api_key: str,
    message: str,
    reasons: list,
    language: str,
    penalty: int,
    hearts_now: int
) -> str:
    """Generate a warm, fatherly response using Gemini AI in the user's language."""
    prompt = FATHERLY_RESPONSE_PROMPT.format(
        message=message,
        reasons=", ".join(reasons) if reasons else "inappropriate content",
        language=language,
        penalty=penalty,
        hearts_now=hearts_now
    )
    
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.8,  # More creative for varied responses
            "topP": 0.9,
            "topK": 40,
            "maxOutputTokens": 300,
            "responseMimeType": "application/json"
        }
    }
    headers = {
        "Content-Type": "application/json",
        "X-goog-api-key": api_key,
    }
    
    try:
        res = requests.post(GEMINI_URL, headers=headers, json=payload, timeout=15)
        res.raise_for_status()
        data = res.json()
        
        text_out = None
        try:
            text_out = data["candidates"][0]["content"]["parts"][0]["text"]
        except Exception:
            pass
        
        if text_out:
            try:
                parsed = json.loads(text_out)
                response = parsed.get("response", "")
                if response:
                    return response
            except json.JSONDecodeError:
                logger.warning("Failed to parse fatherly response JSON")
    except Exception as e:
        logger.error(f"Failed to generate fatherly response: {e}")
    
    # Fallback to a generic fatherly message if Gemini fails
    return (
        f"My child, I'm disappointed to see such words from you. "
        f"You've lost {penalty}❤️ and now have {hearts_now}❤️. "
        f"I know you can do better. Let's keep our community respectful. 🤝"
    )
