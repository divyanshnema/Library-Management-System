-- =====================================================================
-- Library Management System - Database Initialization Script
-- Subject: Class 12 CBSE Computer Science Practical Examination
-- Database Name: library_management
-- RDBMS: MySQL 8.0+
-- =====================================================================

-- ---------------------------------------------------------------------
-- 1. Create and Select Database
-- ---------------------------------------------------------------------
CREATE DATABASE IF NOT EXISTS library_management;
USE library_management;

-- ---------------------------------------------------------------------
-- 2. Create Table: books
-- Stores the inventory and catalog of books in the library.
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS books (
    book_id INT AUTO_INCREMENT PRIMARY KEY,
    book_name VARCHAR(150) NOT NULL,
    author VARCHAR(100) NOT NULL,
    publisher VARCHAR(100),
    category VARCHAR(60),
    total_copies INT NOT NULL,
    available_copies INT NOT NULL,

    -- Constraints to ensure data integrity for book counts
    CONSTRAINT chk_total_copies CHECK (total_copies > 0),
    CONSTRAINT chk_available_copies CHECK (available_copies >= 0 AND available_copies <= total_copies)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 3. Create Table: students
-- Stores records of registered school students.
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS students (
    student_id INT AUTO_INCREMENT PRIMARY KEY,
    student_name VARCHAR(100) NOT NULL,
    class VARCHAR(20) NOT NULL,
    section VARCHAR(10) NOT NULL,
    roll_number VARCHAR(20) NOT NULL,
    phone_number VARCHAR(15),

    -- Unique constraint: A student is uniquely identified by Class, Section, and Roll Number
    CONSTRAINT uq_student_class_sec_roll UNIQUE (class, section, roll_number)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 4. Create Table: issued_books
-- Tracks book borrowing transactions, due dates, returns, and fines.
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS issued_books (
    issue_id INT AUTO_INCREMENT PRIMARY KEY,
    book_id INT NOT NULL,
    student_id INT NOT NULL,
    issue_date DATE NOT NULL,
    due_date DATE NOT NULL,
    return_date DATE NULL,
    fine DECIMAL(10, 2) DEFAULT 0.00,

    -- Foreign keys protect transaction history using ON DELETE RESTRICT
    CONSTRAINT fk_issue_book FOREIGN KEY (book_id)
        REFERENCES books(book_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT fk_issue_student FOREIGN KEY (student_id)
        REFERENCES students(student_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,

    -- Indexes for faster lookups on frequently queried columns
    INDEX idx_issued_books_book (book_id),
    INDEX idx_issued_books_student (student_id),
    INDEX idx_issued_books_return_date (return_date)
) ENGINE=InnoDB;
