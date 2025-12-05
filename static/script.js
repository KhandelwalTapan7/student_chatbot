// DOM Elements
const userInput = document.getElementById('userInput');
const sendBtn = document.getElementById('sendBtn');
const messagesDiv = document.getElementById('messages');
const chatCountSpan = document.getElementById('chatCount');

// Initialize chat count
updateChatCount();

// Send message on Enter key
userInput.addEventListener('keypress', function(e) {
    if (e.key === 'Enter') {
        sendMessage();
    }
});

// Send message function
async function sendMessage() {
    const message = userInput.value.trim();
    
    if (!message) return;
    
    // Add user message to chat
    addMessage(message, 'user');
    userInput.value = '';
    
    // Show typing indicator
    const typingId = showTypingIndicator();
    
    try {
        // Send message to backend
        const response = await fetch('/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message: message })
        });
        
        const data = await response.json();
        
        // Remove typing indicator
        removeTypingIndicator(typingId);
        
        if (data.response) {
            // Add bot response with delay for natural feel
            setTimeout(() => {
                addMessage(data.response, 'bot', {
                    intent: data.intent,
                    confidence: data.confidence,
                    timestamp: data.timestamp
                });
                updateChatCount();
            }, 300);
        } else if (data.error) {
            addMessage("Sorry, something went wrong. Please try again.", 'bot');
        }
        
    } catch (error) {
        console.error('Error:', error);
        removeTypingIndicator(typingId);
        addMessage("Network error. Please check your connection.", 'bot');
    }
}

// Quick question buttons
function sendQuickQuestion(button) {
    const question = button.textContent;
    userInput.value = question;
    sendMessage();
}

// Add message to chat
function addMessage(text, sender, meta = {}) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}`;
    
    const avatarIcon = sender === 'bot' ? 'fas fa-robot' : 'fas fa-user';
    
    let metaHTML = '';
    if (meta.intent && sender === 'bot') {
        metaHTML = `
            <div class="meta">
                ${meta.timestamp || getCurrentTime()}
                <span style="margin-left: 10px; color: #4f46e5;">
                    <i class="fas fa-brain"></i> ${meta.intent} (${meta.confidence || '0.0'})
                </span>
            </div>
        `;
    } else {
        metaHTML = `<div class="meta">${meta.timestamp || getCurrentTime()}</div>`;
    }
    
    messageDiv.innerHTML = `
        <div class="avatar">
            <i class="${avatarIcon}"></i>
        </div>
        <div class="content">
            <div class="text">${text}</div>
            ${metaHTML}
        </div>
    `;
    
    messagesDiv.appendChild(messageDiv);
    scrollToBottom();
}

// Show typing indicator
function showTypingIndicator() {
    const typingDiv = document.createElement('div');
    typingDiv.className = 'message bot';
    typingDiv.id = 'typingIndicator';
    
    typingDiv.innerHTML = `
        <div class="avatar">
            <i class="fas fa-robot"></i>
        </div>
        <div class="content">
            <div class="text typing">
                <span></span><span></span><span></span>
            </div>
        </div>
    `;
    
    messagesDiv.appendChild(typingDiv);
    scrollToBottom();
    return 'typingIndicator';
}

// Remove typing indicator
function removeTypingIndicator(id) {
    const indicator = document.getElementById(id);
    if (indicator) {
        indicator.remove();
    }
}

// Scroll to bottom of chat
function scrollToBottom() {
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

// Get current time
function getCurrentTime() {
    const now = new Date();
    return now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

// Update chat count
async function updateChatCount() {
    try {
        const response = await fetch('/stats');
        const data = await response.json();
        if (data.total_chats !== undefined) {
            chatCountSpan.textContent = data.total_chats;
        }
    } catch (error) {
        console.error('Error fetching stats:', error);
    }
}

// Voice input (basic implementation)
let isListening = false;
const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
let recognition = null;

if (SpeechRecognition) {
    recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.lang = 'en-US';
    
    recognition.onresult = function(event) {
        const transcript = event.results[0][0].transcript;
        userInput.value = transcript;
        sendMessage();
    };
    
    recognition.onerror = function(event) {
        console.error('Speech recognition error:', event.error);
        addMessage("Voice input failed. Please type your message.", 'bot');
    };
}

function toggleVoice() {
    const micBtn = document.getElementById('micBtn');
    
    if (!recognition) {
        addMessage("Voice recognition not supported in your browser.", 'bot');
        return;
    }
    
    if (!isListening) {
        recognition.start();
        micBtn.innerHTML = '<i class="fas fa-microphone-slash"></i>';
        micBtn.style.background = '#ef4444';
        micBtn.style.color = 'white';
        isListening = true;
    } else {
        recognition.stop();
        micBtn.innerHTML = '<i class="fas fa-microphone"></i>';
        micBtn.style.background = '#f1f5f9';
        micBtn.style.color = '#64748b';
        isListening = false;
    }
}

// Auto-focus input
window.onload = function() {
    userInput.focus();
    updateChatCount();
};