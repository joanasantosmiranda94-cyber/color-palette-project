from flask import Flask, render_template, request, jsonify
from PIL import Image
import numpy as np
from sklearn.cluster import KMeans
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "devsecret")

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/palette", methods=["POST"])
def palette():
    if "image" not in request.files:
        return jsonify({"error": "No image uploaded"}), 400

    image_file = request.files["image"]
    image = Image.open(image_file).convert("RGB")

    # Reduz a imagem para acelerar o KMeans
    image = image.resize((150, 150))
    pixels = np.array(image).reshape(-1, 3)

    # KMeans para 5 cores dominantes
    kmeans = KMeans(n_clusters=5, random_state=0)
    kmeans.fit(pixels)
    colors = kmeans.cluster_centers_.astype(int).tolist()

    return jsonify({"colors": colors})

@app.route("/send-message", methods=["POST"])
def send_message():
    name = request.form.get("name")
    email = request.form.get("email")
    message_body = request.form.get("message")

    sender_email = os.environ.get("EMAIL_USER")
    receiver_email = os.environ.get("EMAIL_USER")
    password = os.environ.get("EMAIL_PASS")

    # Cria o email
    msg = MIMEMultipart()
    msg["From"] = sender_email
    msg["To"] = receiver_email
    msg["Subject"] = f"New contact from {name} - Webiste Colour Palette"

    body = f"Name: {name}\nEmail: {email}\n\nMessage:\n{message_body}"
    msg.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(sender_email, password)
            server.send_message(msg)
        success = "Thank you! Your message has been sent."
    except Exception as e:
        print("Error sending email:", e)
        success = "Sorry, there was a problem sending your message."

    # Retorna à página com mensagem de sucesso/erro
    return render_template("index.html", success_message=success)

if __name__ == "__main__":
    app.run(debug=True)