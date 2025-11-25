from flask import Flask, request, jsonify, render_template, redirect
from flask_cors import CORS
import datetime
import jwt as pyjwt
import hashlib 
import json
import uuid
import os
from typing import Dict, Optional
import logging

# Import our enhanced retriever
from retriever import retriever

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---------- Flask App ----------
app = Flask(__name__)
app.secret_key = "yxa_super_secret_key_2025_change_in_production"  # CHANGE THIS!
CORS(app, supports_credentials=True)  # Enable CORS with credentials

# JWT Settings
JWT_SECRET = "yxa_jwt_secret_2025_ultra_secure_change_this_too"
JWT_ALGORITHM = "HS256"
JWT_EXP_DELTA_SECONDS = 86400  # 24 hours

# File-based storage
DATA_DIR = "data"
SESSION_FILE = os.path.join(DATA_DIR, "sessions.json")
LOGS_FILE = os.path.join(DATA_DIR, "chat_logs.json")
FAQS_FILE = os.path.join(DATA_DIR, "faqs.json")
FLAGGED_FILE = os.path.join(DATA_DIR, "flagged_messages.json")
KNOWLEDGE_GAPS_FILE = os.path.join(DATA_DIR, "knowledge_gaps.json")

# Create data directory if it doesn't exist
os.makedirs(DATA_DIR, exist_ok=True)

# In-memory storage
user_sessions: Dict[str, Dict] = {}
faqs_list: list = []
flagged_messages: list = []

# Admin credentials
ADMIN_CREDENTIALS = {
    "username": "admin",
    "password": "admin"
}

