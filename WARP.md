# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

**Discord Guardian (父)** is a Discord moderation and encouragement bot that uses Google Gemini AI to analyze messages. It detects harmful content, rewards positive behavior with a "hearts" system, and manages user roles based on their hearts. Only flagged message content is stored in Firestore for privacy.

### Core Concepts

- **Hearts System**: Users start at 50❤️; lose 10❤️ for flagged messages, gain hearts for positive contributions
- **Auto-kick**: Users at 0❤️ are kicked from the server
- **Role Tiers**: Roles are auto-assigned based on heart count (configured in `roles.json`)
- **Special Users**: Exempt from penalties; configured in `specialuser.json`
- **Privacy-First**: Only flagged messages are stored; positive interactions never persist message content

## Development Commands

### Setup and Installation

```powershell
# Create and activate virtual environment
python -m venv .venv
. .venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Configure environment (copy .env.example to .env and fill in values)
cp .env.example .env
```

### Running the Bot

```powershell
# Activate virtual environment
. .venv\Scripts\Activate.ps1

# Run via run.py (recommended)
python run.py

# Or run as a module
$env:PYTHONPATH = "src"
python -m guardian.main
```

### Syntax Checking

```powershell
# Check syntax for all guardian modules
python -m py_compile src/guardian/config.py src/guardian/firestore_store.py src/guardian/gemini_client.py src/guardian/main.py src/guardian/roles.py

# Check a single file
python -m py_compile src/guardian/main.py
```

## Architecture

### Module Structure

The bot is organized as a Python package under `src/guardian/`:

- **`main.py`**: Discord client (`GuardianClient`), event handlers, slash commands
- **`config.py`**: Configuration loading from `.env` and `specialuser.json`
- **`gemini_client.py`**: Gemini API integration for message analysis
- **`firestore_store.py`**: Firestore database operations and user profile management
- **`roles.py`**: Role threshold logic loaded from `roles.json`

### Key Data Flow

1. **Message Reception** (`on_message`):
   - Ignore bots and DMs
   - Check guild restriction (`ALLOWED_GUILD_ID`)
   - Create or fetch user profile from Firestore (keyed as `guild_id:user_id`)
   - Apply daily bonus if due (once per day per user per guild)

2. **Gemini Analysis**:
   - Send message content to Gemini API with structured prompt
   - Receive JSON response with flags: `flagged`, `reasons`, `good_advice`, `problem_solved`, `praise`, `language`
   - Temperature=0, JSON MIME type enforced for consistent output
   - Automatic language detection for multilingual support

3. **Heart Adjustments**:
   - **Penalties**: Deduct hearts for flagged messages (special users exempt)
     - Generates personalized fatherly response using Gemini AI
     - Response is in the user's detected language
     - Warm, caring tone that encourages better behavior
   - **Rewards**: 
     - `good_advice` → reward message author
     - `problem_solved` or `praise` → reward the helper (replied-to user or first mention, never self)
   - All changes are transactional in Firestore

4. **Role Assignment** (`assign_role_for_hearts`):
   - Determine target role from heart count using `role_for_hearts()`
   - Remove old level roles, add new level role
   - Send DM to user on promotion/demotion

5. **Kick Logic** (`maybe_kick`):
   - Kick user when hearts ≤ 0 (special users exempt)
   - Delete user document and all `flags` subcollection documents from Firestore

### Firestore Schema

**Collection**: Configured via `FIRESTORE_COLLECTION` (default: `discord-guardian`)

**Document ID**: `guild_id:user_id` (composite key)

**Document Fields**:
- `user_id`: Discord user ID
- `guild_id`: Discord guild ID
- `username`: Discord username (string representation)
- `hearts`: Current heart count (int)
- `flagged_count`: Total number of flags (int)
- `last_daily_bonus`: ISO date string (YYYY-MM-DD) for daily bonus tracking
- `role`: Current level role name
- `created_at`, `updated_at`: ISO timestamps

**Subcollection**: `flags` (only for flagged messages)
- `guild_id`, `channel_id`, `message_id`, `author_id`: Discord IDs
- `content`: The flagged message text
- `reasons`: Array of strings (e.g., ["abuse", "profanity"])
- `ts`: ISO timestamp

### Special Users

Configured in `specialuser.json` (or path from `SPECIAL_USERS_FILE` env var):

```json
[
  { "id": "user_id_string", "hearts": 200, "roles": ["VIP", "Helper"] },
  { "roleId": "role_id_string", "hearts": 150 }
]
```

