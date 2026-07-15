CREATE DATABASE IF NOT EXISTS student_performance_db;
USE student_performance_db;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('Admin', 'Teacher', 'Student') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    age INT,
    gender VARCHAR(20),
    attendance_percentage FLOAT,
    study_hours_per_day FLOAT,
    previous_semester_marks FLOAT,
    assignment_score FLOAT,
    quiz_score FLOAT,
    midterm_marks FLOAT,
    final_exam_marks FLOAT,
    participation_score FLOAT,
    internet_access BOOLEAN,
    parental_education VARCHAR(100),
    family_income VARCHAR(50),
    sleep_hours FLOAT,
    extra_curricular_activities BOOLEAN,
    performance_category VARCHAR(20), -- Target Variable: Pass, Fail, Average, Excellent
    user_id INT, -- To link the student to their user account (optional, for student view)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- Insert a default admin
-- Password is 'admin123' (hashed using bcrypt)
INSERT IGNORE INTO users (username, email, password_hash, role) VALUES 
('admin', 'admin@example.com', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjIQqiRQmO', 'Admin');
