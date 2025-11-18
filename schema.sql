-- Create 'users' table only if it does NOT exist
CREATE DATABASE student_reg_db;
GO

IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'users') AND type = 'U')
BEGIN
    CREATE TABLE users (
        id INT IDENTITY(1,1) PRIMARY KEY,
        name NVARCHAR(150) NOT NULL,
        email NVARCHAR(150) NOT NULL,
        password_hash NVARCHAR(256) NOT NULL,
        role NVARCHAR(20) NOT NULL DEFAULT 'student',
        CONSTRAINT UQ_users_email UNIQUE (email)
    );
END;
GO

-- Create index only if it does NOT exist
IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'IX_users_email')
BEGIN
    CREATE INDEX IX_users_email ON users (email);
END;
GO


-- Create 'students' table only if it does NOT exist
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'students') AND type = 'U')
BEGIN
    CREATE TABLE students (
        id INT IDENTITY(1,1) PRIMARY KEY,
        user_id INT NOT NULL,
        phone NVARCHAR(20),
        address NVARCHAR(255),
        gender NVARCHAR(10),
        department NVARCHAR(100),
        photo_path NVARCHAR(255),
        id_proof_path NVARCHAR(255),
        status NVARCHAR(20) NOT NULL DEFAULT 'pending',
        CONSTRAINT FK_students_users FOREIGN KEY (user_id) 
            REFERENCES users(id) ON DELETE CASCADE,
        CONSTRAINT UQ_students_user_id UNIQUE (user_id)
    );
END;
GO

-- Create index on students.status if it does NOT exist
IF NOT EXISTS (SELECT * FROM sys.indexes WHERE name = 'IX_students_status')
BEGIN
    CREATE INDEX IX_students_status ON students (status);
END;
GO
