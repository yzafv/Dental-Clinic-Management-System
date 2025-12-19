-- dental_clinic_db.sql
CREATE DATABASE IF NOT EXISTS dental_clinic_db;
USE dental_clinic_db;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(64) UNIQUE,
    password_hash VARCHAR(128),
    fullname VARCHAR(128)

    
);
CREATE TABLE IF NOT EXISTS treatments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(128),
    description TEXT,
    price DECIMAL(10,2),
    active TINYINT DEFAULT 1
)


CREATE TABLE IF NOT EXISTS patients (
    id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(64),
    last_name VARCHAR(64),
    age INT,
    gender VARCHAR(16),
    contact VARCHAR(64),
    address TEXT
);

CREATE TABLE IF NOT EXISTS appointments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT,
    treatment_id INT,
    appt_datetime DATETIME,
    status VARCHAR(32)
);

CREATE TABLE IF NOT EXISTS invoices (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT,
    appointment_id INT,
    treatment_id INT,
    amount DECIMAL(10,2),
    status VARCHAR(32),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- seed admin user (password: delima hashed with SHA256)
INSERT INTO users (username, password_hash, fullname) VALUES ('alyza', SHA2('delima',256), 'Administrator');
