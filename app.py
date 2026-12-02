
from flask import Flask, render_template, abort, request, session, redirect, url_for
import os
import sqlite3
import json
from werkzeug.utils import secure_filename
app = Flask(__name__)
def get_db():
    conn = sqlite3.connect("animeshnik.db")
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS animes (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            image TEXT NOT NULL,
            genre TEXT,
            description TEXT,
            status TEXT,
            rating REAL,
            seasons TEXT
        )
    """)

    conn.commit()
    conn.close()


init_db()

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "animeshnik-development-key"
)

animes = [
    {
        "id": 1,
        "title": "Fairy Tail",
        "image": "anime-1.jpg",
        "genre": "Fantastika, Sarguzasht",
                "description": "Sehrgarlar gildiyasi va ularning ajoyib sarguzashtlari.",
        "status": "Completed",
                "rating": 9.5,
        "seasons": [
            {
                "season": 1,
                "episodes": 48,
                "videos": {
                    1: "",
                    2: "",
                    3: ""
                }
            }
        ]
    },
    {
        "id": 2,
        "title": "Qora Klever",
        "image": "anime-2.jpg",
        "genre": "Fantastika, Jangari",
                "description": "Sehrsiz tug‘ilgan Astaning sehrgarlar qiroli bo‘lish orzusi.",
        "status": "Ongoing",
        "rating": 9.2
    },
    {
        "id": 3,
        "title": "Mukammallik sinfi",
        "image": "anime-3.jpg",
        "genre": "Psixologiya, Drama",
                "description": "Nufuzli maktabdagi murakkab raqobat va strategiyalar.",
        "status": "Completed",
        "rating": 9.0
    },
    {
        "id": 4,
        "title": "Besh kelin",
        "image": "anime-4.jpg",
        "genre": "Romantika, Komediya",
                "description": "Besh opa-singil va ularga dars beruvchi o‘quvchi haqida hikoya.",
        "status": "Completed",
        "rating": 8.7
    },
    {
        "id": 5,
        "title": "Soyadagi hukmdor",
        "image": "anime-5.jpg",
        "genre": "Fantastika, Jangari",
                "description": "Soyada yashirinib, dunyo ortidagi kuchlarni boshqarishni orzu qilgan Cid Kagenou hikoyasi.",
        "status": "Completed",
        "rating": 9.4
    },
    {
        "id": 6,
        "title": "Qotil Akame",
        "image": "anime-6.jpg",
        "genre": "Jangari, Fantastika",
                "description": "Imperiyadagi adolatsizlikka qarshi kurashuvchi Night Raid jamoasi.",
        "status": "Completed",
        "rating": 8.8
    }
]

genres = [
    "Fantastika",
    "Jangari",
    "Sarguzasht",
    "Psixologiya",
    "Drama",
    "Romantika",
    "Komediya"
]
def load_animes():
    conn = get_db()

    rows = conn.execute(
        "SELECT * FROM animes ORDER BY id"
    ).fetchall()

    if not rows:
        for anime in animes:
            conn.execute("""
                INSERT INTO animes
                (id, title, image, genre, description, status, rating, seasons)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                anime["id"],
                anime["title"],
                anime["image"],
                anime["genre"],
                anime["description"],
                anime["status"],
                anime["rating"],
                json.dumps(anime.get("seasons", {}))
            ))

        conn.commit()

        rows = conn.execute(
            "SELECT * FROM animes ORDER BY id"
        ).fetchall()

    result = []

    for row in rows:
        anime = dict(row)
        anime["seasons"] = json.loads(anime["seasons"] or "[]")
        result.append(anime)

    conn.close()
    return result


animes = load_animes()
@app.route("/")
def home():
    return render_template("index.html", animes=animes)
@app.route("/anime")
def anime():
    query = request.args.get("q", "").strip()
    selected_genre = request.args.get("genre", "").strip()

    filtered_animes = []

    for item in animes:
        title_match = query.casefold() in item["title"].casefold()
        genre_match = query.casefold() in item["genre"].casefold()

        anime_genres = [
            g.strip().casefold()
            for g in item["genre"].split(",")
        ]

        selected_genre_match = (
            not selected_genre
            or selected_genre.casefold() in anime_genres
        )

        if (not query or title_match or genre_match) and selected_genre_match:
            filtered_animes.append(item)

    return render_template(
        "anime.html",
        animes=filtered_animes,
        query=query,
        genres=genres,
        selected_genre=selected_genre
    )

