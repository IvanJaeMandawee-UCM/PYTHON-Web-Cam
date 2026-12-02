import sys, os
# always work from this file's folder, so it runs no matter where the terminal is
BASE_DIR: str = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE_DIR)                          # makes dbhelper's "db/school.db" resolve correctly
sys.path.insert(0, os.path.join(BASE_DIR, 'db'))
from flask import Flask, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename
from dbhelper import *

upload_folder: str = "static/img"
app: any = Flask(__name__)
app.config['UPLOAD_FOLDER'] = upload_folder


@app.route("/save", methods=['POST'])
def save() -> tuple:
    """Receives the snapped picture (field 'webcam') + student details from register.html."""
    file: any = request.files.get('webcam')
    idno: str = secure_filename(request.args.get('idno', '').strip())
    lastname: str = request.args.get('lastname', '').strip()
    firstname: str = request.args.get('firstname', '').strip()
    course: str = request.args.get('course', '').strip()
    level: str = request.args.get('level', '').strip()

    if file is None or idno == "" or lastname == "" or firstname == "":
        return "Missing picture or details", 400
    if getrecord('students', idno=idno):
        return "IDNO already exists", 409

    # the image goes in static/img and this same path is what is stored in school.db
    filename: str = upload_folder + "/" + idno + ".jpg"
    os.makedirs(os.path.join(app.root_path, upload_folder), exist_ok=True)
    file.save(os.path.join(app.root_path, filename))

    ok: bool = addrecord('students', idno=idno, lastname=lastname, firstname=firstname,
                         course=course, level=level, image=filename)
    if not ok:
        return "Could not save record", 500
    return "OK", 200


@app.route("/register")
def register() -> str:
    return render_template('register.html')


@app.route("/main")
def main() -> str:
    students: list = getall('students')
    return render_template('main.html', students=students)


@app.route("/student/<idno>")
def student(idno: str) -> str:
    """Page opened by the QR code: the student's ID (image + details)."""
    records: list = getrecord('students', idno=idno)
    if not records:
        return render_template('student.html', student=None), 404
    return render_template('student.html', student=records[0])


@app.route("/")
def index():
    return redirect(url_for('main'))


if __name__ == "__main__":
    app.run(debug=True)
