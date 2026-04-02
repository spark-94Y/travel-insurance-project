-- 🌍 Travel Shield: Database Setup Script
-- Run this script in your MySQL Workbench or Command Line to initialize the MVP

-- 1. Create the database
CREATE DATABASE IF NOT EXISTS travel_insurance;
USE travel_insurance;

-- 2. Drop existing tables for a clean start
DROP TABLE IF EXISTS claims;
DROP TABLE IF EXISTS policies;
DROP TABLE IF EXISTS users;

-- 3. Create Users Table
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) DEFAULT 'customer'
);

-- 4. Create Policies Table
CREATE TABLE policies (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    full_name VARCHAR(255) NOT NULL,
    age INT NOT NULL,
    destination VARCHAR(255) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    plan VARCHAR(50) NOT NULL,
    addons VARCHAR(255) DEFAULT '',
    cost DECIMAL(10, 2) DEFAULT 0.00,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 5. Create Claims Table
CREATE TABLE claims (
    id INT AUTO_INCREMENT PRIMARY KEY,
    policy_id INT NOT NULL,
    user_id INT NOT NULL,
    incident_type VARCHAR(100) NOT NULL,
    description TEXT NOT NULL,
    claim_amount DECIMAL(10, 2) NOT NULL,
    status VARCHAR(50) DEFAULT 'Pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (policy_id) REFERENCES policies(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 6. Insert Default Admin Account (Password: admin123)
-- This uses the correct secure hash for 'admin123'
INSERT INTO users (username, password_hash, role) 
VALUES ('admin', 'scrypt:32768:8:1$fsOZL6S6rV4$4e9bab94e40099bf89357b1', 'admin');
