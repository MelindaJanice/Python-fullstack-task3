from flask import Flask, render_template, request, redirect, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import sqlite3
import os

app = Flask(__name__)

# On a real server the key comes from an environment variable
app.secret_key = os.environ.get("SECRET_KEY", "secure-secret-key")

# Safer session cookie settings
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Lax'
)

def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

# Blocks a page unless the user is logged in
def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if 'user' not in session:
            flash('Please login to access this page.', 'error')
            return redirect('/login')
        return f(*args, **kwargs)
    return wrapper

# Returns an error message, or None if the student data is valid
def validate_student(name, email, course):
    if not name or not course:
        return 'Name and course are required.'
    if len(name) > 50 or len(course) > 50:
        return 'Name and course must be 50 characters or less.'
    if '@' not in email or len(email) > 100:
        return 'Enter a valid email that contains @.'
    return None

@app.route('/')
def index():
    if 'user' in session:
        return redirect('/dashboard')
    return redirect('/login')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user' in session:
        return redirect('/dashboard')

    if request.method == 'POST':
        username = request.form['username'].strip()
        raw_password = request.form['password']

        if len(username) < 3:
            flash('Username must be at least 3 characters.', 'error')
            return render_template('register.html')

        if len(raw_password) < 6:
            flash('Password must be at least 6 characters.', 'error')
            return render_template('register.html')

        password = generate_password_hash(raw_password)

        db = get_db()
        try:
            db.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, password)
            )
            db.commit()
        except sqlite3.IntegrityError:
            flash('That username is already taken.', 'error')
            return render_template('register.html')
        finally:
            db.close()

        flash('Account created! Please login.', 'success')
        return redirect('/login')

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user' in session:
        return redirect('/dashboard')

    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']

        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
        db.close()

        if user and check_password_hash(user['password'], password):
            session['user'] = user['username']
            return redirect('/dashboard')

        flash('Invalid username or password.', 'error')

    return render_template('login.html')

@app.route('/dashboard')
@login_required
def dashboard():
    db = get_db()
    total = db.execute("SELECT COUNT(*) FROM students").fetchone()[0]
    recent = db.execute(
        "SELECT * FROM students ORDER BY id DESC LIMIT 5"
    ).fetchall()
    db.close()
    return render_template('dashboard.html', user=session['user'], total=total, recent=recent)
@app.route('/add-student', methods=['GET', 'POST'])
@login_required
def add_student():
    if request.method == 'POST':
        name = request.form['name'].strip()
        email = request.form['email'].strip().lower()
        course = request.form['course'].strip()

        error = validate_student(name, email, course)

        db = get_db()
        if not error:
            exists = db.execute(
                "SELECT id FROM students WHERE email = ?", (email,)
            ).fetchone()
            if exists:
                error = 'A student with this email already exists.'

        if error:
            db.close()
            flash(error, 'error')
            return render_template('add_student.html', name=name, email=email, course=course)

        db.execute(
            "INSERT INTO students (name, email, course) VALUES (?, ?, ?)",
            (name, email, course)
        )
        db.commit()
        db.close()
        flash('Student added successfully.', 'success')
        return redirect('/students')

    return render_template('add_student.html', name='', email='', course='')

@app.route('/students')
@login_required
def students():
    db = get_db()
    data = db.execute("SELECT * FROM students").fetchall()
    db.close()
    return render_template('students.html', students=data)

@app.route('/edit/<int:student_id>', methods=['GET', 'POST'])
@login_required
def edit_student(student_id):
    db = get_db()
    student = db.execute(
        "SELECT * FROM students WHERE id = ?", (student_id,)
    ).fetchone()

    if student is None:
        db.close()
        flash('Student not found.', 'error')
        return redirect('/students')

    if request.method == 'POST':
        name = request.form['name'].strip()
        email = request.form['email'].strip().lower()
        course = request.form['course'].strip()

        error = validate_student(name, email, course)

        if not error:
            exists = db.execute(
                "SELECT id FROM students WHERE email = ? AND id != ?",
                (email, student_id)
            ).fetchone()
            if exists:
                error = 'Another student already uses this email.'

        if error:
            db.close()
            flash(error, 'error')
            return redirect('/edit/' + str(student_id))

        db.execute(
            "UPDATE students SET name = ?, email = ?, course = ? WHERE id = ?",
            (name, email, course, student_id)
        )
        db.commit()
        db.close()
        flash('Student updated successfully.', 'success')
        return redirect('/students')

    db.close()
    return render_template('edit_student.html', student=student)

@app.route('/delete/<int:student_id>', methods=['POST'])
@login_required
def delete_student(student_id):
    db = get_db()
    db.execute("DELETE FROM students WHERE id = ?", (student_id,))
    db.commit()
    db.close()
    flash('Student deleted.', 'success')
    return redirect('/students')

@app.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    if request.method == 'POST':
        current = request.form['current']
        new = request.form['new']

        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE username = ?", (session['user'],)
        ).fetchone()

        if not check_password_hash(user['password'], current):
            flash('Current password is incorrect.', 'error')
        elif len(new) < 6:
            flash('New password must be at least 6 characters.', 'error')
        else:
            db.execute(
                "UPDATE users SET password = ? WHERE username = ?",
                (generate_password_hash(new), session['user'])
            )
            db.commit()
            db.close()
            flash('Password changed successfully.', 'success')
            return redirect('/dashboard')

        db.close()

    return render_template('change_password.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('You have been logged out.', 'success')
    return redirect('/login')

# Custom error pages
@app.errorhandler(404)
def not_found(e):
    return render_template('error.html', code=404, message='Page not found.'), 404

@app.errorhandler(405)
def method_not_allowed(e):
    return render_template('error.html', code=405, message='This action is not allowed.'), 405

if __name__ == '__main__':
    app.run(debug=True)