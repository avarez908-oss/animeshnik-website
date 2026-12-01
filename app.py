
from flask import Flask, render_template

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/anime")
def anime():
    return "ANIMESHNIK — Anime katalogi"

if __name__ == "__main__":
    app.run(debug=True)
  
