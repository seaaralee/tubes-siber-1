from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
import sqlite3
# [MODIFIED BY MEUTYA]
from functools import wraps
# [MODIFIED BY MUTIA/ARA]
from flask_wtf.csrf import CSRFProtect


app = Flask(__name__)
# [MODIFIED BY MEUTYA]
# app.secret_key = "supersecret123" -> tidak digunakan lagi karena menggunakan CSRF
# [MODIFIED BY MUTIA/ARA]   
app.config['SECRET_KEY'] = 'supersecret123'
csrf = CSRFProtect()
csrf.init_app(app)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///students.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# ============================
#   DATABASE MODELS
# ============================

# [MODIFIED BY MEUTYA]
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    grade = db.Column(db.String(10), nullable=False)

    def __repr__(self):
        return f'<Student {self.name}>'

# ============================
#   LOGIN REQUIRED DECORATOR
# ============================

# [MODIFIED BY MEUTYA]
def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if 'logged_in' not in session:
            return redirect('/login')
        return f(*args, **kwargs)
    return wrapper

# ============================
#   AUTH ROUTES
# ============================

# [MODIFIED BY MEUTYA]
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get("username")
        password = request.form.get("password")

        # Simpan user ke database (tanpa hashing untuk tugas)
        new_user = User(username=username, password=password)
        db.session.add(new_user)
        db.session.commit()

        return redirect('/login')

    return render_template('register.html')

# [MODIFIED BY MEUTYA]
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':

        username = request.form.get("username")
        password = request.form.get("password")

        # Cek user
        user = User.query.filter_by(username=username, password=password).first()

        if user:
            session['logged_in'] = True
            session['user_id'] = user.id
            return redirect('/')
        else:
            return render_template('login.html', error="Username atau password salah")

    return render_template('login.html')

# [MODIFIED BY MEUTYA]
@app.route('/logout')
@login_required
def logout():
    session.clear()
    return redirect('/login')


# ============================
#   CRUD ROUTES
# ============================

@app.route('/')
# [MODIFIED BY MEUTYA]
@login_required
def index():

    students = db.session.execute(text('SELECT * FROM student')).fetchall()
    return render_template('index.html', students=students)


@app.route('/add', methods=['POST'])
# [MODIFIED BY MEUTYA]
@login_required
def add_student():

    name = request.form['name']
    age = request.form['age']
    grade = request.form['grade']

    connection = sqlite3.connect('instance/students.db')
    cursor = connection.cursor()

    # [MODIFIED BY HANAH] [MODIFIED BY FATIK]
    query = "INSERT INTO student (name, age, grade) VALUES (?, ?, ?)"
    cursor.execute(query, (name, int(age), grade))
    connection.commit()
    connection.close()

    return redirect(url_for('index'))


# [MODIFIED BY MUTIA/ARA]
@app.route('/delete/<int:id>', methods=['POST'])
# [MODIFIED BY MEUTYA]
@login_required
def delete_student(id):

    # [MODIFIED BY FATIK]
    db.session.execute(
        text("DELETE FROM student WHERE id = :id"),
        {"id": int(id)}
    )
    db.session.commit()

    return redirect(url_for('index'))


@app.route('/edit/<int:id>', methods=['GET', 'POST'])
# [MODIFIED BY MEUTYA]
@login_required
def edit_student(id):

    if request.method == 'POST':
        name = request.form['name']
        age = request.form['age']
        grade = request.form['grade']

        # [MODIFIED BY FATIK]
        db.session.execute(text("UPDATE student SET name = :name, age = :age, grade = :grade WHERE id = :id"), {"name": name, "age": int(age), "grade": grade, "id": int(id)}) 
        db.session.commit()

        return redirect(url_for('index'))
    else:
        # [MODIFIED BY FATIK]
        student = db.session.execute(text("SELECT * FROM student WHERE id = :id"), {"id": int(id)}).fetchone()

        return render_template('edit.html', student=student)


# ============================
#   MAIN PROGRAM
# ============================

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=5000, debug=True)
