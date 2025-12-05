from chatbot_model import chatbot
from database import initialize_sample_data

if __name__ == '__main__':
    print("Initializing chatbot training...")
    
    # Initialize sample data
    print("Setting up database with sample data...")
    initialize_sample_data()
    
    # Train the model
    print("Training NLP model...")
    chatbot.train_model()
    
    # Test the model
    print("\nTesting the model:")
    test_queries = [
        "What is my attendance?",
        "When are exams?",
        "Hello there!",
        "Library timings?",
        "How to pay fees?"
    ]
    
    for query in test_queries:
        intent, confidence = chatbot.predict_intent(query)
        response = chatbot.get_response(intent)
        print(f"\nQuery: {query}")
        print(f"Intent: {intent} (Confidence: {confidence:.2f})")
        print(f"Response: {response}")
    
    print("\n✅ Chatbot training completed successfully!")
    