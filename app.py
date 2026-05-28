from flask import Flask, jsonify
from flask_cors import CORS
# from textblob import TextBlob
from textblob import TextBlob #added
from dateutil import parser 
from datetime import datetime, timezone
import requests
import os
from dotenv import load_dotenv
load_dotenv()


app = Flask(__name__)
CORS(app, origins=[
    "http://localhost:3000",
    os.getenv("FRONTEND_URL")
])

NEWS_API_KEY = "2fbcfd18e35346c4bab971c32b1aaae5"

# Category mapping keywords
CATEGORY_KEYWORDS = {
    "World": ["world", "global", "international"],
    "Asia": ["asia", "china", "japan", "pakistan", "korea", "indonesia", "bangladesh"],
    "UK": ["uk", "britain", "england", "scotland", "wales", "london"],
    "Business": ["market", "stock", "business", "economy", "trade"],
    "Health": ["health", "covid", "virus", "medical", "doctor"],
    "Science": ["science", "nasa", "space", "research", "technology"],
    "Climate": ["climate", "weather", "global warming", "environment", "carbon"],
    "India": ["india", "delhi", "mumbai", "modi", "indian"]
}

def human_time(published_at):
    try:
        dt = parser.parse(published_at)
        now = datetime.now(timezone.utc) #added
        diff = now - dt
        if diff.total_seconds() < 60:
            return "just now"
        elif diff.total_seconds() < 3600:
            return f"{int(diff.total_seconds() // 60)} minutes ago"
        elif diff.total_seconds() < 86400:
            return f"{int(diff.total_seconds() // 3600)} hours ago"
        else:
            return dt.strftime("%d %b %Y")
    except:
        return published_at

def classify_category(text):
    text = text.lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(kw in text for kw in keywords):
            return category
    return "General"

@app.route("/api/news")
def get_news():
    url = f"https://newsapi.org/v2/top-headlines?language=en&pageSize=20&apiKey={NEWS_API_KEY}"
    r = requests.get(url)

    data = r.json()

    articles = []
    for item in data.get("articles", []):
        title = item.get("title", "")
        desc = item.get("description") or item.get("content") or ""
        combined = f"{title} {desc}"

        sentiment = TextBlob(desc).sentiment.polarity
        sentiment_label = "Positive" if sentiment > 0.1 else "Negative" if sentiment < -0.1 else "Neutral"

        category = classify_category(combined)

        articles.append({
            "title": title,
            "summary": desc[:300],
            "sentiment": sentiment_label,
            "category": category,
            "published": human_time(item.get("publishedAt")),
            "image_url": item.get("urlToImage")
        })

        
    print("Fetched", len(articles), "articles")
    print("Raw response:", data)


    return jsonify(articles)

if __name__ == "__main__":
    app.run(debug=True)
