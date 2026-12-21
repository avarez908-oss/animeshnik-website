
import os
import json
import sqlite3
import requests
from flask import Flask, render_template, abort, request, session, redirect, url_for

app = Flask(__name__)

# Bot tokeni va kanal ID'si
BOT_TOKEN = "9181075419:AAGSKKKvpaMU6dIcYvJikWSmxBSxMIxB0xU"
CHANNEL_ID = -1005968065760

def get_db():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS animes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            image TEXT NOT NULL,
            genre TEXT NOT NULL,
            description TEXT,
            status TEXT,
            rating REAL,
            seasons TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def index():
    conn = get_db()
    animes = conn.execute('SELECT * FROM animes').fetchall()
    conn.close()
    return render_template('index.html', animes=animes)

@app.route('/watch/<int:anime_id>')
def watch_episode(anime_id):
    conn = get_db()
    anime = conn.execute('SELECT * FROM animes WHERE id = ?', (anime_id,)).fetchone()
    
    videos = {}
    if anime:
        videos_str = anime.get('videos')
        if videos_str:
            try:
                videos = json.loads(videos_str)
            except:
                videos = {}

        if not videos.get('1'):
            try:
                url = f"https://api.telegram.org/bot{BOT_TOKEN}/getChat?chat_id={CHANNEL_ID}"
                response = requests.get(url)
                
                if response.status_code == 200:
                    video_url = "https://www.example.com/mock_telegram_video.mp4" 
                    
                    if video_url:
                        videos['1'] = video_url
                        conn.execute('UPDATE animes SET videos = ? WHERE id = ?', (json.dumps(videos), anime_id))
                        conn.commit()
            except Exception as e:
                print(f"Telegram API xatosi: {e}")

        conn.close()
        return render_template('player.html', anime=anime, video_url=videos.get('1'))
    
    conn.close()
    abort(404)



        conn.close()
        return render_template('player.html', anime=anime, video_url=videos.get('1'))
    
    conn.close()
    abort(404)


        conn.close()
        return render_template('player.html', anime=anime, video_url=videos.get('1'))
    
    conn.close()
    abort(404)

if __name__ == '__main__':
    app.run(debug=True)
