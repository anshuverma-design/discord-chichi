import asyncio
import os
import sys
import logging
from datetime import datetime, timezone, timedelta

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
        
        # 1. Run standard startup logic (role sync, specials)
        try:
            await super().on_ready()
            print("Maintenance tasks (roles, specials) completed successfully.")
        except Exception as e:
            print(f"Error during maintenance tasks: {e}")
            # Non-fatal, try to process messages anyway
            
        # 2. Batch process missed messages
        if self.config.allowed_guild_id:
            await self.process_history(self.config.allowed_guild_id)
        else:
            print("No ALLOWED_GUILD_ID configured. Skipping batch processing.")

        # We are done
        print("Worker finished. Shutting down.")
        await self.close()

    async def process_history(self, guild_id: str):
        print(f"Starting batch history processing for guild {guild_id}...")
        try:
            guild = self.get_guild(int(guild_id))
            if not guild:
                print(f"Guild {guild_id} not found/available.")
                return

            # Get state
            state = self.store.get_worker_state(str(guild.id))
            last_run_iso = state.get("last_run_completed")
            
            # Check for forced lookback override
            lookback_hours = os.getenv("LOOKBACK_HOURS")
            
            now = datetime.now(timezone.utc)
            if lookback_hours:
                try:
                    hours = int(lookback_hours)
                    last_run = now - timedelta(hours=hours)
                    print(f"Force rescan enabled: LOOKBACK_HOURS={hours}. Scanning from {last_run}.")
                except ValueError:
                    print(f"Invalid LOOKBACK_HOURS: {lookback_hours}. Ignoring.")
                    last_run = now - timedelta(hours=1)
            elif last_run_iso:
                last_run = datetime.fromisoformat(last_run_iso)
                # Add a small safety overlap (1 min) to catch messages in the boundary
                last_run = last_run - timedelta(minutes=1)
            else:
                last_run = now - timedelta(hours=1)
                print(f"No previous run state found. Defaulting to {last_run}.")

            print(f"Fetching messages after {last_run}...")
            
            total_processed = 0
            
            # Iterate text channels
            import discord
            for channel in guild.text_channels:
                if not channel.permissions_for(guild.me).read_messages:
                    continue
                if not channel.permissions_for(guild.me).read_message_history:
                    continue
                
                try:
                    # Fetch history
                    print(f"Scanning channel: {channel.name} (ID: {channel.id})...")
                    count_channel = 0
                    async for message in channel.history(after=last_run, limit=50, oldest_first=True):
                        # Skip own messages
                        if message.author.id == self.user.id:
                            continue
                            
                        # Process using main bot logic
                        # We use 'await' so we process sequentially
                        try:
                            print(f"  -> Processing message from {message.author}: {message.content[:20]}...")
                            await self.on_message(message)
                            total_processed += 1
                            count_channel += 1
                        except Exception as e:
                            print(f"Error processing message {message.id}: {e}")
                            
                        # Small sleep to be nice to rate limits
                        await asyncio.sleep(0.1)
                    if count_channel > 0:
                        print(f"  -> Processed {count_channel} messages in {channel.name}.")
                        
                except Exception as e:
                    print(f"Failed to read history for channel {channel.name}: {e}")

            print(f"Batch processing complete. Processed {total_processed} messages.")
            
            # Update state with NOW (so next run picks up from here)
            self.store.update_worker_state(str(guild.id), {
                "last_run_completed": now.isoformat()
            })
            
        except Exception as e:
            print(f"Fatal error in process_history: {e}")

async def run_worker():
    cfg = get_config()
    
    # Check for credentials
    collection = os.getenv("FIRESTORE_COLLECTION", "discord-guardian")
    
    # Store relies on GOOGLE_APPLICATION_CREDENTIALS being set
    if not os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
        print("Error: GOOGLE_APPLICATION_CREDENTIALS not found.")
        sys.exit(1)
        
    store = Store(collection)
    
    # Intents
    import discord
    intents = discord.Intents.default()
    intents.message_content = True 
    intents.members = True 
    intents.guilds = True
    
    client = GuardianWorker(intents=intents, store=store, config=cfg)
    
    # Run with a timeout safety net
    try:
        # Give it a bit more time for processing history if needed
        await asyncio.wait_for(client.start(cfg.discord_token), timeout=300) 
    except asyncio.TimeoutError:
        print("Worker timed out!")
        sys.exit(1)
    except KeyboardInterrupt:
        print("Worker stopped by user.")
    except Exception as e:
        print(f"Worker failed: {e}")
        pass

if __name__ == "__main__":
    asyncio.run(run_worker())
