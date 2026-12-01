
from flask import Flask, render_template, abort, request

app = Flask(__name__)

animes = [
    {
        "id": 1,
        "title": "Fairy Tail",
        "image": "anime-1.jpg",
        "genre": "Fantastika, Sarguzasht",
        "description": "Sehrgarlar gildiyasi va ularning ajoyib sarguzashtlari."
    },
    {
        "id": 2,
        "title": "Anime 2",
        "image": "anime-2.jpg",
        "genre": "Sarguzasht",
        "description": "Yangi va qiziqarli anime hikoyasi."
    },
    {
        "id": 3,
        "title": "Anime 3",
        "image": "anime-3.jpg",
        "genre": "Fantastika",
        "description": "Sirli olamdagi unutilmas sarguzashtlar."
    }
]

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/anime")
def anime():
    query = request.args.get("q", "").strip()

    filtered_animes = [
        item for item in animes
        if query.casefold() in item["title"].casefold()
        or query.casefold() in item["genre"].casefold()
    ]

    return render_template(
        "anime.html",
        animes=filtered_animes,
        query=query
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

if __name__ == "__main__":
    app.run(debug=True)
    
