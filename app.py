from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Required for session management

# Database configuration (SQLite)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///students.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize SQLAlchemy and Flask-Migrate
db = SQLAlchemy(app)
migrate = Migrate(app, db)

# Student model with 'year' field
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    year = db.Column(db.Integer, nullable=True)  # New field for year

# -------------------- ROUTES --------------------

# Home route redirects to login or dashboard
@app.route('/')
def home():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

# Login route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        # Hardcoded credentials (can be improved with DB users)
        if username == 'admin' and password == 'admin123':
            session['user_id'] = username
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials. Try again.', 'danger')
    return render_template('login.html')

# Logout
@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect(url_for('login'))

# Dashboard
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    students = Student.query.all()
    total = len(students)

    # Count students by year
    by_year = {}
    for student in students:
        if student.year:
            by_year[student.year] = by_year.get(student.year, 0) + 1
        else:
            by_year['Unknown'] = by_year.get('Unknown', 0) + 1

    return render_template('dashboard.html', total=total, by_year=by_year)

# Add student (GET to show form, POST to submit)
@app.route('/add', methods=['GET', 'POST'])
def add_student():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        year = request.form.get('year')

        # Convert year to int or None if empty
        try:
            year = int(year)
        except (ValueError, TypeError):
            year = None

        new_student = Student(name=name, email=email, year=year)
        db.session.add(new_student)
        db.session.commit()
        flash('Student added successfully!', 'success')
        return redirect(url_for('dashboard'))

    return render_template('add_students.html')

# Delete student
@app.route('/delete/<int:id>')
def delete_student(id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    student = Student.query.get_or_404(id)
    db.session.delete(student)
    db.session.commit()
    flash('Student deleted successfully!', 'success')
    return redirect(url_for('dashboard'))

# View all students
@app.route('/view_students')
def view_students():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    students = Student.query.all()
    return render_template('view_students.html', students=students)

# Optional aliases for previous URLs if you want:
@app.route('/add_students')
def add_students_alias():
    return redirect(url_for('add_student'))

# -------------------- MAIN --------------------

if __name__ == "__main__":
    app.run(debug=True)
