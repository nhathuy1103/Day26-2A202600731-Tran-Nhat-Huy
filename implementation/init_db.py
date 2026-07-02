import sqlite3
import os

SCHEMA_SQL = """
-- Drop tables if they exist
DROP TABLE IF EXISTS enrollments;
DROP TABLE IF EXISTS courses;
DROP TABLE IF EXISTS students;

-- Create students table
CREATE TABLE students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    cohort TEXT NOT NULL,
    score REAL DEFAULT 0.0
);

-- Create courses table
CREATE TABLE courses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    credits INTEGER NOT NULL
);

-- Create enrollments table
CREATE TABLE enrollments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    course_id INTEGER NOT NULL,
    semester TEXT NOT NULL,
    grade TEXT,
    FOREIGN KEY (student_id) REFERENCES students(id),
    FOREIGN KEY (course_id) REFERENCES courses(id)
);
"""

SEED_SQL = """
-- Insert students
INSERT INTO students (name, cohort, score) VALUES 
('Alice Smith', 'A1', 85.5),
('Bob Johnson', 'A1', 92.0),
('Charlie Brown', 'B2', 78.5),
('Diana Prince', 'A1', 95.5),
('Evan Wright', 'B2', 88.0);

-- Insert courses
INSERT INTO courses (title, credits) VALUES 
('Introduction to Python', 3),
('Database Systems', 4),
('Web Development', 3),
('Machine Learning', 4);

-- Insert enrollments
INSERT INTO enrollments (student_id, course_id, semester, grade) VALUES 
(1, 1, 'Fall 2023', 'A'),
(1, 2, 'Fall 2023', 'B+'),
(2, 1, 'Fall 2023', 'A+'),
(2, 3, 'Spring 2024', 'A'),
(3, 2, 'Fall 2023', 'C+'),
(4, 4, 'Spring 2024', 'A'),
(5, 1, 'Fall 2023', 'B'),
(5, 3, 'Spring 2024', 'A-');
"""

def create_database(db_path="lab.db"):
    """
    1. Open SQLite database file.
    2. Execute schema SQL.
    3. Execute seed SQL.
    4. Commit.
    5. Return database path.
    """
    # Remove existing db if it exists for a clean slate during init
    if os.path.exists(db_path):
        os.remove(db_path)
        
    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor()
        
        # Execute schema
        cursor.executescript(SCHEMA_SQL)
        
        # Execute seed
        cursor.executescript(SEED_SQL)
        
        conn.commit()
        print(f"Database initialized successfully at {db_path}")
        return db_path
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    create_database()
