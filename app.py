import os
import sqlite3
import requests
from flask import Flask, request, redirect, url_for, render_template_string
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# --- CONFIGURATION ---
CLIENT_ID = os.getenv('CLIENT_ID')
CLIENT_SECRET = os.getenv('CLIENT_SECRET')
REDIRECT_URI = os.getenv('REDIRECT_URI')
API_ENDPOINT = 'https://discord.com/api/v10'

# --- DATABASE SETUP ---
def init_db():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users 
                 (user_id TEXT PRIMARY KEY, access_token TEXT, refresh_token TEXT, username TEXT)''')
    conn.commit()
    conn.close()

# --- ROUTES ---

@app.route('/')
def index():
    # The URL users click to authorize the bot
    # Scopes: identify (to get their ID) and guilds.join (to add them to servers)
    oauth_url = f"https://discord.com/api/oauth2/authorize?client_id={CLIENT_ID}&redirect_uri={REDIRECT_URI}&response_type=code&scope=identify%20guilds.join"
    
    return render_template_string('''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Member Joiner - Authorize</title>
            <style>
                body { font-family: 'Segoe UI', sans-serif; background: #2c2f33; color: white; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
                .container { background: #23272a; padding: 40px; border-radius: 15px; box-shadow: 0 10px 30px rgba(0,0,0,0.5); text-align: center; }
                h1 { color: #7289da; }
                a { display: inline-block; background: #7289da; color: white; padding: 15px 30px; text-decoration: none; border-radius: 5px; font-weight: bold; transition: background 0.3s; }
                a:hover { background: #5b70be; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Member Boost System</h1>
                <p>Click below to authorize the bot to join your server.</p>
                <a href="{{ url }}">AUTHORIZE BOT</a>
            </div>
        </body>
        </html>
    ''', url=oauth_url)

@app.route('/callback')
def callback():
    code = request.args.get('code')
    if not code:
        return "Error: No code provided", 400

    # 1. Exchange code for access token
    data = {
        'client_id': CLIENT_ID,
        'client_secret': CLIENT_SECRET,
        'grant_type': 'authorization_code',
        'code': code,
        'redirect_uri': REDIRECT_URI
    }
    headers = {'Content-Type': 'application/x-www-form-urlencoded'}
    
    r = requests.post(f"{API_ENDPOINT}/oauth2/token", data=data, headers=headers)
    token_data = r.json()
    
    if 'access_token' not in token_data:
        return f"Error exchanging code: {token_data}", 400

    access_token = token_data['access_token']
    refresh_token = token_data['refresh_token']

    # 2. Get user info (to get their user_id)
    headers = {'Authorization': f"Bearer {access_token}"}
    u_r = requests.get(f"{API_ENDPOINT}/users/@me", headers=headers)
    user_info = u_r.json()
    
    user_id = user_info['id']
    username = f"{user_info['username']}#{user_info.get('discriminator', '0')}"

    # 3. Save to database
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO users (user_id, access_token, refresh_token, username) VALUES (?, ?, ?, ?)",
              (user_id, access_token, refresh_token, username))
    conn.commit()
    conn.close()

    return f"<h1>Success!</h1><p>Thank you {username}, you have authorized the bot successfully. You can close this tab now.</p>"

if __name__ == '__main__':
    init_db()
    port = int(os.environ.get('PORT', 5000))
    print(f"Web server running at http://localhost:{port}")
    app.run(host='0.0.0.0', port=port)

