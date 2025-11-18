Student Registration System (Flask + MS SQL Server)

This is a full-stack web application for managing student registrations, built with a Python (Flask) backend, MS SQL Server database, and a custom "tech-themed" dark-mode frontend.

The application provides a secure, role-based system for Students to register and Admins to manage and approve new applications.

<!-- Placeholder - Replace with your own screenshot -->
<!-- Placeholder - Replace with your own screenshot -->

Features

Student Features

Secure Registration: A modern registration form with password hashing.

Document Upload: Students can upload a personal photo and an ID proof (PDF/JPG).

Personal Dashboard: A login-protected page to check the real-time status of their application (Pending, Approved, or Rejected).

Print Confirmation: Once approved, students can view and print a registration confirmation page.

Admin Features

Secure Admin Account: Admin accounts are created via a secure CLI command, not through public registration.

Central Dashboard: An overview of all student applications with key statistics (Total, Pending, Approved, Rejected).

Full Student List: A complete, searchable table of all students, showing all their details (Phone, Address, etc.).

Search & Filter: Admins can easily find students by Name, Department, or Status.

Application Management: AdmAnis can "Approve" or "Reject" any pending application.

View Full Details: A "View" page for each student to see all their information and review their uploaded Photo and ID Proof.

Delete Student: Admins can permanently delete a student's record, which also removes their user account and all uploaded files.

Technology Stack

Backend: Python 3, Flask

Database: Microsoft SQL Server

ORM: Flask-SQLAlchemy

DB Driver: pyodbc

Frontend: HTML5, CSS3, JavaScript (for client-side validation)

Security: Werkzeug (for password hashing and secure filenames)

Environment: venv (Virtual Environment)

CLI: click (for custom Flask commands)

Project Structure

/
├── app.py             # Main Flask application, routes, logic
├── config.py          # Configuration (DB URI, Secret Key)
├── database.py        # Database setup (SQLAlchemy instance, models)
├── schema.sql         # SQL script to create tables (for reference)
├── README.md          # This file
├── requirements.txt   # Python dependencies
├── static/
│   ├── css/
│   │   └── style.css  # Main stylesheet (dark "tech" theme)
│   ├── js/
│   │   └── script.js  # Frontend validation
│   └── uploads/       # Stores student photos & ID proofs
└── templates/
    ├── admin_dashboard.html # Admin's main view
    ├── base.html          # Base template for extension
    ├── confirmation.html  # Student's registration confirmation
    ├── home.html          # Public home page
    ├── login.html         # Login form
    ├── register.html      # Student registration form
    ├── student_dashboard.html # Student's main view
    └── view_student.html    # Admin's view for a single student


Setup & Installation (Local Development)

Follow these steps to run the project on your local machine.

1. Prerequisites

Python 3.10+

MS SQL Server: A running instance (e.g., SQL Server Express).

MS ODBC Driver: You MUST have the Microsoft ODBC Driver for SQL Server installed.

2. Clone the Repository

Clone (or download) this project to your local machine:

git clone <your-repository-url>
cd student-registration-system


3. Set Up a Virtual Environment

Create and activate a Python virtual environment:

# Windows
python -m venv venv
.\venv\Scripts\activate


4. Install Dependencies

Install all required libraries from the requirements.txt file:

pip install -r requirements.txt


5. Configure the Database

Open MS SQL Server Management Studio and create a new, empty database. (e.g., name it student_reg_db).

Open the config.py file in your code editor.

Find the SQLALCHEMY_DATABASE_URI line.

You must edit this line to match your SQL Server setup.

Example for SQL Server Express (Windows Auth):

'mssql+pyodbc://@localhost\SQLEXPRESS/student_reg_db?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes'


Example with Username/Password:

'mssql+pyodbc://YOUR_USERNAME:YOUR_PASSWORD@YOUR_SERVER_NAME/student_reg_db?driver=ODBC+Driver+17+for+SQL+Server'


6. Create the Database Tables

Run the custom Flask command to create the users and students tables:

flask create-db


You should see a message: "Database tables created."

7. Create Your Admin User

You cannot register as an admin. You must create an admin account using this command:

# Replace with your own details
flask create-admin "Your Admin Name" "admin@example.com" "your-strong-password"


You should see a message: "Admin user ... created successfully."

8. Run the Application

You are all set! Run the Flask development server:

flask run


Your application will be running on http://127.0.0.1:5000/.

How to Use

Register as a Student:

Go to http://127.0.0.1:5000/register

Fill out the form and upload the required files.

After registering, you can log in, but you will see your status as "Pending."

Log in as an Admin:

Go to http://127.0.0.1:5000/login

Log in using the admin account you created in Step 7.

You will be redirected to the /admin/dashboard.

Manage Applications:

On the admin dashboard, you will see the new student you registered.

You can "Approve," "Reject," or "Delete" the student.

Click "View" to see their full details and uploaded documents.

Check Student Status:

Log out as the admin.

Log back in as the student.

You will now see your status has been updated to "Approved" (or "Rejected").