-- Synthetic fixtures for setup_demo.py only. Column order matches GUI inserts.
CREATE TABLE regteach (
    first_name VARCHAR(80) NOT NULL,
    last_name VARCHAR(80) NOT NULL,
    contact VARCHAR(32),
    email VARCHAR(254) PRIMARY KEY,
    ss_que VARCHAR(255),
    s_ans VARCHAR(255),
    pwd VARCHAR(255)
);

-- Keep IDs as strings: the recognition module joins returned text fields.
CREATE TABLE student (
    Student_ID VARCHAR(32) PRIMARY KEY,
    Name VARCHAR(160) NOT NULL,
    Department VARCHAR(100),
    Course VARCHAR(100),
    Year VARCHAR(32),
    Semester VARCHAR(32),
    Division VARCHAR(32),
    Gender VARCHAR(32),
    DOB VARCHAR(32),
    Mobile_No VARCHAR(32),
    Address VARCHAR(255),
    Roll_No VARCHAR(32),
    Email VARCHAR(254),
    Teacher_Name VARCHAR(160),
    PhotoSample VARCHAR(16)
);

CREATE TABLE stdattendance (
    std_id VARCHAR(32) NOT NULL,
    std_roll_no VARCHAR(32),
    std_name VARCHAR(160),
    std_time VARCHAR(32),
    std_date VARCHAR(32) NOT NULL,
    std_attendance VARCHAR(32),
    PRIMARY KEY (std_id, std_date)
);

-- This teacher is a non-login fixture. Register a local account to test login.
INSERT INTO regteach (first_name, last_name, email)
VALUES ('Demo', 'Teacher', 'teacher@example.invalid');

INSERT INTO student (Student_ID, Name, Department, Course, Year, Semester,
                     Division, Roll_No, Email, Teacher_Name, PhotoSample)
VALUES ('1', 'Demo Student A', 'Computing', 'Demo Course', '2026', '1',
        'A', 'D01', 'a@example.invalid', 'Demo Teacher', 'No'),
       ('2', 'Demo Student B', 'Computing', 'Demo Course', '2026', '1',
        'A', 'D02', 'b@example.invalid', 'Demo Teacher', 'No');

INSERT INTO stdattendance (std_id, std_roll_no, std_name, std_time, std_date, std_attendance)
VALUES ('1', 'D01', 'Demo Student A', '09:00:00', '01/01/2026', 'Present'),
       ('2', 'D02', 'Demo Student B', '09:00:00', '01/01/2026', 'Absent');
