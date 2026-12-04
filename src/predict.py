import joblib

# Load the trained model
model = joblib.load("models/svm_model.pkl")
tfidf = joblib.load("models/tfidf.pkl")

# Sample job description
text = ["We are offering a job opportunity. No registration fee required."]

# Convert text into numerical features
text_vector = tfidf.transform(text)

# Predict the result
prediction = model.predict(text_vector)

if prediction[0] == 1:
    print("Prediction: FRAUDULENT")
else:
    print("Prediction: GENUINE")
    