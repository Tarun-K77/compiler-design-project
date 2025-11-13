import pandas as pd
import random
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(DATA_DIR, exist_ok=True)
OUT_PATH = os.path.join(DATA_DIR, "legit_and_phish_sample.csv")

popular_domains = [
    "google.com","youtube.com","wikipedia.org","amazon.com","facebook.com","twitter.com",
    "instagram.com","linkedin.com","github.com","openai.com","stackoverflow.com","reddit.com",
    "microsoft.com","apple.com","netflix.com","nytimes.com","bbc.co.uk","cnn.com","quora.com",
    "pinterest.com","slideshare.net","medium.com","wordpress.com","tumblr.com","etsy.com",
    "paypal.com","dropbox.com","mozilla.org","bing.com","yahoo.com","spotify.com","imdb.com",
    "jira.com","gitlab.com","oracle.com","aws.amazon.com","cloudflare.com","adobe.com","salesforce.com",
    "zoom.us","slack.com","trello.com","notion.so","airbnb.com","uber.com","coursera.org","edx.org","khanacademy.org"
]

paths = [
    "/", "/home", "/search?q=test", "/watch?v=abc123", "/wiki/Main_Page", "/account",
    "/login", "/signin", "/user/profile", "/dashboard", "/settings", "/notifications",
    "/explore", "/courses/intro", "/checkout", "/cart", "/help", "/support", "/terms",
    "/privacy", "/updates", "/posts/1", "/article/2021/10/28", "/download", "/api/v1/status"
]

brands = ["google","youtube","openai","amazon","facebook","microsoft","apple","paypal","instagram","banksecure","netflix","spotify","github","linkedin"]

phish_tokens = [
    "secure","login","verify","account","update","confirm","webscr","signin","auth","validate",
    "billing","ebill","payment","security","reset","access","verification","support","helpdesk"
]

def make_legit_urls(n):
    urls = set()
    while len(urls) < n:
        d = random.choice(popular_domains)
        p = random.choice(paths)
        url = f"https://{d}{p}" if p != "/" else f"https://{d}"
        if random.random() < 0.15:
            url += ("&" if "?" in url else "?") + f"utm_source=example{random.randint(1,999)}"
        urls.add(url)
    return list(urls)

def make_phish_urls(n):
    urls = set()
    while len(urls) < n:
        brand = random.choice(brands)
        token = random.choice(phish_tokens)
        num = random.randint(1,9999)
        domain_choice = random.choice([
            f"{token}-{brand}-{num}.com",
            f"{brand}-{token}{num}.com",
            f"{brand}{num}-{token}.info",
            f"{token}.{brand}{num}.top",
            f"{brand}-{token}.secure-{num}.site"
        ])
        path = random.choice(["/login","/signin","/account","/verify","/reset","/update","/confirm","/auth"])
        query = "?sessionid="+str(random.randint(100000,999999)) if random.random()<0.4 else ""
        url = "http://" + domain_choice + path + query
        urls.add(url)
    return list(urls)

legit = make_legit_urls(500)
phish = make_phish_urls(500)
rows = [{"url": u, "label":0} for u in legit] + [{"url": u, "label":1} for u in phish]
df = pd.DataFrame(rows).sample(frac=1, random_state=42).reset_index(drop=True)
df.to_csv(OUT_PATH, index=False)
print("Saved synthetic dataset to", OUT_PATH)
