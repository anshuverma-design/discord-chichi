import asyncio
import os
import sys
import logging

# Ensure src is in path
BASE_DIR = os.path.dirname(__file__)
SRC = os.path.join(BASE_DIR, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from guardian.config import get_config
from guardian.main import GuardianClient
from guardian.firestore_store import Store

# Setup basic logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

class GuardianWorker(GuardianClient):
    async def on_ready(self):
        print(f"Worker logged in as {self.user}")
        
        # Run standard startup logic (role sync, specials)
        try:
            await super().on_ready()
            print("Maintenance tasks (roles, specials) completed successfully.")
        except Exception as e:
            print(f"Error during maintenance tasks: {e}")
            sys.exit(1)
        
        # We are done
        print("Worker finished. Shutting down.")
        await self.close()

async def run_worker():
    cfg = get_config()
    
    # Check for credentials
    collection = os.getenv("FIRESTORE_COLLECTION", "discord-guardian")
    
    # Store relies on GOOGLE_APPLICATION_CREDENTIALS being set
    if not os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
        print("Error: GOOGLE_APPLICATION_CREDENTIALS not found.")
        # In GitHub Actions, we might handle this differently (creating file from secret)
        # But here we assume the environment is prepped
        sys.exit(1)
        
    store = Store(collection)
    
    # Minimal intents
    import discord
    intents = discord.Intents.default()
    intents.message_content = True # Needed if we were reading messages, but harmless here
    intents.members = True # Needed for role checks
    intents.guilds = True
    
    client = GuardianWorker(intents=intents, store=store, config=cfg)
    
    # Run with a timeout safety net
    try:
        await asyncio.wait_for(client.start(cfg.discord_token), timeout=300) # 5 minutes max
    except asyncio.TimeoutError:
        print("Worker timed out!")
        sys.exit(1)
    except KeyboardInterrupt:
        print("Worker stopped by user.")
    except Exception as e:
        print(f"Worker failed: {e}")
        # If client.close() was called, it might raise exceptions or just return
        pass

if __name__ == "__main__":
    asyncio.run(run_worker())
