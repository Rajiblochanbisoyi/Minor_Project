from flask_sqlalchemy import SQLAlchemy

# Initialize the SQLAlchemy extension
db = SQLAlchemy()

class User(db.Model):
    """
    User model for authentication and roles.
    This table stores login information.
    """
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    # 'role' can be 'student' or 'admin'
    role = db.Column(db.String(20), nullable=False, default='student')

    # This creates a one-to-one relationship between User and Student
    # 'back_populates' links this to the 'user' attribute in the Student model
    # 'cascade' ensures that if a User is deleted, their associated Student record is also deleted.
    student = db.relationship('Student', back_populates='user', uselist=False, cascade="all, delete-orphan")

    def __repr__(self):
        return f'<User {self.email}>'

class Student(db.Model):
    """
    Student model for registration details.
    This table stores the student's application information.
    """
    __tablename__ = 'students'

    id = db.Column(db.Integer, primary_key=True)
    # This is the foreign key linking to the 'users' table
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True, nullable=False)
    
    phone = db.Column(db.String(20), nullable=True)
    address = db.Column(db.String(255), nullable=True)
    gender = db.Column(db.String(10), nullable=True)
    department = db.Column(db.String(100), nullable=True)
    
    # Store only the filenames or paths relative to the UPLOAD_FOLDER
    photo_path = db.Column(db.String(255), nullable=True)
    id_proof_path = db.Column(db.String(255), nullable=True)
    
    # 'status' can be 'pending', 'approved', 'rejected'
    status = db.Column(db.String(20), nullable=False, default='pending', index=True)

    # This links back to the 'student' attribute in the User model
    user = db.relationship('User', back_populates='student')

    def __repr__(self):
        return f'<Student for User {self.user_id} - {self.status}>'