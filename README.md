# Gemini Chat App

A simple chat application with Flask backend, Vue.js frontend, and Gemini AI integration.

## Project Structure

- `backend/` - Flask server with WebSocket support and Gemini integration
- `frontend/` - Simple HTML file with Vue.js integration
- `vue-chat-app-lib/` - Vue chat library built with Vite

## Setup Instructions

### 1. Backend Setup

```bash
cd backend
pip install -r requirements.txt
```

Create a `.env` file in the backend directory:
```
GEMINI_API_KEY=your_actual_gemini_api_key_here
```

Run the backend:
```bash
python app.py
```

The backend will run on http://localhost:5001

### 2. Vue Library Setup

```bash
cd vue-chat-app-lib
npm install
npm run build
```

### 3. Frontend Setup

Simply open `frontend/index.html` in your browser or serve it with a local server.

## How it Works

1. User types a message in the frontend
2. Frontend sends the message to `/submitChatData` endpoint
3. Backend processes the message with Gemini AI
4. Backend emits the response via WebSocket with event name `cfx-genai`
5. Frontend receives the response and displays it in the chat

## Environment Variables

You need to set up your environment variables in the backend `.env` file:

```
GEMINI_API_KEY=your_actual_gemini_api_key_here
SECRET_KEY=your_secret_key_for_sessions
ADMIN_USERNAME=your_admin_username
ADMIN_PASSWORD=your_admin_password
```
