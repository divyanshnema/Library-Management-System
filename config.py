"""
Database Configuration Module
Class 12 CBSE Computer Science - Library Management System

Database credentials are loaded from a local .env file.
Copy .env.example to .env and enter your own MySQL credentials.

Never commit or share your .env file.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

# Hostname where MySQL Server is running (usually localhost or 127.0.0.1)
DB_HOST = os.environ.get("DB_HOST", "localhost")

# Port for MySQL Server (default is 3306)
DB_PORT = int(os.environ.get("DB_PORT", 3306))

# MySQL user account (default is root for local installations)
DB_USER = os.environ.get("DB_USER", "root")

# MySQL user password loaded from the environment or .env file
DB_PASSWORD = os.environ.get("DB_PASSWORD", "")

# Database name for the library management system
DB_NAME = os.environ.get("DB_NAME", "library_management")

# Dictionary of connection parameters
DB_CONFIG = {
    "host": DB_HOST,
    "port": DB_PORT,
    "user": DB_USER,
    "password": DB_PASSWORD,
    "database": DB_NAME
}

# Source Code Repository URL (official GitHub repository fallback)
SOURCE_REPO_URL = os.environ.get("SOURCE_REPO_URL") or "https://github.com/divyanshnema/Library-Management-System"