@app.route("/top-anime")
def top_anime():
    top_animes = sorted(
        animes,
        key=lambda item: item["rating"],
        reverse=True
    )

    return render_template(
        "anime.html",
        animes=top_animes,
        query="",
        genres=genres,
        selected_genre=""
    )

  

@app.route("/ongoing")
def ongoing():
    ongoing_animes = [
        item for item in animes
        if item["status"] == "Ongoing"
    ]

    return render_template(
        "anime.html",
        animes=ongoing_animes,
        query="",
        genres=genres,
        selected_genre=""
    )
    
@app.route("/anime/<int:anime_id>")
def anime_detail(anime_id):
    selected_anime = next(
        (item for item in animes if item["id"] == anime_id),
        None
    )

    if selected_anime is None:
        abort(404)

    return render_template(
        "anime_detail.html",
        anime=selected_anime
    )
@app.route("/anime/<int:anime_id>/season/<int:season_number>/episode/<int:episode_number>")
def watch_episode(anime_id, season_number, episode_number):
    selected_anime = next(
        (item for item in animes if item["id"] == anime_id),
        None
    )

    if selected_anime is None:
        abort(404)

    selected_season = next(
        (
            season for season in selected_anime.get("seasons", [])
            if season["season"] == season_number
        ),
        None
    )

    if selected_season is None:
        abort(404)

    if episode_number < 1 or episode_number > selected_season["episodes"]:
        abort(404)

    video_url = selected_season.get("videos", {}).get(episode_number, "")

    return render_template(
        "watch.html",
        anime=selected_anime,
        season=season_number,
        episode=episode_number,
        video_url=video_url
    )
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        password = request.form.get("password", "")
        admin_password = os.environ.get("ADMIN_PASSWORD")

        print("ADMIN_PASSWORD mavjud:", bool(admin_password))
        print("Kiritilgan parol uzunligi:", len(password))
        print("Render paroli uzunligi:", len(admin_password or ""))

        if admin_password and password == admin_password:
            session["admin"] = True
            return redirect(url_for("admin_panel"))

        return render_template(
            "admin_login.html",
            error="Parol noto‘g‘ri!"
        )

    return render_template("admin_login.html")


@app.route("/admin")
def admin_panel():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    return render_template("admin.html", animes=animes)


@app.route("/admin/add-anime",
methods=["GET", "POST"])

def add_anime():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    if request.method == "POST":
        image_file = request.files.get("image")

        if not image_file or not image_file.filename:
            return "Anime rasmini tanlang!", 400

        filename = secure_filename(image_file.filename)

        if not filename.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            return "Faqat JPG, PNG yoki WEBP rasm yuklang!", 400

        image_path = os.path.join(
            app.root_path, "static", "images", filename
        )
        image_file.save(image_path)

        episode_count = int(request.form.get("episodes", 12))

        new_anime = {
            "id": max((anime["id"] for anime in animes), default=0) + 1,
            "title": request.form.get("title", "").strip(),
            "image": filename,
            "genre": request.form.get("genre", "").strip(),
            "description": request.form.get("description", "").strip(),
            "status": request.form.get("status", "Ongoing"),
            "rating": float(request.form.get("rating", 8.0)),
            "seasons": [
                {
                    "season": 1,
                    "episodes": episode_count,
                    "videos": {}
                }
            ]
        }

        if not all([
            new_anime["title"],
            new_anime["image"],
            new_anime["genre"],
            new_anime["description"]
        ]):
            return "Barcha maydonlarni to‘ldiring!", 400

        conn = get_db()

        conn.execute("""
            INSERT INTO animes
            (id, title, image, genre, description, status, rating, seasons)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            new_anime["id"],
            new_anime["title"],
            new_anime["image"],
            new_anime["genre"],
            new_anime["description"],
            new_anime["status"],
            new_anime["rating"],
            json.dumps(new_anime["seasons"])
        ))

        conn.commit()
        conn.close()

        animes[:] = load_animes()

        return redirect(url_for("admin_panel"))

    return render_template("add_anime.html")
    
@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    return redirect(url_for("admin_login"))
@app.route("/sitemap.xml")
def sitemap():
    base_url = "https://animeshnik-website-1.onrender.com"

    urls = [
        f"{base_url}/",
        f"{base_url}/top-anime"
    ]

    for anime in animes:
        urls.append(f"{base_url}/anime/{anime['id']}")

    xml = '<?xml version="1.0" encoding="UTF-8"?>'
    xml += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'

    for url in urls:
        xml += f"<url><loc>{url}</loc></url>"

    xml += "</urlset>"

    return xml, 200, {
        "Content-Type": "application/xml; charset=utf-8"
    }
if __name__ == "__main__":
    app.run(debug=True)
    
