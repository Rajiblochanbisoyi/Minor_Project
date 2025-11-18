import os
import uuid
from functools import wraps
import click
from flask import (
    Flask, render_template, request, redirect, url_for,
    session, flash, send_from_directory
)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from config import Config
from database import db, User, Student

# --- Application Setup ---

app = Flask(__name__)
app.config.from_object(Config)

# Initialize database
db.init_app(app)

# Ensure the upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# --- Helper Functions ---

def allowed_file(filename, allowed_set):
    """Check if the uploaded file's extension is allowed."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in allowed_set

def get_unique_filename(filename):
    """Generate a unique filename to prevent overwrites."""
    ext = filename.rsplit('.', 1)[1].lower()
    unique_name = f"{uuid.uuid4()}.{ext}"
    return secure_filename(unique_name)

# --- Decorators for Access Control ---

def login_required(f):
    """
    Decorator to ensure a user is logged in.
    Redirects to the login page if the user is not in the session.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """
    Decorator to ensure a user is an admin.
    Must be used *after* @login_required.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get('role') != 'admin':
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    return decorated_function

# --- CLI Commands ---

@app.cli.command("create-admin")
@click.argument("name")
@click.argument("email")
@click.argument("password")
def create_admin(name, email, password):
    """Create a new admin user."""
    with app.app_context():
        # Check if user already exists
        if User.query.filter_by(email=email).first():
            print(f"Error: User with email {email} already exists.")
            return

        # Create new admin user
        hashed_password = generate_password_hash(password)
        new_admin = User(
            name=name,
            email=email,
            password_hash=hashed_password,
            role='admin'
        )
        db.session.add(new_admin)
        db.session.commit()
        print(f"Admin user {name} ({email}) created successfully.")

@app.cli.command("create-db")
def create_db():
    """Creates the database tables."""
    with app.app_context():
        db.create_all()
        print("Database tables created.")

# --- Public Routes ---

@app.route('/')
def home():
    """Home page."""
    return render_template('home.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Student registration page."""
    if request.method == 'POST':
        # --- Form Data ---
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        phone = request.form.get('phone')
        address = request.form.get('address')
        gender = request.form.get('gender')
        department = request.form.get('department')

        # --- File Uploads ---
        photo_file = request.files.get('photo')
        id_proof_file = request.files.get('id_proof')

        # --- Basic Validation ---
        if not all([name, email, password, photo_file, id_proof_file]):
            flash('Please fill out all required fields (Name, Email, Password, Photo, ID Proof).', 'danger')
            return redirect(request.url)

        # Check if email already exists
        if User.query.filter_by(email=email).first():
            flash('Email address is already registered.', 'danger')
            return redirect(request.url)

        # --- File Validation and Saving ---
        photo_path = None
        if photo_file and allowed_file(photo_file.filename, app.config['ALLOWED_PHOTO_EXTENSIONS']):
            photo_filename = get_unique_filename(photo_file.filename)
            photo_path = os.path.join(app.config['UPLOAD_FOLDER'], photo_filename)
            photo_file.save(photo_path)
            photo_path = photo_filename # Store relative path
        else:
            flash('Invalid photo file type.', 'danger')
            return redirect(request.url)

        id_proof_path = None
        if id_proof_file and allowed_file(id_proof_file.filename, app.config['ALLOWED_ID_EXTENSIONS']):
            id_filename = get_unique_filename(id_proof_file.filename)
            id_proof_path = os.path.join(app.config['UPLOAD_FOLDER'], id_filename)
            id_proof_file.save(id_proof_path)
            id_proof_path = id_filename # Store relative path
        else:
            flash('Invalid ID proof file type.', 'danger')
            return redirect(request.url)

        # --- Create User and Student Records ---
        try:
            # Hash the password
            hashed_password = generate_password_hash(password)

            # Create the User record
            new_user = User(
                name=name,
                email=email,
                password_hash=hashed_password,
                role='student'
            )

            # Create the Student record
            new_student = Student(
                phone=phone,
                address=address,
                gender=gender,
                department=department,
                photo_path=photo_path,
                id_proof_path=id_proof_path,
                status='pending',
                user=new_user  # This links the student to the user
            )

            # Add to session and commit
            db.session.add(new_user)
            db.session.add(new_student)
            db.session.commit()

            flash('Registration successful! Please wait for admin approval.', 'success')
            return redirect(url_for('login'))

        except Exception as e:
            db.session.rollback()
            flash(f'An error occurred during registration: {e}', 'danger')
            # Clean up saved files if registration fails
            if photo_path and os.path.exists(os.path.join(app.config['UPLOAD_FOLDER'], photo_path)):
                os.remove(os.path.join(app.config['UPLOAD_FOLDER'], photo_path))
            if id_proof_path and os.path.exists(os.path.join(app.config['UPLOAD_FOLDER'], id_proof_path)):
                os.remove(os.path.join(app.config['UPLOAD_FOLDER'], id_proof_path))
            return redirect(request.url)

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login page."""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        if not email or not password:
            flash('Email and password are required.', 'danger')
            return redirect(request.url)

        user = User.query.filter_by(email=email).first()

        # Check if user exists and password is correct
        if user and check_password_hash(user.password_hash, password):
            # Store user info in session
            session['user_id'] = user.id
            session['name'] = user.name
            session['role'] = user.role

            flash('Logged in successfully.', 'success')

            # Redirect based on role
            if user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('student_dashboard'))
        else:
            flash('Invalid email or password.', 'danger')
            return redirect(request.url)

    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    """Logs the user out."""
    session.pop('user_id', None)
    session.pop('name', None)
    session.pop('role', None)
    flash('You have been logged out.', 'success')
    return redirect(url_for('home'))

# --- Student Routes ---

@app.route('/student/dashboard')
@login_required
def student_dashboard():
    """Student dashboard page."""
    if session.get('role') != 'student':
        flash('Access denied.', 'danger')
        return redirect(url_for('home'))

    student = Student.query.filter_by(user_id=session['user_id']).first()
    if not student:
        flash('Student record not found.', 'danger')
        return redirect(url_for('logout'))

    return render_template('student_dashboard.html', student=student, user=student.user)

@app.route('/student/confirmation')
@login_required
def student_confirmation():
    """Displays a printable registration confirmation page."""
    if session.get('role') != 'student':
        flash('Access denied.', 'danger')
        return redirect(url_for('home'))

    student = Student.query.filter_by(user_id=session['user_id']).first()
    if not student:
        flash('Student record not found.', 'danger')
        return redirect(url_for('logout'))
    
    if student.status != 'approved':
        flash('Your registration is not yet approved.', 'warning')
        return redirect(url_for('student_dashboard'))

    return render_template('confirmation.html', student=student, user=student.user)


# --- Admin Routes ---

@app.route('/admin/dashboard')
@login_required
@admin_required
def admin_dashboard():
    """Admin dashboard to view and manage students."""
    # Get search parameters
    search_name = request.args.get('name', '').strip()
    search_dept = request.args.get('department', '').strip()
    search_status = request.args.get('status', '').strip()

    # Base query joining Student and User tables
    query = db.session.query(Student, User).join(User, Student.user_id == User.id)

    # Apply filters
    if search_name:
        query = query.filter(User.name.ilike(f'%{search_name}%'))
    if search_dept:
        query = query.filter(Student.department.ilike(f'%{search_dept}%'))
    if search_status:
        query = query.filter(Student.status == search_status)
    
    # Get all matching students
    students_data = query.all() # Returns a list of (Student, User) tuples

    # Dashboard stats
    stats = {
        'total': Student.query.count(),
        'pending': Student.query.filter_by(status='pending').count(),
        'approved': Student.query.filter_by(status='approved').count(),
        'rejected': Student.query.filter_by(status='rejected').count()
    }

    return render_template(
        'admin_dashboard.html',
        students_data=students_data,
        stats=stats,
        search_params={ 'name': search_name, 'department': search_dept, 'status': search_status }
    )

@app.route('/admin/student/<int:student_id>')
@login_required
@admin_required
def view_student(student_id):
    """View details of a single student."""
    student_data = db.session.query(Student, User).join(User, Student.user_id == User.id).filter(Student.id == student_id).first_or_404()
    student, user = student_data
    return render_template('view_student.html', student=student, user=user)

@app.route('/admin/approve/<int:student_id>', methods=['POST'])
@login_required
@admin_required
def approve_student(student_id):
    """Approve a student's registration."""
    student = Student.query.get_or_404(student_id)
    student.status = 'approved'
    db.session.commit()
    flash(f'Student {student.user.name} has been approved.', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/reject/<int:student_id>', methods=['POST'])
@login_required
@admin_required
def reject_student(student_id):
    """Reject a student's registration."""
    student = Student.query.get_or_404(student_id)
    student.status = 'rejected'
    db.session.commit()
    flash(f'Student {student.user.name} has been rejected.', 'warning')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def delete_student(user_id):
    """Deletes a user, their student record, and their uploaded files."""
    user = User.query.get_or_404(user_id)
    student = user.student
    
    # Store file paths before we delete the record
    photo_path = None
    id_proof_path = None

    if student:
        if student.photo_path:
            photo_path = os.path.join(app.config['UPLOAD_FOLDER'], student.photo_path)
        if student.id_proof_path:
            id_proof_path = os.path.join(app.config['UPLOAD_FOLDER'], student.id_proof_path)

    try:
        # Delete the user. The cascade delete in database.py
        # will automatically delete the associated student record.
        db.session.delete(user)
        db.session.commit()

        # Now that the DB operation is successful, delete the files
        if photo_path and os.path.exists(photo_path):
            os.remove(photo_path)
        if id_proof_path and os.path.exists(id_proof_path):
            os.remove(id_proof_path)
        
        flash(f'Successfully deleted user {user.name} and all associated data.', 'success')

    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting user: {e}', 'danger')

    return redirect(url_for('admin_dashboard'))


# --- Secure File Serving Route ---

@app.route('/uploads/<path:filename>')
@login_required
def uploaded_file(filename):
    """
    Securely serve uploaded files.
    - Admins can see any file.
    - Students can only see their own files.
    """
    if session.get('role') == 'admin':
        # Admin can access any file
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

    # Student access check
    student = Student.query.filter_by(user_id=session['user_id']).first()
    if student and (filename == student.photo_path or filename == student.id_proof_path):
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

    # Deny access if not admin and not their own file
    flash('You are not authorized to view this file.', 'danger')
    return redirect(url_for('home'))


# --- Main Entry Point ---

if __name__ == '__main__':
    app.run(debug=True)