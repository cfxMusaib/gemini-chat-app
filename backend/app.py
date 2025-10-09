import os
import json
from flask import Flask, request, jsonify, session
from flask_socketio import SocketIO, emit
from flask_cors import CORS
import google.generativeai as genai
import time
import hashlib
import secrets
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', secrets.token_hex(32))
app.config['SESSION_COOKIE_SECURE'] = True  # Required for HTTPS (ngrok)
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'None'  # Required for cross-origin with credentials

# Enable CORS for all routes with credentials support (permissive for development)
allowed_origins = [
    "http://localhost:5500", 
    "http://127.0.0.1:5500"
]
CORS(app, origins=allowed_origins, supports_credentials=True)

socketio = SocketIO(app, cors_allowed_origins=allowed_origins)

# Simple in-memory user database (replace with real database in production)
# Get admin credentials from environment variables
ADMIN_USERNAME = os.getenv('ADMIN_USERNAME', 'admin')
ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD', 'admin123')

users_db = {
    ADMIN_USERNAME: {
        'password': hashlib.sha256(ADMIN_PASSWORD.encode()).hexdigest(),
        'name': 'Administrator'
    }
}

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(username, password):
    if username in users_db:
        return users_db[username]['password'] == hash_password(password)
    return False

def is_authenticated():
    return 'user_id' in session

def require_auth(f):
    def decorated_function(*args, **kwargs):
        if not is_authenticated():
            return jsonify({"error": "Authentication required"}), 401
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

# Configure Gemini API
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-2.5-flash')
else:
    print("Warning: GEMINI_API_KEY not found in environment variables")
    model = None

@app.route('/')
def index():
    return jsonify({"message": "Gemini Chat App Backend", "status": "running"})

@app.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        username = data.get('username', '')
        password = data.get('password', '')
        
        if not username or not password:
            return jsonify({"error": "Username and password required"}), 400
        
        if verify_password(username, password):
            session['user_id'] = username
            session['user_name'] = users_db[username]['name']
            return jsonify({
                "message": "Login successful",
                "user": {
                    "username": username,
                    "name": users_db[username]['name']
                }
            })
        else:
            return jsonify({"error": "Invalid credentials"}), 401
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({"message": "Logged out successfully"})

@app.route('/auth/status', methods=['GET'])
def auth_status():
    if is_authenticated():
        return jsonify({
            "authenticated": True,
            "user": {
                "username": session['user_id'],
                "name": session.get('user_name', '')
            }
        })
    else:
        return jsonify({"authenticated": False})

@app.route('/submitChatData', methods=['POST'])
@require_auth
def submit_chat_data():
    try:
        data = request.get_json()
        query = data.get('query', '')
        client_id = data.get('client_id', 'default')  # Optional client ID
        
        if not query:
            return jsonify({"error": "No query provided"}), 400
        
        if not model:
            return jsonify({"error": "Gemini API not configured"}), 500
        
        # Process the query with Gemini directly (no threading)
        try:
            print("Query: ", query)
            response = model.generate_content(query)
            print("Response: ", response.text)
            # Emit the response via WebSocket
            print("Emitting cfx-genai event with response")
            socketio.emit('cfx-genai', {
                'response': response.text,
                'query': query,
                'client_id': client_id
            })
        except Exception as e:
            print("Error: ", e)
            print("Emitting cfx-genai event with error")
            socketio.emit('cfx-genai', {
                'error': str(e),
                'query': query,
                'client_id': client_id
            })
        
        return jsonify({"message": "Query submitted successfully"})
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@socketio.on('connect')
def handle_connect():
    from flask import request
    print("Socket request cookies:", request.cookies)
    print("Flask session data:", dict(session))
    # WebSocket connections can access cookies with withCredentials: true
    # Check if user is authenticated via session cookie
    # emit('cfx-genai', {'response': 'Connected to gemini chat server websocket'})
    if is_authenticated():
        print(f'Authenticated user connected: {session.get("user_id")}')
        emit('cfx-genai', {'response': 'Connected to gemini chat server websocket'})
    else:
        print('Unauthenticated user connected')
        emit('cfx-genai', {'response': 'Please login to use chat'})

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5001)
