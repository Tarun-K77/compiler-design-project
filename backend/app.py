from flask import Flask, request, jsonify
from flask_cors import CORS
from joblib import load
from scipy.sparse import hstack, csr_matrix
import tldextract, re, os, numpy as np

app = Flask(__name__)
CORS(app)

ROOT = os.path.join(os.path.dirname(__file__), "..")
MODEL_PATH = os.path.join(ROOT, "models", "model.joblib")
VECT_PATH = os.path.join(ROOT, "models", "tfidf_path.joblib")

model = load(MODEL_PATH)
vect = load(VECT_PATH)

WHITELIST = {
    "youtube.com", "www.youtube.com",
    "wikipedia.org", "www.wikipedia.org",
    "openai.com", "chat.openai.com", "www.openai.com",
    "github.com", "www.github.com",
    "google.com", "www.google.com",
    "facebook.com", "www.facebook.com",
    "twitter.com", "www.twitter.com"
}

def lexical_numeric(u):
    u = (u or "").strip()
    length = len(u)
    count_dots = u.count('.')
    count_slashes = u.count('/')
    count_hyphen = u.count('-')
    count_at = u.count('@')
    count_question = u.count('?')
    count_equal = u.count('=')
    digits = sum(c.isdigit() for c in u)
    letters = sum(c.isalpha() for c in u)
    digit_ratio = digits / length if length > 0 else 0
    ext = tldextract.extract(u)
    host = (ext.domain + (("." + ext.suffix) if ext.suffix else "")).lower()
    has_ip = 1 if re.search(r'(\d{1,3}\.){3}\d{1,3}', u) else 0
    is_whitelist = 1 if host in WHITELIST else 0
    return [length, count_dots, count_slashes, count_hyphen, count_at,
            count_question, count_equal, digits, letters, digit_ratio, has_ip, is_whitelist]

def predict_with_score(url):
    url = (url or "").strip()
    if url == "":
        return {"error": "No URL provided"}, 400

    try:
        text_feat = vect.transform([url])
    except Exception as e:
        return {"error": f"Vectorizer transform failed: {str(e)}"}, 500

    num_feat = np.array(lexical_numeric(url)).reshape(1, -1)
    num_sparse = csr_matrix(num_feat)
    X = hstack([text_feat, num_sparse])

    try:
        if hasattr(model, "predict_proba"):
            proba = model.predict_proba(X)
            phishing_prob = float(proba[0][1])
        else:
            score = model.decision_function(X)
            phishing_prob = 1 / (1 + np.exp(-float(score[0])))
    except Exception as e:
        return {"error": f"Model prediction failed: {str(e)}"}, 500

    prediction = bool(model.predict(X)[0])
    safety_score = round((1.0 - phishing_prob) * 100, 2)

    return {
        "url": url,
        "phishing": prediction,
        "phishing_probability": round(phishing_prob * 100, 2),
        "safety_score": safety_score
    }, 200

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json(force=True, silent=True)
    if not data:
        return jsonify({"error": "Invalid JSON"}), 400
    url = data.get("url", "")
    result, status = predict_with_score(url)
    return jsonify(result), status

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
