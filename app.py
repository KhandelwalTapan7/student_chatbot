"""
Smart Student Chatbot - Clean Working Version
No logging issues, guaranteed to work
"""

from flask import Flask, render_template, request, jsonify
import json
import random
import joblib
import os
from datetime import datetime
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

# ===== SIMPLE CHATBOT CLASS =====
class StudentChatbot:
    def __init__(self):
        self.model = None
        self.responses = {}
    
    def load_data(self):
        """Load training data"""
        with open('data/intents.json', 'r', encoding='utf-8') as f:
            intents = json.load(f)
        
        patterns = []
        tags = []
        self.responses = {}
        
        for intent in intents['intents']:
            tag = intent['tag']
            self.responses[tag] = intent['responses']
            for pattern in intent['patterns']:
                patterns.append(pattern.lower())
                tags.append(tag)
        
        return patterns, tags
    
    def train(self):
        """Train the chatbot model"""
        print("[INFO] Training chatbot model...")
        patterns, tags = self.load_data()
        
        # Create and train model
        self.model = Pipeline([
            ('tfidf', TfidfVectorizer(max_features=1000)),
            ('clf', MultinomialNB())
        ])
        
        self.model.fit(patterns, tags)
        
        # Save model
        os.makedirs('models', exist_ok=True)
        joblib.dump(self.model, 'models/chatbot.pkl')
        joblib.dump(self.responses, 'models/responses.pkl')
        
        print(f"[SUCCESS] Model trained with {len(set(tags))} intents")
    
    def load(self):
        """Load trained model"""
        if os.path.exists('models/chatbot.pkl'):
            self.model = joblib.load('models/chatbot.pkl')
            self.responses = joblib.load('models/responses.pkl')
            print("[SUCCESS] Model loaded")
            return True
        return False
    
    def predict(self, text):
        """Predict intent from text"""
        if not self.model:
            if not self.load():
                self.train()
        
        text_lower = text.lower()
        intent = self.model.predict([text_lower])[0]
        
        # Get confidence
        proba = self.model.predict_proba([text_lower])[0]
        idx = list(self.model.classes_).index(intent)
        confidence = proba[idx]
        
        return intent, float(confidence)
    
    def respond(self, intent, user_text=""):
        """Generate response"""
        if intent in self.responses:
            return random.choice(self.responses[intent])
        
        # Fallback responses
        if 'attendance' in user_text.lower():
            return "Your attendance is 85% for this semester."
        elif 'exam' in user_text.lower():
            return "Exams: Midterm (Oct 15-20), Final (Dec 10-20)."
        elif 'fee' in user_text.lower():
            return "Semester fee: ₹45,000. Due: 30th November."
        elif any(word in user_text.lower() for word in ['class', 'timetable', 'schedule']):
            return "Today's classes: 9 AM - AI Lab, 11 AM - Data Structures, 2 PM - Mathematics."
        elif 'faculty' in user_text.lower():
            return "AI: Dr. Sharma, ML: Dr. Verma, DS: Dr. Gupta."
        elif 'hello' in user_text.lower():
            return "Hello! I'm your Student Assistant. How can I help?"
        elif 'thank' in user_text.lower():
            return "You're welcome!"
        else:
            return "I can help with: attendance, exams, fees, timetable, courses, faculty info. What would you like to know?"

# ===== CREATE CHATBOT INSTANCE =====
chatbot = StudentChatbot()

# ===== FLASK APP =====
app = Flask(__name__)

# Simple student database
student_db = {
    "S12345": {
        "name": "Tapan Khandelwal",
        "attendance": 85.5,
        "fees_paid": True,
        "semester": 7,
        "courses": ["AI", "Machine Learning", "Data Science"]
    }
}

@app.route('/')
def home():
    """Home page - chat interface"""
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def handle_chat():
    """Process chat messages"""
    try:
        data = request.json
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({
                'response': "Please enter a message.",
                'intent': 'empty',
                'confidence': 0.0
            })
        
        print(f"User: {user_message}")
        
        # Get intent and response
        intent, confidence = chatbot.predict(user_message)
        response = chatbot.respond(intent, user_message)
        
        # Custom responses for specific intents
        if intent == "attendance":
            student = student_db.get("S12345")
            if student:
                response = f"{student['name']}, your attendance is {student['attendance']}% in semester {student['semester']}."
        
        elif intent == "fees":
            student = student_db.get("S12345")
            if student:
                status = "PAID" if student['fees_paid'] else "PENDING"
                response = f"Fee Status: {status}\nAmount: ₹45,000\nDue: 30th November\nStudent: {student['name']}"
        
        elif intent == "courses":
            student = student_db.get("S12345")
            if student:
                courses = ', '.join(student['courses'])
                response = f"Your courses this semester: {courses}"
        
        return jsonify({
            'response': response,
            'intent': intent,
            'confidence': round(confidence, 2),
            'timestamp': datetime.now().strftime("%H:%M:%S")
        })
    
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({
            'response': "Sorry, I encountered an error. Please try again.",
            'error': str(e)
        })

@app.route('/train', methods=['GET'])
def train_model():
    """Retrain the model"""
    chatbot.train()
    return jsonify({
        'success': True,
        'message': 'Model retrained successfully!'
    })

@app.route('/student', methods=['GET'])
def get_student_info():
    """Get student information"""
    student = student_db.get("S12345")
    if student:
        return jsonify(student)
    return jsonify({'error': 'Student not found'})

@app.route('/faq', methods=['GET'])
def get_faqs():
    """Get frequently asked questions"""
    faqs = [
        {"question": "What is my attendance?", "answer": "Check your attendance on student portal or ask me!"},
        {"question": "When are exams?", "answer": "Midterm: Oct 15-20, Final: Dec 10-20"},
        {"question": "Fee payment deadline?", "answer": "30th November each semester"},
        {"question": "Library timings?", "answer": "8 AM - 10 PM (Weekdays), 9 AM - 6 PM (Weekends)"},
        {"question": "Faculty contacts?", "answer": "Available on university website under Faculty section"}
    ]
    return jsonify({'faqs': faqs})

if __name__ == '__main__':
    # Initialize chatbot
    print("=" * 60)
    print("STUDENT ASSISTANT CHATBOT")
    print("=" * 60)
    
    # Try to load existing model, else train new one
    if not chatbot.load():
        print("[INFO] No model found. Training new model...")
        chatbot.train()
    
    print("[SUCCESS] Chatbot is ready!")
    print(f"[SERVER] Starting at: http://localhost:5000")
    print("[ACTION] Open the above URL in your browser")
    print("[STOP] Press Ctrl+C to stop the server")
    print("=" * 60)
    
    app.run(debug=True, host='127.0.0.1', port=5000)