- `id`: Targets specific user ID
- `roleId`: Targets all members with a specific role
- `hearts`: Minimum hearts to ensure on startup (doesn't overwrite higher values)
- `roles`: Array of role names or IDs to assign on startup
- Special users are exempt from penalties and kicks but still receive positive heart changes

### Slash Commands

All commands sync per-guild on startup:

- `/hearts [member]` – Show hearts (defaults to self if no member specified)
- `/leaderboard` – Top 10 users in the current server by hearts
- `/award <member> <amount>` – Admin: add hearts to a member
- `/penalize <member> <amount>` – Admin: deduct hearts from a member (blocked for special users)

**Admin Check**: User has `Administrator` permission OR any role ID in `ADMIN_ROLE_IDS` env var

### Role Configuration

Roles are defined in `roles.json` at project root:

```json
{
  "roles": [
    { "name": "Budhdha",   "minHearts": 1500, "color": "#E5C233" },
    { "name": "Legends",   "minHearts": 500,  "color": "#E5C233" },
    { "name": "pro",       "minHearts": 250,  "color": "#1ABC9C" },
    { "name": "Guildster", "minHearts": 100,  "color": "#9B59B6" },
    { "name": "Noob",      "minHearts": 0,    "color": "#95A5A6" }
  ]
}
```

- Bot auto-creates missing roles on startup with specified colors
- Roles are sorted by `minHearts` descending; first match wins
- User is assigned to exactly one level role at a time
- Bot's role must be ABOVE these roles in the Discord role hierarchy for management

## Configuration

### Required Environment Variables

- `DISCORD_TOKEN`: Bot token from Discord Developer Portal
- `GEMINI_API_KEY`: Google Gemini API key
- `GOOGLE_APPLICATION_CREDENTIALS`: Absolute path to GCP service account JSON (for Firestore)

### Optional Environment Variables

- `FIRESTORE_COLLECTION`: Firestore collection name (default: `discord-guardian`)
- `ALLOWED_GUILD_ID`: Restrict bot to a single server ID
- `ADMIN_ROLE_IDS`: Comma/space-separated role IDs for admin commands
- `HEART_START`: Starting hearts for new users (default: 50)
- `HEART_PENALTY_FLAG`: Hearts deducted per flag (default: 10)
- `HEART_DAILY_BONUS`: Hearts added for daily first message (default: 5)
- `HEART_ADVICE`: Hearts for giving good advice (default: 5)
- `HEART_PROBLEM_SOLVED`: Hearts for solving problems (default: 10)
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR; default: INFO)
- `SPECIAL_USERS_FILE`: Path to special users JSON (default: `./specialuser.json`)

### Discord Developer Portal Setup

1. **Bot Configuration**:
   - Enable `MESSAGE CONTENT INTENT` (required)
   - Enable `SERVER MEMBERS INTENT` (required)
   - Bot permissions: Read Messages, Send Messages, Manage Roles, Kick Members, Read Message History

2. **OAuth2 Scopes**:
   - `bot`
   - `applications.commands` (for slash commands)

3. **Server Setup**:
   - Bot's role must be positioned ABOVE all level roles (Legends, Pro, Guildster, Noob)
   - Commands may take 1-5 minutes to propagate on first guild sync

### Firestore Setup

- Enable Firestore in Native mode in your GCP project
- Service account needs `Cloud Datastore User` role
- Download service account JSON key and set its path in `GOOGLE_APPLICATION_CREDENTIALS`

## Development Guidelines

### Modifying Gemini Prompts

There are two prompts in `gemini_client.py`:

**1. Analysis Prompt (`PROMPT_TEMPLATE`)**:
- Classifies message content and detects language
- Current fields: `flagged`, `reasons`, `good_advice`, `problem_solved`, `praise`, `language`
- Uses `responseMimeType: application/json` for structured output
- Temperature=0 for deterministic results

**2. Fatherly Response Prompt (`FATHERLY_RESPONSE_PROMPT`)**:
- Generates warm, caring responses to flagged messages
- Automatically responds in the user's detected language
- Temperature=0.8 for more creative, varied responses
- Returns a short (2-3 sentences) personalized message
- Adjust this prompt to change the tone or style of responses

### Fatherly Response System

The bot uses Gemini AI to generate personalized, caring responses when users violate rules:

- **Language Detection**: Automatically detects the user's language and responds in the same language
- **Context-Aware**: Tailors the response based on specific violation reasons (abuse, profanity, harassment)
- **Fallback**: If Gemini fails, uses a generic caring message in English
- **Function**: `generate_fatherly_response()` in `gemini_client.py`

To adjust the tone:
1. Edit `FATHERLY_RESPONSE_PROMPT` in `gemini_client.py`
2. Modify the instructions (currently: warm, brief, disappointed but hopeful)
3. Adjust `temperature` (0.8) for more/less creative variations

### Adding New Heart Triggers

1. Add new detection field to `PROMPT_TEMPLATE` in `gemini_client.py`
2. Parse the new field from `analyze_message()` return value in `main.py`
3. Add corresponding reward/penalty logic in `on_message()` handler
4. Consider adding a new environment variable for configurable heart amounts in `config.py`

### Changing Role Thresholds

Edit `roles.json` to add, remove, or adjust role tiers. Changes take effect on bot restart.

- Always provide a role with `minHearts: 0` as the default
- Roles are matched in descending order by `minHearts`
- The bot will auto-create missing roles with the specified `color` hex value

### Testing Changes

- Use `python -m py_compile <file>` to verify syntax
- Set `LOG_LEVEL=DEBUG` in `.env` to see detailed logs including Firestore transactions
- Test in a non-production Discord server with `ALLOWED_GUILD_ID` restriction
- Manually test slash commands after bot startup (wait up to 5 minutes for sync)

## Troubleshooting

- **"Missing Access" errors**: Bot role must be above level roles in the server role hierarchy
- **"Unknown Interaction" on slash commands**: Commands not synced yet; wait 1-5 minutes or re-invite bot
- **Gemini API failures**: Check `GEMINI_API_KEY` validity and rate limits
- **Firestore permission errors**: Verify `GOOGLE_APPLICATION_CREDENTIALS` path and service account role
- **DM failures**: Users with closed DMs will not receive reward/promotion notifications (logged at DEBUG level, not an error)
- **Special users not working**: Ensure user IDs in `specialuser.json` are strings and file path is correct in `SPECIAL_USERS_FILE`
