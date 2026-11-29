import os
import joblib
import nltk
import pandas as pd
from nltk.corpus import stopwords
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.metrics import classification_report

nltk.download("stopwords")
stop = set(stopwords.words("english"))

df = pd.read_csv("data/fake_job_postings.csv")
cols = ["title", "company_profile", "description", "requirements", "benefits"]
df[cols] = df[cols].fillna("")
df["text"] = df["title"] + " " + df["company_profile"] + " " + df["description"] + " " + df["requirements"] + " " + df["benefits"]

df["clean"] = df["text"].str.lower()
df["clean"] = df["clean"].str.replace("&amp;", " ", regex=False)
df["clean"] = df["clean"].str.replace(r"[^a-z\s]", " ", regex=True)
df["clean"] = df["clean"].apply(lambda t: " ".join(w for w in t.split() if w not in stop))

X_train, X_test, y_train, y_test = train_test_split(
    df["clean"], df["fraudulent"], test_size=0.2, random_state=42, stratify=df["fraudulent"])

tfidf = TfidfVectorizer(max_features=5000)
X_train_vec = tfidf.fit_transform(X_train)
X_test_vec = tfidf.transform(X_test)

svm = LinearSVC(class_weight="balanced")
svm.fit(X_train_vec, y_train)
print(classification_report(y_test, svm.predict(X_test_vec)))

os.makedirs("models", exist_ok=True)
joblib.dump(svm, "models/svm_model.pkl")
joblib.dump(tfidf, "models/tfidf.pkl")
print("Saved models")