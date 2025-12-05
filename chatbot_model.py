# chatbot_model.py - SIMPLE WORKING VERSION
import json
import random
import os
import joblib
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

class SimpleChatbot:
    def __init__(self):
        self.model = None
        self.responses = {}
        self.intents = None
        
    def load_intents(self, file_path='data/intents.json'):
        """Load training data"""
        with open(file_path, 'r', encoding='utf-8') as f:
            self.intents = json.load(f)
        
        patterns = []
        tags = []
        self.responses = {}
        
        for intent in self.intents['intents']:
            tag = intent['tag']
            self.responses[tag] = intent['responses']
            
            for pattern in intent['patterns']:
                patterns.append(pattern)
                tags.append(tag)
        
        return patterns, tags
    
    def preprocess_text(self, text):
        """Simple text preprocessing"""
        text = text.lower()
        text = re.sub(r'[^\w\s]', '', text)
        return text
    
    def train_model(self):
        """Train the model"""
        print("Training chatbot model...")
        
        # Load data
        patterns, tags = self.load_intents()
        
        # Preprocess
        processed_patterns = [self.preprocess_text(p) for p in patterns]
        
        # Create and train model
        self.model = Pipeline([
            ('tfidf', TfidfVectorizer(max_features=1000)),
            ('clf', MultinomialNB())
        ])
        
        self.model.fit(processed_patterns, tags)
        
        # Save model
        os.makedirs('models', exist_ok=True)
        joblib.dump(self.model, 'models/chatbot_model.pkl')
        joblib.dump(self.responses, 'models/responses.pkl')
        
        print(f"✅ Model trained with {len(set(tags))} intents")
        return True
    
    def load_model(self):
        """Load trained model"""
        if os.path.exists('models/chatbot_model.pkl'):
            self.model = joblib.load('models/chatbot_model.pkl')
            self.responses = joblib.load('models/responses.pkl')
            
            # Also load intents for reference
            self.load_intents()
            
            print("✅ Model loaded successfully")
            return True
        return False
    
    def predict_intent(self, text):
        """Predict intent from text"""
        if not self.model:
            if not self.load_model():
                print("⚠️  No model found, training new one...")
                self.train_model()
        
        # Preprocess and predict
        processed_text = self.preprocess_text(text)
        
        try:
            intent = self.model.predict([processed_text])[0]
            proba = self.model.predict_proba([processed_text])[0]
            
            # Get confidence score
            idx = list(self.model.classes_).index(intent)
            confidence = proba[idx]
            
            return intent, float(confidence)
        except Exception as e:
            print(f"Prediction error: {e}")
            return "unknown", 0.0
    
    def get_response(self, intent, user_text=""):
        """Get response for intent"""
        if intent in self.responses:
            return random.choice(self.responses[intent])
        
        # Fallback based on keywords
        text_lower = user_text.lower()
        
        if any(word in text_lower for word in ['attendance', 'present', 'absent']):
            return "Your attendance is 85% for this semester."
        elif any(word in text_lower for word in ['exam', 'test', 'midterm', 'final']):
            return "Exams are scheduled from October 15th to 20th."
        elif any(word in text_lower for word in ['fee', 'payment', 'tuition']):
            return "Semester fee: ₹45,000. Last date: 30th November."
        elif any(word in text_lower for word in ['class', 'timetable', 'schedule', 'today']):
            return "Today's classes: 9 AM - AI Lab, 11 AM - Data Structures, 2 PM - Mathematics."
        elif any(word in text_lower for word in ['faculty', 'teacher', 'professor']):
            return "AI Professor: Dr. Sharma, ML Professor: Dr. Verma."
        elif any(word in text_lower for word in ['hello', 'hi', 'hey']):
            return "Hello! I'm your Student Assistant. How can I help you?"
        elif any(word in text_lower for word in ['thank', 'thanks']):
            return "You're welcome!"
        elif any(word in text_lower for word in ['bye', 'goodbye']):
            return "Goodbye! Have a great day!"
        else:
            return "I can help with attendance, exams, fees, timetable, courses, and faculty information. What would you like to know?"

# Create global instance
chatbot = SimpleChatbot()