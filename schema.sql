PRAGMA foreign_keys=ON;
CREATE TABLE courses(id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE teachers(id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE students(id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE sections(id INTEGER PRIMARY KEY, course_id INTEGER NOT NULL REFERENCES courses(id), teacher_id INTEGER NOT NULL REFERENCES teachers(id), term INTEGER NOT NULL, UNIQUE(course_id,term));
CREATE TABLE enrollments(student_id INTEGER NOT NULL REFERENCES students(id), section_id INTEGER NOT NULL REFERENCES sections(id), PRIMARY KEY(student_id,section_id));
