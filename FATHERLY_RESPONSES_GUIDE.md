# 🧑 Fatherly Responses - User Guide

## What's New?

Discord Guardian now responds to inappropriate language with **personalized, caring messages** in your own language! Instead of cold, robotic warnings, the bot acts like a wise father figure (父) who wants to help you grow.

## How It Works

### Before ❌
When you used abusive language, you'd get:
```
⚠️ Your message was flagged for: abuse, harassment. 10❤️ deducted. 
Current: 40❤️. Please keep it polite.
```

### Now ✅
The bot responds with warmth and understanding in **your language**:

**English:**
> "My child, those words hurt others and yourself. You've lost 10❤️ and now have 40❤️. I know you're better than this—let's see your kindness shine. 🤝"

**Spanish:**
> "Hijo mío, esas palabras lastiman a otros. Has perdido 10❤️ y ahora tienes 35❤️. Sé que puedes ser mejor—muéstrame tu lado amable. 🤝"

**Hindi:**
> "बेटा, ये शब्द दूसरों को दुख देते हैं। 10❤️ कम हो गए, अब 30❤️ बचे हैं। मुझे विश्वास है तुम बेहतर कर सकते हो। 🤝"

## Key Features

### 🌍 Automatic Language Detection
- The bot detects what language you're speaking
- Responds in the **same language** automatically
- Works with dozens of languages

### 💝 Context-Aware Responses
- Each response is tailored to what you said
- Different messages for different violations (abuse vs profanity vs harassment)
- Never repeats the same response twice

### 🎯 Still Fair
- You still lose hearts for violations (default: -10❤️)
- The rules haven't changed, just the way we talk to you
- Kicks still happen at 0❤️

### 🛡️ Special Users Protected
- If you're a special user (admin, VIP, etc.), you're still exempt from penalties
- The bot won't respond to your messages with warnings

## Examples by Language

### English
**Violation:** "You're an idiot!"
**Response:** 
> "My child, words like that hurt people. You've lost 10❤️ (now at 40❤️). I believe in your better nature—show it to us. 💪"

### French
**Violation:** "Tu es stupide!"
**Response:**
> "Mon enfant, ces mots blessent. Tu as perdu 10❤️ (maintenant à 40❤️). Je sais que tu peux mieux faire—montre-nous ta gentillesse. 🤝"

### Japanese
**Violation:** "バカ野郎！"
**Response:**
> "子よ、その言葉は人を傷つける。10❤️を失い、今40❤️だ。あなたならもっと良くできる。優しさを見せてくれ。🙏"

### Arabic
**Violation:** "أنت غبي!"
**Response:**
> "يا بني، هذه الكلمات تؤذي الآخرين. لقد خسرت 10❤️ والآن لديك 40❤️. أعلم أنك أفضل من هذا—أرني لطفك. 🤝"

## Why This Change?

### The Problem
- Robotic messages made people defensive
- Users didn't feel understood
- Language barriers created confusion
- Punishments felt impersonal

### The Solution
- **Empathy:** Responses show we care about you
- **Multilingual:** Everyone understands in their own language
- **Personal:** Each message is unique and contextual
- **Effective:** Encourages change without shame

## What Happens Behind the Scenes

1. You send a message with inappropriate content
2. Bot analyzes the message with AI (Google Gemini)
3. Bot detects:
   - That the message violates rules
   - What specific violations occurred (abuse, profanity, etc.)
   - What language you're speaking
4. Bot generates a **personalized fatherly response** in your language
5. Bot deducts hearts and replies to your message
6. Your role updates if necessary

## FAQ

### Will this use more API calls?
Yes, one extra Gemini API call per flagged message. But the improved user experience is worth it!

### What if the AI fails?
The bot has a fallback message in English. You'll still get a caring response, just not as personalized.

### Can I disable this feature?
Currently, no. But you can adjust the tone by editing the prompt in `src/guardian/gemini_client.py`.

### Does this work for all languages?
Gemini supports 100+ languages. It should work for most major languages and many regional ones.

### Will responses be the same every time?
No! The AI generates unique responses each time, so you won't see repetitive messages.

### Can I test this without violating rules?
Yes! Admins can use the test script:
```powershell
python test_fatherly_response.py
```

## For Server Admins

### Customizing the Tone

You can adjust how "fatherly" or strict the responses are:

1. Open `src/guardian/gemini_client.py`
2. Find `FATHERLY_RESPONSE_PROMPT`
3. Modify the instructions:
   - Make it stricter: "Be firm and direct"
   - Make it gentler: "Be extremely understanding"
   - Add humor: "Include light humor when appropriate"
4. Restart the bot

### Adjusting Response Length

In `generate_fatherly_response()`:
- Change `maxOutputTokens`: 300 (longer) or 150 (shorter)
- Modify the prompt: "2-3 sentences" → "1 sentence" or "3-4 sentences"

### Changing Creativity

Adjust `temperature` in the generation config:
- `0.5`: More consistent, predictable
- `0.8`: Balanced (current)
- `1.0`: Very creative, varied

## Benefits for Your Community

✅ **Reduced Toxicity:** People respond better to empathy than punishment  
✅ **Better Understanding:** Language barriers eliminated  
✅ **Positive Culture:** Sets a caring, supportive tone  
✅ **Unique Experience:** Stands out from other moderation bots  
✅ **Growth Focused:** Encourages improvement, not just compliance  

---

**Remember:** The goal isn't just to punish bad behavior, but to help everyone become better community members. That's what a good father figure does. 🧑👨‍👧‍👦
