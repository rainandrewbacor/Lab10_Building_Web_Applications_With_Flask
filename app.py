from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from functools import wraps
from forms import RegisterForm, LoginForm, EditProfile
from models import db, User, Student

import os

app = Flask(__name__, instance_relative_config=True)

current_working_directory = os.getcwd()
static_folder_path = app.static_folder
print(f"DEBUG: Current working directory (os.getcwd()): {current_working_directory}")
print(f"DEBUG: Flask static folder (app.static_folder) : {static_folder_path}")
print(f"DEBUG: Does static folder exist at app.static_folder? {os.path.isdir(static_folder_path)}")

css_file_path = os.path.join(static_folder_path, 'css', 'style.css')
image_file_path = os.path.join(static_folder_path, 'images', 'TUP.png')
print(f"DEBUG: Expected style.css path: {css_file_path}")
print(f"DEBUG: Does style.css exist at expected path? {os.path.exists(css_file_path)}")
print(f"DEBUG: Expected TUP.png path: {image_file_path}")
print(f"DEBUG: Does TUP.png exist at expected path? {os.path.exists(image_file_path)}")

app.config['SECRET_KEY'] = 'my-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(app.instance_path, 'app.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join(app.static_folder, "uploads")
app.config['MAX_CONTENT_LENGTH'] = 2 * 1024 * 1024 
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to see the dashboard.'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated:
            return login_manager.unauthorized()
        if current_user.role != 'admin':
            flash("You do not have the permission to access this functionality.")
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    return wrapper

def validate_image(file):
    accepted_file_ext = {'jpg', 'jpeg', 'png'}
    accepted_file_mime = {'image/jpeg', 'image/png'}

    ext = file.filename.rsplit('.', 1)[-1].lower()
    if ext not in accepted_file_ext:
        return None
    if file.mimetype not in accepted_file_mime:
        return None
    return ext

    


# Add 404 Error Handler to app.py
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(403)
def forbidden(e):
    return render_template('403.html'), 403

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    # Prevent Duplicate Email Registration
    existing_user = User.query.filter_by(email=form.email.data).first()
    if existing_user:
        flash("Email already registered.")
        return redirect(url_for('register'))
    if form.validate_on_submit():
        hashed_pw = generate_password_hash(form.password.data)
        role = form.role.data
        user = User(display_name=form.display_name.data, email=form.email.data, password=hashed_pw, role=role)
        db.session.add(user)
        db.session.commit()
        flash("Registration Successful!")
        # Print Form Validation Result
        print("Form submitted!")
        return redirect(url_for('login'))
    else:
        print("Validation failed.")
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and check_password_hash(user.password, form.password.data):
            login_user(user)
            flash("Logged in successfully.")
            # Print Form Validation Result
            print("Form submitted!")
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid email or password.")
            print("Validation failed.")
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("You havae been logged out.")
    return redirect(url_for('home'))

@app.route('/dashboard')
@login_required
def dashboard(): 
    # Sort Students Alphabetically Before Displaying
    students = Student.query.order_by(Student.full_name).all()
    return render_template('dashboard.html', students=students)

@app.route('/add-student', methods=['POST'])
@login_required
@admin_required
def add_student():
    name = request.form['name']
    email = request.form['email']
    student = Student(full_name=name, email=email)
    db.session.add(student)
    db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/delete-student/<int:id>')
@login_required
@admin_required
def delete_student(id):
    student = Student.query.get_or_404(id)
    db.session.delete(student)
    db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/manage-profile', methods=['GET', 'POST'])
@login_required
def manage_profile():
    form = EditProfile()
    if form.validate_on_submit():
        current_user.display_name = form.display_name.data.strip()

        file = form.image_filename.data
        if file and file.filename:
            ext = validate_image(file)
            filename = f"user_{current_user.id}.{ext}"
            secure_name = secure_filename(filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], secure_name))

            if current_user.image_filename and current_user.image_filename != filename: 
                old_path = os.path.join(app.config['UPLOAD_FOLDER'], current_user.image_filename)
                if os.path.exists(old_path):
                    os.remove(old_path)

            current_user.image_filename = filename

        db.session.commit()
        flash("Profile updated.")
        return redirect(url_for('manage_profile'))
    if request.method == 'GET':
        form.display_name.data = current_user.display_name # Display current name if only changing profile
    return render_template('profile_management.html', form=form)

if __name__ == '__main__':
    if not os.path.exists(os.path.join(app.instance_path, 'app.db')):
        os.makedirs(app.instance_path, exist_ok=True)
        with app.app_context():
            db.create_all()
    app.run(debug=True)
    
