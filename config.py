import os
from dotenv import load_dotenv

# Load environment variables from .env file (if it exists)
load_dotenv()

class Config:
    """Base configuration class."""

    # Secret key for session management and CSRF protection
    # IMPORTANT: Change this to a random, secure value in production!
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'a-very-long-and-random-secret-key-you-should-change'

    # Database configuration
    # Example for MS SQL Server using pyodbc:
    # mssql+pyodbc://<user>:<password>@<server_name>/<database_name>?driver=ODBC+Driver+17+for+SQL+Server
    #
    # Example for local SQL Server Express:
    # mssql+pyodbc://@localhost\SQLEXPRESS/student_reg_db?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes
    
    # --- !! UPDATE THIS LINE !! ---
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'mssql+pyodbc://RAJIBS\SQLEXPRESS/student_reg_db?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes'
    # ------------------------------

    # Silence the SQLAlchemy modification tracking overhead
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Folder for file uploads
    # os.path.abspath creates an absolute path
    # os.path.dirname(__file__) gets the directory of the current file (config.py)
    # 'static/uploads' is the relative path from this directory
    UPLOAD_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'static/uploads')

    # Allowed file extensions for uploads
    ALLOWED_PHOTO_EXTENSIONS = {'png', 'jpg', 'jpeg'}
    ALLOWED_ID_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf'}
