import os
import json
from flask import Flask, request, jsonify
from flask_socketio import SocketIO, emit
from flask_cors import CORS
import google.generativeai as genai
import time
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'

# Enable CORS for all routes
CORS(app, origins=["http://127.0.0.1:5500", "http://localhost:5500", "http://127.0.0.1:*", "http://localhost:*"])

socketio = SocketIO(app, cors_allowed_origins="*")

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

@app.route('/submitChatData', methods=['POST'])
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
    print('Client connected')
    emit('cfx-genai', {'response': 'Connected to gemini chat server'})

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5001)
