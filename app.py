import face_recognition
import os
from werkzeug.utils import secure_filename
from flask import Flask, render_template, request
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///lifelink.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Database Model
class Citizen(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fullname = db.Column(db.String(100))
    age = db.Column(db.Integer)
    gender = db.Column(db.String(20))
    blood_group = db.Column(db.String(10))
    allergies = db.Column(db.String(200))
    diseases = db.Column(db.String(200))
    emergency_contact = db.Column(db.String(20))
    face_image = db.Column(db.String(200))

# Home Page
@app.route("/")
def home():
    return render_template("index.html")

# Registration Page
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        fullname = request.form['fullname']
        age = request.form['age']
        gender = request.form['gender']
        blood_group = request.form['blood_group']
        allergies = request.form['allergies']
        diseases = request.form['diseases']
        emergency_contact = request.form['emergency_contact']

        file = request.files['face_image']
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        new_citizen = Citizen(
            fullname=fullname,
            age=age,
            gender=gender,
            blood_group=blood_group,
            allergies=allergies,
            diseases=diseases,
            emergency_contact=emergency_contact,
            face_image=filename
        )

        db.session.add(new_citizen)
        db.session.commit()

        return render_template("success.html")

    return render_template("register.html")

@app.route("/citizens")
def citizens():

    all_citizens = Citizen.query.all()

    return render_template(
        "citizens.html",
        citizens=all_citizens
    )

@app.route("/emergency", methods=["GET", "POST"])
def emergency():

    citizen = None

    if request.method == "POST":

        search_name = request.form['search']

        citizen = Citizen.query.filter_by(
            fullname=search_name
        ).first()

    return render_template(
        "emergency.html",
        citizen=citizen
    )

@app.route("/face-search", methods=["GET", "POST"])
def face_search():

    matched_citizen = None

    if request.method == "POST":

        uploaded_file = request.files['search_image']

        search_path = os.path.join(
            app.config['UPLOAD_FOLDER'],
            uploaded_file.filename
        )

        uploaded_file.save(search_path)

        unknown_image = face_recognition.load_image_file(
            search_path
        )

        unknown_encodings = face_recognition.face_encodings(
            unknown_image
        )

        if unknown_encodings:

            unknown_encoding = unknown_encodings[0]

            citizens = Citizen.query.all()

            for citizen in citizens:

                citizen_image_path = os.path.join(
                    app.config['UPLOAD_FOLDER'],
                    citizen.face_image
                )

                known_image = face_recognition.load_image_file(
                    citizen_image_path
                )

                known_encodings = face_recognition.face_encodings(
                    known_image
                )

                if known_encodings:

                    known_encoding = known_encodings[0]

                    results = face_recognition.compare_faces(
                        [known_encoding],
                        unknown_encoding
                    )

                    if results[0]:

                        matched_citizen = citizen
                        break

    return render_template(
        "face_search.html",
        citizen=matched_citizen
    )

# Create Database
with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)