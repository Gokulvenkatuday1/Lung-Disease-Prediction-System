from flask import Flask, render_template, request, redirect, session, url_for
from flask_mysqldb import MySQL
from werkzeug.security import generate_password_hash, check_password_hash
import tensorflow as tf
import cv2
import numpy as np
import os
import requests
from flask import jsonify


# ---------------- APP SETUP ----------------
app = Flask(__name__)
app.secret_key = "secret123"

# ---------------- MYSQL CONFIG ----------------
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'Teja'   # change if needed
app.config['MYSQL_DB'] = 'xray_app'

mysql = MySQL(app)

# ---------------- LOAD MODEL ----------------
print("Starting Flask file...")
model = tf.keras.models.load_model("cnn_lstm_xray_modeles.h5")
print("Model loaded successfully")

classes = ["Lung_Opacity", "Normal", "Viral Pneumonia"]

# ---------------- UPLOAD FOLDER ----------------
UPLOAD_FOLDER = "static/uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ---------------- DASHBOARD ----------------
@app.route("/")
def dashboard():
    return render_template("dashboard.html")

# ---------------- SIGNUP ----------------
@app.route("/signup", methods=["GET","POST"])
def signup():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])

        cur = mysql.connection.cursor()
        try:
            cur.execute(
                "INSERT INTO users(name,email,password) VALUES(%s,%s,%s)",
                (name, email, password)
            )
            mysql.connection.commit()
            return redirect("/login")
        except:
            return "Email already registered. Please login."

    return render_template("signup.html")

# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cur.fetchone()

        if user and check_password_hash(user[3], password):
            session["user"] = user[1]
            return redirect("/predict")

    return render_template("login.html")

# ---------------- PREDICTION ----------------
@app.route("/predict", methods=["GET","POST"])
def predict():
    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":
        file = request.files["image"]
        path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(path)

        # Correct pipeline (same as your working code)
        img = cv2.imread(path)              # <-- use path, not img_path
        img = cv2.resize(img, (224,224))
        img = img.astype("float32") / 255.0
        img = np.expand_dims(img, axis=0)

        pred = model.predict(img)
        class_id = int(np.argmax(pred))
        result = classes[class_id]
        conf = round(float(np.max(pred)) * 100, 2)

        print("RAW:", pred)   # debug

        return render_template("predict.html", result=result, conf=conf)

    return render_template("predict.html")


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")
import os
from flask import render_template

import os
from flask import render_template

import os
import os
from flask import render_template

@app.route("/visualization")
def visualization():
    import os

    DATASET_PATH = r"C:\Users\MUNDRIKA TEJASRI\Downloads\PROJECT(4-2)AD\Radiography_Dataset"

    classes = ["Normal", "Viral Pneumonia", "Lung_Opacity"]
    counts = []

    for cls in classes:
        folder = os.path.join(DATASET_PATH, cls)
        total = 0
        for root, dirs, files in os.walk(folder):
            for f in files:
                if f.lower().endswith((".png", ".jpg", ".jpeg")):
                    total += 1
        counts.append(total)

    print("REAL COUNTS:", counts)

    data = {
        "labels": classes,
        "values": counts
    }

    return render_template("visualization.html", data=data)

@app.route("/doctor-suggestions")
def doctor_suggestions():
    return render_template("doctor.html")


@app.route("/ai-search")
def ai_search():
    return render_template("ai_search.html")

OPENROUTER_API_KEY = "YOUR_API_KEY-v1-444f929232a9638fe1c3f73685d2912a982ea7635e5a65ee3cc84a18105c74fc"

@app.route("/chat", methods=["GET"])
def chat():
    message = request.args.get("message")

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "mistralai/mistral-7b-instruct",   # FREE MODEL
        "messages": [
            {"role": "system", "content": "You are a medical assistant for lung diseases."},
            {"role": "user", "content": message}
        ]
    }

    try:
        res = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=data,
            timeout=20
        )
        output = res.json()
        reply = output["choices"][0]["message"]["content"]
        return jsonify({"reply": reply})

    except Exception as e:
        print("CHAT ERROR:", e)
        return jsonify({"reply": "AI service is currently unavailable."})

# ---------------- RUN SERVER ----------------
if __name__ == "__main__":
    print("Starting Flask server...")
    app.run(host="127.0.0.1", port=5000, debug=True)