# ==================== JWT AUTHENTICATION HELPERS ====================
def create_jwt_token(user_data: Dict) -> str:
    """Create JWT token for admin authentication"""
    payload = {
        "user_id": user_data["username"],
        "role": "admin",
        "exp": datetime.datetime.utcnow() + datetime.timedelta(seconds=JWT_EXP_DELTA_SECONDS),
        "iat": datetime.datetime.utcnow()
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def verify_jwt_token(token: str) -> Optional[Dict]:
    """Verify JWT token"""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def require_auth():
    """Enhanced authentication check with JWT"""
    token = request.cookies.get('admin_token') or request.headers.get('Authorization', '').replace('Bearer ', '')
    if not token:
        return False, {"error": "Token missing"}, 401
    payload = verify_jwt_token(token)
    if not payload:
        return False, {"error": "Invalid or expired token"}, 401
    return True, payload, 200

# ==================== ADMIN LOGIN PAGES ====================
@app.route('/admin/login', methods=['GET'])
def admin_login_page():
    """Serve admin login page"""
    return render_template('admin_login.html')

@app.route('/admin/api/login', methods=['POST'])
def admin_api_login():
    """JWT-based admin authentication"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400

        username = data.get('username')
        password = data.get('password')

        if (username == ADMIN_CREDENTIALS['username'] and 
            password == ADMIN_CREDENTIALS['password']):
            
            token = create_jwt_token({"username": username})
            response = jsonify({
                "status": "success",
                "message": "Login successful",
                "token": token
            })
            # Set secure HTTP-only cookie
            response.set_cookie(
                'admin_token', 
                token,
                httponly=True,
                secure=False,  # Set True in production with HTTPS
                samesite='Lax',
                max_age=JWT_EXP_DELTA_SECONDS
            )
            return response, 200
        else:
            return jsonify({"error": "Invalid credentials"}), 401
            
    except Exception as e:
        logger.error(f"❌ Admin login error: {e}")
        return jsonify({"error": "Login failed"}), 500

@app.route('/admin/logout')
def admin_logout():
    """Admin logout endpoint"""
    response = redirect('/admin/login')
    response.set_cookie('admin_token', '', expires=0)
    return response

# ==================== FILE-BASED STORAGE ====================
def load_from_file(filename: str, default=[]):
    """Load data from JSON file"""
    try:
        if os.path.exists(filename):
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        logger.error(f"❌ Error loading {filename}: {e}")
    return default

def save_to_file(filename: str, data):
    """Save data to JSON file"""
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"❌ Error saving {filename}: {e}")

def load_all_data():
    """Load all data from files"""
    global user_sessions, faqs_list, flagged_messages
    user_sessions = load_from_file(SESSION_FILE, {})
    faqs_list = load_from_file(FAQS_FILE, [])
    flagged_messages = load_from_file(FLAGGED_FILE, [])

def save_sessions():
    """Save sessions to file"""
    save_to_file(SESSION_FILE, user_sessions)

def save_faqs():
    """Save FAQs to file"""
    save_to_file(FAQS_FILE, faqs_list)

def save_flagged():
    """Save flagged messages to file"""
    save_to_file(FLAGGED_FILE, flagged_messages)

# Load data on startup
load_all_data()
logger.info("✅ File-based storage initialized")

# ==================== SESSION MANAGEMENT ====================
def get_or_create_session(session_id: str) -> Dict:
    """Get existing session or create new one"""
    if session_id not in user_sessions:
        user_sessions[session_id] = {
            "session_id": session_id,
            "history": [],
            "message_count": 0,
            "has_greeted": False,
            "used_responses": {},
            "created_at": datetime.datetime.now().isoformat(),
            "last_activity": datetime.datetime.now().isoformat()
        }
        save_sessions()
        logger.info(f"🆕 New session created: {session_id}")
    else:
        user_sessions[session_id]["last_activity"] = datetime.datetime.now().isoformat()
    
    return user_sessions[session_id]

def update_session(session_id: str, session_data: Dict):
    """Update session data and save to file"""
    user_sessions[session_id] = session_data
    save_sessions()

# ==================== LOGGING ====================
def log_interaction(user_message: str, bot_reply: str, score: float, source: str, session_id: str):
    """Log chat interactions to file"""
    entry = {
        "timestamp": datetime.datetime.now().isoformat(),
        "user_message": user_message,
        "bot_reply": bot_reply,
        "score": score,
        "source": source,
        "session_id": session_id
    }
    try:
        with open(LOGS_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        logger.info(f"📝 Logged interaction: {session_id}")
    except Exception as e:
        logger.error(f"❌ Logging error: {e}")

# ==================== CHAT ENDPOINT ====================
@app.route('/chat', methods=['POST', 'OPTIONS'])
def chat():
    if request.method == 'OPTIONS':
        return '', 200
        
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Invalid JSON"}), 400
        
        client_ip = request.remote_addr or "unknown"
        session_id = data.get('session_id') or f"{client_ip}_{str(uuid.uuid4())[:8]}"
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({"error": "Message cannot be empty"}), 400

        # Get or create session
        session = get_or_create_session(session_id)
        
        # Handle greeting
        if not session["has_greeted"]:
            session["has_greeted"] = True
            session["message_count"] = 1
            
            greetings = [
                "Hello! I'm YXA, your campus assistant! Ask me about classes, library, or cafeteria! 🎓",
                "Hi there! I'm here to help with campus life. What would you like to know? 😊",
                "Hey! Welcome! I can tell you about class schedules, library hours, campus history and more!"
            ]
            bot_greeting = retriever.pick_non_repeating_response(session, "greetings", greetings)
            
            session["history"].append({"role": "assistant", "content": bot_greeting})
            update_session(session_id, session)
            
            return jsonify({
                "answer": bot_greeting, 
                "session_id": session_id, 
                "confidence": 1.0, 
                "source": "local"
            })

        # Process the message with ENHANCED retriever
        session["message_count"] += 1
        session_history = session.get("history", [])
        session_history.append({"role": "user", "content": user_message})

        # 🆕 UPDATED: Use enhanced process_message with user_id for conversation memory
        response_data = retriever.process_message(
            user_message=user_message, 
            session=session,
            user_id=session_id  # 🆕 CRITICAL: Enables conversation memory
        )
        
        # Update session
        session_history.append({"role": "assistant", "content": response_data["answer"]})
        session["history"] = session_history
        update_session(session_id, session)
        
        # Log interaction
        log_interaction(user_message, response_data["answer"], response_data["confidence"], 
                       response_data["source"], session_id)

        return jsonify({
            "answer": response_data["answer"],
            "session_id": session_id,
            "confidence": response_data["confidence"],
            "source": response_data["source"]
        })

    except Exception as e:
        logger.error(f"❌ Chat endpoint error: {e}")
        return jsonify({"error": "Chat service temporarily unavailable"}), 500

# ==================== SYSTEM ENDPOINTS ====================
@app.route('/system/status', methods=['GET'])
def system_status():
    """Get detailed system performance metrics"""
    try:
        status = retriever.get_system_status()
        return jsonify({
            "status": "success",
            "data": status,
            "timestamp": datetime.datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"❌ System status error: {e}")
        return jsonify({"error": "Failed to get system status"}), 500

# ==================== PROTECTED ADMIN API ENDPOINTS (JWT) ====================

@app.route('/admin/api/system/stats', methods=['GET'])
def admin_system_stats():
    """Admin system statistics"""
    try:
        auth, result, code = require_auth()
        if not auth:
            return jsonify(result), code
            
        status = retriever.get_system_status()
        
        return jsonify({
            "total_queries": status.get("total_queries", 0),
            "avg_response_time": str(status.get("avg_response_time", "0s")).replace("s", "000"),
            "fallback_rate": float(str(status.get("fallback_rate", "0%")).strip("%")),
            "active_users": status.get("active_users", 0),
            "keyword_match_rate": status.get("keyword_match_rate", "0%"),
            "semantic_match_rate": status.get("semantic_match_rate", "0%"),
            "small_talk_count": status.get("small_talk_count", 0)
        })
    except Exception as e:
        logger.error(f"❌ Admin system stats error: {e}")
        return jsonify({"error": "Failed to get system stats"}), 500

@app.route('/admin/api/knowledge-gaps', methods=['GET'])
def admin_knowledge_gaps():
    """Get knowledge gaps for admin panel"""
    try:
        auth, result, code = require_auth()
        if not auth:
            return jsonify(result), code
            
        gaps = load_from_file("knowledge_gaps.json", [])
        # Sort by frequency
        gaps_sorted = sorted(gaps, key=lambda x: x.get("frequency", 0), reverse=True)
        return jsonify({"gaps": gaps_sorted})
    except Exception as e:
        logger.error(f"❌ Admin knowledge gaps error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/admin/api/clear-cache', methods=['POST'])
def admin_clear_cache():
    """Clear cache for admin panel"""
    try:
        auth, result, code = require_auth()
        if not auth:
            return jsonify(result), code
            
        retriever.clear_embedding_cache()
        return jsonify({"status": "success", "message": "Embedding cache cleared and reloaded"})
    except Exception as e:
        logger.error(f"❌ Admin clear cache error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/admin/api/update-knowledge', methods=['POST'])
def admin_update_knowledge():
    """Update knowledge base for admin panel"""
    try:
        auth, result, code = require_auth()
        if not auth:
            return jsonify(result), code
            
        retriever.clear_embedding_cache()
        return jsonify({"status": "success", "message": "Knowledge base reloaded"})
    except Exception as e:
        logger.error(f"❌ Admin update knowledge error: {e}")
        return jsonify({"error": str(e)}), 500

# ==================== EXISTING ADMIN ENDPOINTS (updated with JWT auth) ====================
@app.route('/admin/dashboard', methods=['GET'])
def admin_dashboard():
    """Get admin dashboard data"""
    try:
        auth, result, code = require_auth()
        if not auth:
            return jsonify(result), code
            
        # System statistics
        total_sessions = len(user_sessions)
        active_sessions = len([s for s in user_sessions.values() 
                             if (datetime.datetime.now() - datetime.datetime.fromisoformat(s['last_activity'])).seconds < 3600])
        
        # Recent logs (last 50)
        try:
            with open(LOGS_FILE, 'r', encoding='utf-8') as f:
                lines = f.readlines()[-50:]
                recent_logs = [json.loads(line) for line in lines if line.strip()]
        except:
            recent_logs = []
            
        return jsonify({
            "status": "success",
            "data": {
                "system_metrics": retriever.get_system_status(),
                "sessions": {
                    "total": total_sessions,
                    "active": active_sessions
                },
                "knowledge_base": {
                    "qa_pairs": len(retriever.campus_qa),
                    "faqs": len(faqs_list)
                },
                "recent_activity": recent_logs[-10:]  # Last 10 interactions
            }
        })
        
    except Exception as e:
        logger.error(f"❌ Admin dashboard error: {e}")
        return jsonify({"error": "Failed to load dashboard"}), 500

@app.route('/admin/sessions', methods=['GET'])
def get_sessions():
    """Get all user sessions (admin only)"""
    try:
        auth, result, code = require_auth()
        if not auth:
            return jsonify(result), code
            
        return jsonify({
            "status": "success",
            "sessions": user_sessions,
            "count": len(user_sessions)
        })
    except Exception as e:
        logger.error(f"❌ Get sessions error: {e}")
        return jsonify({"error": "Failed to get sessions"}), 500

@app.route('/admin/faqs', methods=['GET', 'POST'])
def manage_faqs():
    """Manage FAQs (admin only)"""
    try:
        auth, result, code = require_auth()
        if not auth:
            return jsonify(result), code
            
        if request.method == 'GET':
            return jsonify({
                "status": "success",
                "faqs": faqs_list
            })
            
        elif request.method == 'POST':
            data = request.get_json()
            if not data or 'question' not in data or 'answer' not in data:
                return jsonify({"error": "Question and answer required"}), 400
                
            new_faq = {
                "id": str(uuid.uuid4()),
                "question": data['question'],
                "answer": data['answer'],
                "category": data.get('category', 'general'),
                "created_at": datetime.datetime.now().isoformat()
            }
            
            faqs_list.append(new_faq)
            save_faqs()
            
            return jsonify({
                "status": "success",
                "message": "FAQ added successfully",
                "faq": new_faq
            })
            
    except Exception as e:
        logger.error(f"❌ FAQs management error: {e}")
        return jsonify({"error": "FAQ operation failed"}), 500

@app.route('/admin/flagged', methods=['GET'])
def get_flagged_messages():
    """Get flagged messages (admin only)"""
    try:
        auth, result, code = require_auth()
        if not auth:
            return jsonify(result), code
            
        return jsonify({
            "status": "success",
            "flagged_messages": flagged_messages
        })
    except Exception as e:
        logger.error(f"❌ Get flagged messages error: {e}")
        return jsonify({"error": "Failed to get flagged messages"}), 500

@app.route('/admin/logs', methods=['GET'])
def get_logs():
    """Get chat logs (admin only)"""
    try:
        auth, result, code = require_auth()
        if not auth:
            return jsonify(result), code
            
        limit = request.args.get('limit', 100, type=int)
        
        try:
            with open(LOGS_FILE, 'r', encoding='utf-8') as f:
                lines = f.readlines()[-limit:]
                logs = [json.loads(line) for line in lines if line.strip()]
        except FileNotFoundError:
            logs = []
            
        return jsonify({
            "status": "success",
            "logs": logs,
            "count": len(logs)
        })
    except Exception as e:
        logger.error(f"❌ Get logs error: {e}")
        return jsonify({"error": "Failed to get logs"}), 500

# ==================== BASIC ENDPOINTS ====================
@app.route('/status', methods=['GET'])
def status():
    """Basic system status"""
    return jsonify({
        "status": "✅ Running",
        "storage": "📁 File-based (No MongoDB)",
        "knowledge_items": len(retriever.campus_qa),
        "active_sessions": len(user_sessions),
        "system_health": retriever.get_system_status(),
        "timestamp": datetime.datetime.now().isoformat()
    })

@app.route('/faqs', methods=['GET'])
def get_public_faqs():
    """Get public FAQs"""
    return jsonify({
        "status": "success",
        "faqs": faqs_list
    })

@app.route('/flag-message', methods=['POST'])
def flag_message():
    """Flag inappropriate messages"""
    try:
        data = request.get_json()
        if not data or 'message' not in data or 'reason' not in data:
            return jsonify({"error": "Message and reason required"}), 400
            
        flagged_message = {
            "id": str(uuid.uuid4()),
            "message": data['message'],
            "reason": data['reason'],
            "session_id": data.get('session_id', 'unknown'),
            "timestamp": datetime.datetime.now().isoformat()
        }
        
        flagged_messages.append(flagged_message)
        save_flagged()
        
        return jsonify({
            "status": "success",
            "message": "Message flagged successfully"
        })
    except Exception as e:
        logger.error(f"❌ Flag message error: {e}")
        return jsonify({"error": "Failed to flag message"}), 500

# ==================== FRONTEND SERVING ====================
@app.route('/', methods=['GET'])
def home():
    """Serve the main chat interface"""
    return render_template('index.html')

@app.route('/admin', methods=['GET'])
def admin_panel():
    """Serve the admin panel (protected)"""
    token = request.cookies.get('admin_token')
    if not token or not verify_jwt_token(token):
        return redirect('/admin/login')
    return render_template('admin.html')

# ==================== ERROR HANDLERS ====================
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

# ==================== STARTUP ====================
if __name__ == '__main__':
    print("🚀 Starting YXA Campus Chatbot Backend...")
    print("📡 Server will run on: http://127.0.0.1:8000")
    print("💾 Using file-based storage (No MongoDB required)")
    print("📁 Data will be saved in './data/' folder")
    print("🔗 Your HTML frontend can connect to this backend")
    print("🎯 UI will be served from templates/index.html")
    print("🛠️  Admin panel: http://127.0.0.1:8000/admin")
    print("🔐 Admin login: http://127.0.0.1:8000/admin/login")
    print("📊 System status: http://127.0.0.1:8000/system/status")
    print("\n🎉 ENHANCED FEATURES ACTIVATED:")
    print("   ✅ JWT Authentication")
    print("   ✅ Conversation Memory & Follow-ups")
    print("   ✅ Performance Monitoring")
    print("   ✅ Knowledge Gap Detection")
    print("   ✅ Memory Leak Prevention")
    print("   ✅ Announcements System")
    print("   ✅ Context-Aware Responses")
    print("\n🔐 ADMIN PANEL ENDPOINTS:")
    print("   ✅ /admin/api/system/stats")
    print("   ✅ /admin/api/knowledge-gaps") 
    print("   ✅ /admin/api/clear-cache")
    print("   ✅ /admin/api/update-knowledge")
    print("   ✅ /admin/api/login (JWT)")
    print("   ✅ /admin/logout")
    
    app.run(host='0.0.0.0', port=8000, debug=True)