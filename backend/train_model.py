import os,re,pandas as pd,numpy as np
from joblib import dump
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score,classification_report
from sklearn.feature_extraction.text import TfidfVectorizer
from scipy.sparse import hstack
import tldextract

ROOT=os.path.join(os.path.dirname(__file__),"..")
DATA=os.path.join(ROOT,"data","master_balanced.csv")
MODEL_PATH=os.path.join(ROOT,"models","model.joblib")
VECT_PATH=os.path.join(ROOT,"models","tfidf_path.joblib")

WHITELIST={"youtube.com","www.youtube.com","wikipedia.org","www.wikipedia.org","openai.com","chat.openai.com","www.openai.com","github.com","www.github.com","google.com","www.google.com","facebook.com","www.facebook.com","twitter.com","www.twitter.com"}

def lexical_numeric(u):
    u=u.strip()
    length=len(u)
    count_dots=u.count('.')
    count_slashes=u.count('/')
    count_hyphen=u.count('-')
    count_at=u.count('@')
    count_question=u.count('?')
    count_equal=u.count('=')
    digits=sum(c.isdigit() for c in u)
    letters=sum(c.isalpha() for c in u)
    digit_ratio=digits/length if length>0 else 0
    ext=tldextract.extract(u)
    has_ip=1 if re.search(r'(\d{1,3}\.){3}\d{1,3}',u) else 0
    is_whitelist=1 if ext.domain+"."+ext.suffix in WHITELIST else 0
    return [length,count_dots,count_slashes,count_hyphen,count_at,count_question,count_equal,digits,letters,digit_ratio,has_ip,is_whitelist]

df=pd.read_csv(DATA)
X_num=df['url'].apply(lexical_numeric).tolist()
y=df['label'].values
vect=TfidfVectorizer(analyzer='char',ngram_range=(3,5))
X_text=vect.fit_transform(df['url'])
X=hstack([X_text,X_num])
dump(vect,VECT_PATH)
X_train,X_test,y_train,y_test=train_test_split(X,y,test_size=0.2,random_state=42)
model=RandomForestClassifier(n_estimators=200,random_state=42)
model.fit(X_train,y_train)
y_pred=model.predict(X_test)
print("Accuracy:",accuracy_score(y_test,y_pred))
print(classification_report(y_test,y_pred))
dump(model,MODEL_PATH)
