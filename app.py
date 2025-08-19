from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import os

app = Flask(__name__)
CORS(app)  # Allow frontend requests

# Config
app.config["SQLALCHEMY_DATABASE_URI"] = 'mysql+pymysql://root:qwer@localhost/moviedb'
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = "uploads"

db = SQLAlchemy(app)

# Model
class Image(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100))
    filename = db.Column(db.String(100))

# Create tables
with app.app_context():
    db.create_all()
    if not os.path.exists(app.config["UPLOAD_FOLDER"]):
        os.makedirs(app.config["UPLOAD_FOLDER"])

# Routes
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload_image():
    file = request.files['image']
    title = request.form.get('title')
    filename = file.filename
    file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
    img = Image(title=title, filename=filename)
    db.session.add(img)
    db.session.commit()
    return jsonify({"message": "Image uploaded!"})

@app.route("/images", methods=["GET"])
def get_images():
    images = Image.query.all()
    return jsonify([{"id": img.id, "title": img.title, "filename": img.filename} for img in images])

@app.route("/uploads/<filename>")
def serve_image(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

if __name__ == "__main__":
    app.run(debug=True)
