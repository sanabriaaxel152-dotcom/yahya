import os
import sqlite3
import requests
import time
from dotenv import load_dotenv

load_dotenv()

# --- CONFIGURATION ---
BOT_TOKEN = os.getenv('DISCORD_TOKEN')
API_ENDPOINT = 'https://discord.com/api/v10'

def join_users(guild_id):
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute("SELECT user_id, access_token, username FROM users")
    users = c.fetchall()
    conn.close()

    if not users:
        print("No users found in database. Run app.py and get some people to authorize first!")
        return

    print(f"Found {len(users)} users. Starting to join them to guild {guild_id}...")

    success = 0
    failed = 0

    for user_id, access_token, username in users:
        print(f"Attempting to add {username} ({user_id})...")
        
        url = f"{API_ENDPOINT}/guilds/{guild_id}/members/{user_id}"
        
        headers = {
            "Authorization": f"Bot {BOT_TOKEN}",
            "Content-Type": "application/json"
        }
        
        data = {
            "access_token": access_token
        }
        
        r = requests.put(url, headers=headers, json=data)
        
        if r.status_code == 201:
            print(f"✅ Successfully added {username}!")
            success += 1
        elif r.status_code == 204:
            print(f"ℹ️ {username} is already in the server.")
            success += 1
        else:
            print(f"❌ Failed to add {username}: {r.status_code} - {r.text}")
            failed += 1
        
        # Discord Rate Limiting: Don't go too fast!
        time.sleep(1)

    print("-" * 30)
    print(f"Finished! Success: {success} | Failed: {failed}")

if __name__ == '__main__':
    target_guild = input("Enter the Server ID (Guild ID) you want users to join: ")
    if target_guild:
        join_users(target_guild)
    else:
        print("No Server ID provided.")
