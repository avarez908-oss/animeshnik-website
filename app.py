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
            seasons TEXT,
            videos TEXT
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

@app.route('/webhook', methods=['POST'])
def webhook():
    data = request.get_json()
    if data and 'channel_post' in data:
        post = data['channel_post']
        caption = post.get('caption', '')
        
        # Anime nomini olish (izohning birinchi qatori)
        title = caption.split('\n')[0] if caption else "Noma'lum"
        
        conn = get_db()
        anime = conn.execute('SELECT * FROM animes WHERE title = ?', (title,)).fetchone()
        
        # Rasmni olish (agar bo'lsa)
        poster_url = ''
        if 'photo' in post and post['photo']:
            # Eng katta o'lchamdagi rasmni tanlash
            file_id = post['photo'][-1]['file_id']
            # Rasmni yuklab olish yoki manzilini saqlash mantig'i
            poster_url = f"https://api.telegram.org/bot{BOT_TOKEN}/getFile?file_id={file_id}"

        # Videoni olish (agar bo'lsa)
        if 'video' in post:
            video_id = post['video']['file_id']
            video_url = f"https://api.telegram.org/bot{BOT_TOKEN}/getFile?file_id={video_id}"
            
            if anime:
                videos = json.loads(anime['videos']) if anime['videos'] else {}
                part_key = str(len(videos) + 1)
                videos[part_key] = video_url
                
                # Agar yangi rasm bo'lsa, uni ham yangilash
                if poster_url:
                    conn.execute('UPDATE animes SET videos = ?, image = ? WHERE id = ?', 
                                 (json.dumps(videos), poster_url, anime['id']))
                else:
                    conn.execute('UPDATE animes SET videos = ? WHERE id = ?', 
                                 (json.dumps(videos), anime['id']))
            else:
                videos = {'1': video_url}
                # Rasm bilan yangi anime qo'shish
                conn.execute('INSERT INTO animes (title, image, genre, videos) VALUES (?, ?, ?, ?)',
                             (title, poster_url, 'Action', json.dumps(videos)))
            
            conn.commit()
            
        elif poster_url and not anime:
            # Agar faqat rasm kelsa va anime bazada bo'lmasa, uni yaratib qo'yish
            conn.execute('INSERT INTO animes (title, image, genre, videos) VALUES (?, ?, ?, ?)',
                         (title, poster_url, 'Action', json.dumps({})))
            conn.commit()
            
        conn.close()
            
    return 'OK', 200

if __name__ == '__main__':
    app.run(debug=True)
