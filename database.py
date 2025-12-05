import sqlite3
import pandas as pd
from datetime import datetime

class Database:
    def __init__(self, db_name='chatbot.db'):
        self.conn = sqlite3.connect(db_name, check_same_thread=False)
        self.create_tables()
        
    def create_tables(self):
        """Create necessary tables"""
        cursor = self.conn.cursor()
        
        # FAQ table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS faqs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                category TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Chat logs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_message TEXT NOT NULL,
                bot_response TEXT NOT NULL,
                intent TEXT,
                confidence REAL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Student data table (example)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                student_id TEXT PRIMARY KEY,
                name TEXT,
                attendance REAL,
                fees_paid BOOLEAN,
                semester INTEGER
            )
        ''')
        
        self.conn.commit()
        
    def insert_faq(self, question, answer, category="general"):
        """Insert a new FAQ"""
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO faqs (question, answer, category) VALUES (?, ?, ?)",
            (question, answer, category)
        )
        self.conn.commit()
        return cursor.lastrowid
    
    def search_faq(self, keyword):
        """Search FAQs by keyword"""
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT question, answer FROM faqs WHERE question LIKE ? OR answer LIKE ?",
            (f'%{keyword}%', f'%{keyword}%')
        )
        return cursor.fetchall()
    
    def log_chat(self, user_message, bot_response, intent=None, confidence=0.0):
        """Log chat interactions"""
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO chat_logs (user_message, bot_response, intent, confidence) VALUES (?, ?, ?, ?)",
            (user_message, bot_response, intent, confidence)
        )
        self.conn.commit()
        
    def get_student_info(self, student_id="default"):
        """Get student information (example)"""
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT * FROM students WHERE student_id = ?",
            (student_id,)
        )
        result = cursor.fetchone()
        
        if result:
            return {
                'student_id': result[0],
                'name': result[1],
                'attendance': result[2],
                'fees_paid': bool(result[3]),
                'semester': result[4]
            }
        return None
        
    def close(self):
        """Close database connection"""
        self.conn.close()

# Initialize database
db = Database()

# Insert sample FAQs (run once)
def initialize_sample_data():
    sample_faqs = [
        ("What is the library timing?", "Library is open from 8 AM to 10 PM on weekdays.", "facilities"),
        ("How to apply for leave?", "Submit leave application through student portal at least 2 days in advance.", "procedures"),
        ("When is the last date for fee payment?", "Last date for semester fee payment is 30th November.", "fees"),
        ("How to download hall ticket?", "Hall tickets can be downloaded from the examination portal 1 week before exams.", "exams"),
    ]
    
    for question, answer, category in sample_faqs:
        db.insert_faq(question, answer, category)
    
    # Sample student data
    cursor = db.conn.cursor()
    cursor.execute(
        "INSERT OR REPLACE INTO students VALUES (?, ?, ?, ?, ?)",
        ("S12345", "Tapan Khandelwal", 85.5, True, 7)
    )
    db.conn.commit()
    print("Sample data inserted!")

# Uncomment to initialize sample data
# initialize_sample_data()