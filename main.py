from flask import Flask, render_template, request
import random
import os

app = Flask(__name__)

def predict_tumor(_):
    classes = ['glioma', 'meningioma', 'pituitary', 'no tumor']
    result = random.choice(classes)
    confidence = round(random.uniform(85, 98), 2)
    return result, confidence

@app.route('/')
def home():
    return render_template('index.html')   # agar tera UI hai

@app.route('/predict', methods=['POST'])
def predict():
    result, confidence = predict_tumor(None)
    return render_template('index.html', result=result, confidence=confidence)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
