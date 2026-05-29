from flask import Flask, render_template, request
from groq import Groq
import csv
import os
from datetime import datetime

app = Flask(__name__)

client = Groq(api_key="YOUR_API_KEY_HERE")  

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/suggest", methods=["POST"])
def suggest():
    name      = request.form["name"]
    skills    = request.form["skills"]
    interests = request.form["interests"]

    prompt = f"""
    An intern named {name} has these skills: {skills}
    and these interests: {interests}.
    Suggest 3 career paths. For each path give:
    1. Job title
    2. Why it suits them
    3. A 3-step learning roadmap
    Format clearly with headings.
    """

    response = client.chat.completions.create(
       model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}]
    )
    result = response.choices[0].message.content

    save_progress(name, skills, interests, result)
    return render_template("results.html", name=name, result=result)

@app.route("/progress")
def progress():
    records = []
    if os.path.exists("data/progress.csv"):
        with open("data/progress.csv", "r") as f:
            reader = csv.DictReader(f)
            records = list(reader)
    return render_template("progress.html", records=records)

def save_progress(name, skills, interests, result):
    os.makedirs("data", exist_ok=True)
    file_exists = os.path.exists("data/progress.csv")
    with open("data/progress.csv", "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["date","name","skills","interests","suggestion"])
        if not file_exists:
            writer.writeheader()
        writer.writerow({
            "date":       datetime.now().strftime("%Y-%m-%d %H:%M"),
            "name":       name,
            "skills":     skills,
            "interests":  interests,
            "suggestion": result[:300]
        })

if __name__ == "__main__":
    app.run(debug=True)