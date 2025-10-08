# Backend Setup

## Environment Variables

Create a `.env` file in the backend directory with:
```
GEMINI_API_KEY=your_actual_gemini_api_key_here
SECRET_KEY=your_secret_key_for_sessions
ADMIN_USERNAME=your_admin_username
ADMIN_PASSWORD=your_admin_password
```

**Note:** If you don't set these environment variables, the system will use these defaults:
- `ADMIN_USERNAME=admin`
- `ADMIN_PASSWORD=admin123`

## Installation

```bash
cd backend
pip install -r requirements.txt
```

## Running

```bash
python app.py
```

The server will run on http://localhost:5000
