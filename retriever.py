import datetime
import os
import json
import random
import re
import time
import gc
from typing import List, Dict, Optional, Tuple
from sentence_transformers import SentenceTransformer, util
import nltk
import hashlib

try:
    nltk.download('wordnet', quiet=True)
    nltk.download('omw-1.4', quiet=True)
    WORDNET_AVAILABLE = False
except Exception:
    WORDNET_AVAILABLE = False

class ResponseTemplates:
    """Enhanced templates for consistent, professional responses"""
    SCHEDULE_TEMPLATE = "⏰ {facility}: {hours}"
    CONTACT_TEMPLATE = "📞 {department}: {contact_info}"
    LOCATION_TEMPLATE = "📍 {place} is located at {location}"
    GENERAL_TEMPLATE = "📚 {information}"
    FACULTY_TEMPLATE = "👨‍🏫 {faculty_member} is located at {location}"
    
    @classmethod
    def format_schedule(cls, facility: str, hours: str) -> str:
        return cls.SCHEDULE_TEMPLATE.format(facility=facility, hours=hours)
    
    @classmethod
    def format_general(cls, information: str) -> str:
        return cls.GENERAL_TEMPLATE.format(information=information)
    
    @classmethod
    def format_faculty_location(cls, faculty_member: str, location: str) -> str:
        return cls.FACULTY_TEMPLATE.format(faculty_member=faculty_member, location=location)

class SimpleRetriever:
    def __init__(self):
        print("🚀 Initializing YXA Retriever v2.0 (FIXED & UPGRADED)...")
        print("📥 Loading SentenceTransformer model...")
        self.model = SentenceTransformer('paraphrase-MiniLM-L6-v2')
        print("✅ Model ready.")
        
        # Enhanced conversation memory with topic tracking
        self.conversation_memory = {}
        self.context_window = 5
        self.topic_tracking = {}
        
        # FIXED: Enhanced performance monitoring with detailed analytics
        self.performance_metrics = {
            "total_queries": 0,
            "response_times": [],
            "confidence_scores": [],
            "fallback_count": 0,
            "successful_matches": 0,
            "semantic_matches": 0,
            "keyword_matches": 0,
            "small_talk_count": 0
        }
        
        # FIXED: Enhanced announcements system with 2025-2026 updates
        self.announcements = {
            "urgent": [
                "📢 Enrollment for SY 2025-2026 is ongoing! Visit the Registrar until June 30."
            ],
            "general": [
                "🏫 Library extended hours during finals: 7 AM - 10 PM (May 20–30, 2025)",
                "🎓 Commencement Exercises: June 15, 2025 at PWC Gymnasium"
            ],
            "academic": [
                "📝 Midterm examinations will be held next week. Check your schedules!",
                "📚 New books have arrived at the library. Visit to explore!"
            ]
        }
        
        # FIXED: Enhanced Campus QA with better organization and coverage
        self.campus_qa = [
            {
                "category": "faculty_locations",
                "keywords": ["sir jimmy paccial", "jimmy paccial", "paccial", "faculty jimmy"],
                "answers": [ResponseTemplates.format_faculty_location("Sir Jimmy Paccial", "Faculty 2 FCB Building")]
            },
            {
                "category": "faculty_locations",
                "keywords": ["sir jhune polangcos", "jhune polangcos", "polangcos", "faculty jhune"],
                "answers": [ResponseTemplates.format_faculty_location("Sir Jhune Polangcos", "Faculty 2 FCB Building")]
            },
            {
                "category": "faculty_locations",
                "keywords": ["sir rico sabijon", "rico sabijon", "sabijon", "faculty rico"],
                "answers": [ResponseTemplates.format_faculty_location("Sir Rico Sabijon", "Faculty 2 FCB Building")]
            },
            {
                "category": "faculty_locations",
                "keywords": ["ma'am sara amplayo", "sara amplayo", "amplayo", "faculty sara"],
                "answers": [ResponseTemplates.format_faculty_location("Ma'am Sara Amplayo", "Faculty 2 FCB Building")]
            },
            {
                "category": "faculty_locations",
                "keywords": ["sir chuck cuares", "chuck cuares", "cuares", "faculty chuck"],
                "answers": [ResponseTemplates.format_faculty_location("Sir Chuck Cuares", "Faculty 2 FCB Building")]
            },
            {
                "category": "faculty_locations",
                "keywords": ["ma'am noeme mataflorida", "noeme mataflorida", "mataflorida", "faculty noeme"],
                "answers": [ResponseTemplates.format_faculty_location("Ma'am Noeme Mataflorida", "Faculty 2 FCB Building")]
            },
            {
                "category": "faculty_locations",
                "keywords": ["ma'am jenny tuvilla", "jenny tuvilla", "tuvilla", "faculty jenny"],
                "answers": [ResponseTemplates.format_faculty_location("Ma'am Jenny Tuvilla", "Faculty 2 FCB Building")]
            },
            {
                "category": "faculty_locations",
                "keywords": ["sir dave davis", "dave davis", "davis", "faculty dave"],
                "answers": [ResponseTemplates.format_faculty_location("Sir Dave Davis", "Faculty 2 FCB Building")]
            },
            {
                "category": "faculty_locations",
                "keywords": ["ma'am elizabeth fuentes", "elizabeth fuentes", "fuentes", "faculty elizabeth"],
                "answers": [ResponseTemplates.format_faculty_location("Ma'am Elizabeth Fuentes", "Faculty 2 FCB Building")]
            },
            {
                "category": "faculty_locations",
                "keywords": ["ma'am juliana tiamson", "juliana tiamson", "tiamson", "faculty juliana"],
                "answers": [ResponseTemplates.format_faculty_location("Ma'am Juliana Tiamson", "Faculty 2 FCB Building")]
            },
            {
                "category": "faculty_locations",
                "keywords": ["sir robert ocana", "robert ocana", "ocana", "faculty robert"],
                "answers": [ResponseTemplates.format_faculty_location("Sir Robert Ocana", "Faculty 2 FCB Building")]
            },
            {
                "category": "faculty_locations",
                "keywords": ["ma'am katherine antic", "katherine antic", "antic", "faculty katherine"],
                "answers": [ResponseTemplates.format_faculty_location("Ma'am Katherine Antic", "Faculty 2 FCB Building")]
            },
            {
                "category": "faculty_locations",
                "keywords": ["ma'am lizel pancho", "lizel pancho", "pancho", "faculty lizel"],
                "answers": [ResponseTemplates.format_faculty_location("Ma'am Lizel Pancho", "Faculty 2 FCB Building")]
            },
            {
                "category": "faculty_locations",
                "keywords": ["sir bon gilles", "bon gilles", "gilles", "faculty bon"],
                "answers": [ResponseTemplates.format_faculty_location("Sir Bon Gilles", "Faculty 2 FCB Building")]
            },
            {
                "category": "faculty_locations",
                "keywords": ["sir richel calambro", "richel calambro", "calambro", "faculty richel"],
                "answers": [ResponseTemplates.format_faculty_location("Sir Richel Calambro", "Faculty 2 FCB Building")]
            },
            {
                "category": "faculty_locations",
                "keywords": ["ma'am manelyn calonia", "manelyn calonia", "calonia", "faculty manelyn"],
                "answers": [ResponseTemplates.format_faculty_location("Ma'am Manelyn Calonia", "Faculty 2 FCB Building")]
            },
            {
                "category": "faculty_locations",
                "keywords": ["sir kerby de guzman", "kerby de guzman", "kerby", "guzman", "faculty kerby"],
                "answers": [ResponseTemplates.format_faculty_location("Sir Kerby De Guzman", "Faculty 2 FCB Building")]
            },
            {
                "category": "faculty_locations",
                "keywords": ["sir carl balagosa", "carl balagosa", "balagosa", "faculty carl"],
                "answers": [ResponseTemplates.format_faculty_location("Sir Carl Balagosa", "Faculty 2 FCB Building")]
            },
            {
                "category": "faculty_locations",
                "keywords": ["sir conrad francisco", "conrad francisco", "francisco", "faculty conrad"],
                "answers": [ResponseTemplates.format_faculty_location("Sir Conrad Francisco", "Faculty 2 FCB Building")]
            },
            {
                "category": "faculty_locations",
                "keywords": ["ma'am gilbeys decierdo", "gilbeys decierdo", "decierdo", "faculty gilbeys"],
                "answers": [ResponseTemplates.format_faculty_location("Ma'am Gilbeys Decierdo", "Faculty 2 FCB Building")]
            },
            {
                "category": "faculty_locations",
                "keywords": ["sir lloyd velasco", "lloyd velasco", "velasco", "faculty lloyd"],
                "answers": [ResponseTemplates.format_faculty_location("Sir Lloyd Velasco", "Faculty 2 FCB Building")]
            },
            {
                "category": "faculty_locations",
                "keywords": ["faculty location", "where is faculty", "faculty office", "teacher location", "professor location"],
                "answers": ["I can help you find faculty locations! Try asking about specific faculty members like 'Sir Jimmy Paccial' or 'Ma'am Sara Amplayo'."]
            },
            {
                "category": "schedules",
                "keywords": ["class start", "what time class", "school start", "classes begin", "what time will school start", "when does class start"],
                "answers": ["Classes start at 8:00 AM every weekday."]
            },
            {
                "category": "schedules",
                "keywords": ["class end", "dismissal", "what time class end", "classes finish"],
                "answers": ["Classes end at 5:00 PM every weekday."]
            },
            {
                "category": "schedules",
                "keywords": ["lunch", "lunch time", "lunch hour", "when lunch", "meal time"],
                "answers": [
                    ResponseTemplates.format_schedule("Lunch serving", "11:00 AM - 1:30 PM"),
                    "Lunch is served from 11:00 AM to 1:30 PM daily."
                ]
            },
            {
                "category": "activities",
                "keywords": ["flag ceremony", "flag raising", "morning ceremony", "national anthem time"],
                "answers": ["The flag ceremony starts at 7:30 AM every weekday."]
            },
            {
                "category": "financial",
                "keywords": ["tuition", "tuition fee", "how much tuition", "fees", "payment", "school fee", "cost"],
                "answers": [
                    "Tuition fees vary by program and year level. For exact amounts, please visit the Accounting Office or check the official PWC website.",
                    "We offer flexible payment plans and scholarships. Contact the Accounting Office for details."
                ]
            },
            {
                "category": "facilities",
                "keywords": ["library", "library hours", "library time", "library open", "library close", "library schedule", "borrow book", "study area"],
                "answers": [
                    ResponseTemplates.format_schedule("Library", "7:00 AM - 5:00 PM weekdays"),
                    "Library hours: 7 AM– 5 PM weekdays."
                ]
            },
            {
                "category": "facilities",
                "keywords": ["cafeteria", "canteen", "food", "snack", "eat", "drink"],
                "answers": ["Cafeteria is open from 7:30 AM to 6:00 PM."]
            },
            {
                "category": "history",
                "keywords": [
                    "history", "college history", "founder", "when founded", "established", 
                    "origin", "pwc history", "philippine women's college", 
                    "what is the history of pwc", "history of pwc", "pwc founded",
                    "when was pwc founded", "who founded pwc", "tell me about pwc history",
                    "pwc origin", "pwc establishment", "about pwc", "pwc background",
                    "may i know what is the history of pwc", "can you tell me about pwc history"
                ],
                "answers": [
                    "Philippine Women's College was founded in 1919 by Dean Conrado Benitez and Francisca Tirona Benitez. It started as the Philippine Women's School of Arts and Crafts and has grown into a respected educational institution.",
                    "PWC was established in 1919 by Conrado Benitez and Francisca Tirona Benitez. It began as a school focusing on arts and crafts for women and has evolved into a comprehensive educational institution."
                ]
            },
            {
                "category": "history",
                "keywords": [
                    "history in pwc davao", 
                    "origin", "pwc history", "philippine women's college", 
                    "when was pwc founded", "tell me about pwc history from davao",
                    "pwc origin from davao", "pwc establishment in davao", "about pwc in davao", "pwc background in davao",
                    "may i know what is the history of pwc from davao", "can you tell me about pwc history in davao"
                ],
                "answers": [
                    "PWC alumnae from Mindanao saw the need to spread and promote the educational objectives of their Alma Mater among the young people in the region. Their vision took a significant step forward when the PWU Board of Trustees approved the proposal to establish a Mindanao-based campus.",
                    "As a result, the Philippine Women's College of Davao (PWC) was founded and officially opened its doors to students in 1953, extending the institution's commitment to holistic and values-driven education beyond Luzon and into the southern Philippines."
                ]
            },
            {
                "category": "admissions",
                "keywords": [
                    "admission", "enrollment", "how to enroll", "requirements", "documents needed",
                    "application process", "how to apply", "entrance exam", "admission test",
                    "enrollment period", "how to register", "registration"
                ],
                "answers": [
                    "For admission requirements and enrollment process, you'll need: Form 138 (Report Card), Good Moral Certificate, Birth Certificate, and 2x2 ID pictures. The enrollment period typically starts in May for the upcoming school year.",
                    "Admission requirements include: High school report card, certificate of good moral character, PSA birth certificate, and recent photos. You can get the complete list from our Registrar's Office."
                ]
            },
            {
                "category": "policies",
                "keywords": [
                    "uniform", "dress code", "what to wear", "attire", "clothing",
                    "proper attire", "school uniform", "p.e. uniform", "friday wear",
                    "civilian", "clothes", "dress"
                ],
                "answers": [
                    "School uniform is required Monday-Thursday. P.E. uniform is worn during Physical Education days. Friday is civilian day with proper attire. Specific uniform guidelines are in the student handbook.",
                    "We have prescribed uniforms for regular days and P.E. days. Fridays allow civilian attire following the dress code. Complete uniform policy is available at the Student Affairs Office."
                ]
            },
            {
                "category": "about",
                "keywords": ["mission", "vision", "purpose", "goal", "why exist"],
                "answers": ["To foster a supportive, inclusive, safe, and positive learning environment that empowers students for success."]
            },
            {
                "category": "academics",
                "keywords": ["strands", "strand", "tracks", "track", "senior high", "shs", "what strands", "what are the strands", "strands offered", "academic tracks", "what tracks"],
                "answers": [
                    "PWC offers these Senior High School strands:\n\nACADEMIC TRACK: STEM, ABM, HUMSS\nTVL TRACK: ICT, Art & Design, Home Economics, Tourism Management",
                    "For Senior High School, PWC has:\n• Academic Track: STEM, ABM, HUMSS\n• TVL Track: ICT, Art & Design, Home Economics, Tourism Management"
                ]
            },
            {
                "category": "academics",
                "keywords": ["stem", "science technology engineering mathematics", "science and technology"],
                "answers": ["STEM strand focuses on Science, Technology, Engineering, and Mathematics. Perfect for students interested in engineering, medicine, IT, and science-related courses!"]
            },
            {
                "category": "academics",
                "keywords": ["abm", "accountancy business management", "business", "accountancy"],
                "answers": ["ABM strand covers Accountancy, Business, and Management. Great for future entrepreneurs, accountants, and business leaders!"]
            },
            {
                "category": "academics",
                "keywords": ["humss", "humanities social sciences", "humanities", "social sciences"],
                "answers": ["HUMSS strand focuses on Humanities and Social Sciences. Ideal for students interested in law, education, psychology, and social sciences!"]
            },
            {
                "category": "academics",
                "keywords": ["tvl", "technical vocational livelihood", "technical", "vocational"],
                "answers": ["TVL track offers hands-on skills in: ICT, Art & Design, Home Economics, Fashion Design, and travel services."]
            },
            {
                "category": "academics",
                "keywords": ["ict", "information technology", "computer", "programming", "animation"],
                "answers": ["ICT strand covers Information and Communications Technology including programming, animation, and computer skills."]
            },
            {
                "category": "academics",
                "keywords": ["art and design", "art & design", "art", "design", "arts"],
                "answers": ["Art & Design strand focuses on creative arts, visual design, and artistic skills development."]
            },
            {
                "category": "academics",
                "keywords": ["home economics", "home room economic", "cooking", "baking", "culinary"],
                "answers": ["Home Economics strand covers culinary arts, baking, food services, and hospitality management."]
            },
            {
                "category": "academics",
                "keywords": ["tourism management", "tourism", "travel", "hospitality", "tour guide"],
                "answers": ["Tourism Management strand prepares students for careers in travel, hospitality, tour operations, and tourism services."]
            },
            {
                "category": "system",
                "keywords": ["system status", "how are you doing", "performance", "stats", "what can you do"],
                "answers": ["I can provide system status and performance metrics when asked!"]
            }
        ]
        
        # Enhanced small talk with better context awareness
        self.small_talk_responses = {
            "greetings": {
                "patterns": ["hi", "hello", "hey", "good morning", "good afternoon", "good evening"],
                "responses": [
                    "Hello! I'm YXA, your campus assistant! How can I help you today? 😊",
                    "Hi there! Ready to explore campus life? What would you like to know?",
                    "Hey! Great to see you! Ask me about classes, library, cafeteria, or campus history!",
                    "Good day! I'm here to help with all things campus-related. What's on your mind?"
                ]
            },
            "how_are_you": {
                "patterns": ["how are you", "how do you do", "how's it going", "what's up"],
                "responses": [
                    "I'm doing great! Ready to help you with campus information!",
                    "I'm wonderful! Excited to assist you with your questions!",
                    "Doing awesome! What can I help you learn about our campus today?",
                    "I'm fantastic! Always happy to help students like you! 😊"
                ]
            },
            "thanks": {
                "patterns": ["thank you", "thanks", "thank you so much", "appreciate it"],
                "responses": [
                    "You're very welcome! Is there anything else you'd like to know?",
                    "My pleasure! Happy to help with any other campus questions!",
                    "You're welcome! Don't hesitate to ask if you need more information!",
                    "Anytime! I'm here whenever you have questions about campus life! 😊"
                ]
            },
            "goodbye": {
                "patterns": ["bye", "goodbye", "see you", "see ya", "farewell"],
                "responses": [
                    "Goodbye! Have a wonderful day on campus! 🎓",
                    "See you later! Come back if you have more questions!",
                    "Bye! Don't forget I'm here for all your campus info needs!",
                    "Take care! Hope to chat with you again soon! 😊"
                ]
            },
            "compliments": {
                "patterns": ["you are smart", "you are helpful", "you are amazing", "good job", "well done"],
                "responses": [
                    "Thank you! I'm here to make your campus experience better!",
                    "You're too kind! I'm just doing my best to help students!",
                    "Thanks! I appreciate that! What else can I help with?",
                    "That means a lot! I'm always learning to be more helpful! 😊"
                ]
            }
        }
        
        # FIXED: Enhanced embedding cache
        self.embedding_cache = {}
        self.keyword_embeddings = {}
        self.category_embeddings = {}
        self.user_embedding_cache = {}
        
        # FIXED: Precompute embeddings on initialization
        self.precompute_embeddings()
        
        print("🎯 Enhanced retriever v2.0 initialized successfully!")
        print(f"📊 Knowledge base: {len(self.campus_qa)} categories, {sum(len(qa['keywords']) for qa in self.campus_qa)} keywords")
        print(f"👨‍🏫 Faculty locations: 21 faculty members added to database")
        print(f"🔤 Embeddings: {len(self.embedding_cache)} keywords loaded")

    def precompute_embeddings(self):
        """FIXED: Enhanced embedding precomputation"""
        print("🔄 Precomputing embeddings...")
        for item in self.campus_qa:
            for kw in item["keywords"]:
                key = kw.lower()
                if key not in self.embedding_cache:
                    try:
                        self.embedding_cache[key] = self.model.encode(key, convert_to_tensor=True)
                        self.keyword_embeddings[key] = self.embedding_cache[key]
                    except Exception as e:
                        print(f"❌ Failed to create embedding for '{kw}': {e}")
                        continue
        
        # Create category embeddings
        categories = set(qa["category"] for qa in self.campus_qa)
        for category in categories:
            try:
                self.category_embeddings[category] = self.model.encode(category.lower(), convert_to_tensor=True)
            except Exception as e:
                print(f"❌ Failed to create category embedding for '{category}': {e}")
                continue
        print(f"✅ {len(self.embedding_cache)} embeddings cached.")

    def validate_response(self, answer: str, user_message: str) -> bool:
        """FIXED: Much smarter repetition detection"""
        user_words = set(re.findall(r'\w+', user_message.lower()))
        answer_words = set(re.findall(r'\w+', answer.lower()))
        
        if len(user_words) == 0:
            return True
            
        common = user_words.intersection(answer_words)
        repeat_ratio = len(common) / len(user_words)
        
        # Allow high overlap if query is short and specific (e.g., "flag ceremony", "tuition fees")
        if len(user_words) <= 4 and repeat_ratio > 0.6:
            return True  # It's normal to repeat key terms
        if repeat_ratio > 0.8:
            return False
        return True

    def get_best_match(self, user_message: str, session: Dict) -> Tuple[Optional[str], float]:
        """FIXED: Precise matching that prevents wrong answers"""
        user_lower = user_message.lower().strip()
        best_score = 0.0
        best_answer = None
        
        # FIXED: STRATEGY 1: Multi-word phrase matching
        for item in self.campus_qa:
            for kw in item["keywords"]:
                kw_clean = kw.lower()
                if ' ' in kw_clean:
                    if kw_clean in user_lower:
                        return random.choice(item["answers"]), 0.98
                else:
                    if re.search(r'\b' + re.escape(kw_clean) + r'\b', user_lower):
                        return random.choice(item["answers"]), 0.95

        # FIXED: STRATEGY 2: Semantic search with enhanced caching
        try:
            user_embedding = self.model.encode(user_lower, convert_to_tensor=True)
            for item in self.campus_qa:
                for kw in item["keywords"]:
                    kw_emb = self.embedding_cache.get(kw.lower())
                    if kw_emb is not None:
                        sim = util.cos_sim(user_embedding, kw_emb).item()
                        if sim > best_score and sim > 0.65:
                            best_score = sim
                            best_answer = random.choice(item["answers"])

            if best_answer and best_score > 0.7:
                return best_answer, min(best_score + 0.2, 0.98)
        except Exception as e:
            print(f"❌ Semantic matching error: {e}")

        return best_answer, best_score

    def process_message(self, user_message: str, session: Dict, user_id: Optional[str] = None, user_profile: Dict = None) -> Dict:
        """FIXED: Enhanced main processing with comprehensive analytics"""
        start_time = time.time()
        self.performance_metrics["total_queries"] += 1

        # FIXED: Filter junk with enhanced patterns
        junk_patterns = [r'^[bruh]+$', r'^[lol]+$', r'^[hahaha]+$', r'^[yes]+$']
        if any(re.match(p, user_message.strip(), re.I) for p in junk_patterns):
            return {
                "answer": "Hmm, not sure what you mean! 😅 Try asking about classes, fees, or campus info!",
                "confidence": 0.3,
                "source": "junk_filter"
            }

        # Check system queries first
        system_response = self.handle_system_query(user_message)
        if system_response:
            response_time = time.time() - start_time
            self.log_performance(response_time, system_response["confidence"], False, "system_query")
            return system_response
        
        # Check announcements
        announcement = self.check_announcements(user_message)
        if announcement:
            response_data = {
                "answer": announcement,
                "confidence": 0.95,
                "source": "announcement"
            }
            response_time = time.time() - start_time
            self.log_performance(response_time, response_data["confidence"], False, "announcement")
            if user_id:
                self.add_to_memory(user_id, user_message, response_data["answer"])
            return response_data

        # Use enhanced conversation memory if available
        if user_id and user_id in self.conversation_memory:
            response_data = self.get_contextual_response(user_message, user_id, session)
        else:
            response_data = self._process_message_core(user_message, session)
        
        # Enhanced response validation
        if not self.validate_response(response_data["answer"], user_message):
            response_data = {
                "answer": self.get_fallback_response(user_message),
                "confidence": 0.2,
                "source": "validated_fallback"
            }
        
        # Enhanced performance logging with match type
        response_time = time.time() - start_time
        match_type = self._get_match_type(response_data["source"])
        self.log_performance(response_time, response_data["confidence"], 
                           response_data["source"] in ["fallback", "validated_fallback"], 
                           match_type)
        
        # Enhanced knowledge gap detection
        if response_data["source"] in ["fallback", "validated_fallback"]:
            self.detect_knowledge_gaps(user_message, True)
        
        # Enhanced memory management
        if user_id:
            self.add_to_memory(user_id, user_message, response_data["answer"])
        
        print(f"⏱️  ENHANCED PROCESSING: {response_time:.3f}s | Confidence: {response_data['confidence']:.2f} | Source: {response_data['source']} | Match: {match_type}")
        
        return response_data

    def _process_message_core(self, user_message: str, session: Dict) -> Dict:
        """Enhanced core message processing logic"""
        user_lower = user_message.lower().strip()
        
        # Enhanced session tracking
        message_count = session.get("message_count", 0)
        has_greeted = session.get("has_greeted", False)
        
        # Update enhanced session stats
        session["message_count"] = message_count + 1
        session["last_activity"] = datetime.datetime.now().isoformat()
        
        # For first message, always greet (handled by Flask app)
        if message_count == 0 and not has_greeted:
            session["has_greeted"] = True
        
        # FIXED: Enhanced message processing strategy
        reply, confidence = self.get_best_match(user_message, session)
        
        if reply and self.validate_response(reply, user_message):
            source = "campus_knowledge" if confidence > 0.9 else "semantic_match"
            return {"answer": reply, "confidence": confidence, "source": source}

        # Enhanced small talk detection
        is_question = any(word in user_lower for word in [
            "what", "when", "where", "how", "why", "who", "can you", "tell me", "explain"
        ]) or "?" in user_message
        
        if not is_question:
            small_talk_reply, category, confidence = self.handle_small_talk(user_message, session)
            if small_talk_reply:
                return {
                    "answer": small_talk_reply,
                    "confidence": confidence,
                    "source": "small_talk"
                }

        # Ultimate enhanced fallback
        fallback_reply = self.get_fallback_response(user_message)
        self.performance_metrics["fallback_count"] += 1
        self.detect_knowledge_gaps(user_message, True)
        
        return {
            "answer": fallback_reply,
            "confidence": 0.2,
            "source": "fallback"
        }

    def detect_knowledge_gaps(self, question: str, is_fallback: bool):
        """FIXED: Enhanced knowledge gap detection"""
        if not is_fallback or len(question.strip()) < 3:
            return
        
        gaps_file = "knowledge_gaps.json"
        gaps = []
        
        try:
            if os.path.exists(gaps_file):
                with open(gaps_file, 'r', encoding='utf-8') as f:
                    gaps = json.load(f)
        except:
            gaps = []
        
        # Check for existing similar question
        existing_gap = None
        for gap in gaps:
            if self._similar_question(gap["question"], question):
                existing_gap = gap
                break
        
        if existing_gap:
            existing_gap["frequency"] += 1
            existing_gap["last_asked"] = datetime.datetime.now().isoformat()
        else:
            gaps.append({
                "question": question,
                "frequency": 1,
                "timestamp": datetime.datetime.now().isoformat(),
                "last_asked": datetime.datetime.now().isoformat(),
                "category": self._categorize_question(question)
            })
        
        # Keep top 100
        gaps = sorted(gaps, key=lambda x: x["frequency"], reverse=True)[:100]
        
        try:
            with open(gaps_file, 'w', encoding='utf-8') as f:
                json.dump(gaps, f, indent=2, ensure_ascii=False)
            print(f"📝 Knowledge gap logged: '{question}'")
        except Exception as e:
            print(f"❌ Failed to save knowledge gap: {e}")

    def _similar_question(self, q1: str, q2: str) -> bool:
        """Enhanced similarity checking"""
        q1_words = set(q1.lower().split())
        q2_words = set(q2.lower().split())
        common_words = q1_words.intersection(q2_words)
        word_similarity = len(common_words) / max(len(q1_words), len(q2_words))
        
        return word_similarity > 0.6

    def _categorize_question(self, question: str) -> str:
        """Categorize questions for better gap analysis"""
        question_lower = question.lower()
        
        categories = {
            "academics": ["strand", "course", "subject", "stem", "abm", "humss", "tvl"],
            "schedules": ["when", "time", "schedule", "hours"],
            "facilities": ["where", "location", "library", "cafeteria"],
            "admissions": ["how to", "requirements", "documents", "enroll"],
            "financial": ["how much", "tuition", "fee", "payment"],
            "faculty": ["faculty", "teacher", "professor", "sir", "ma'am"],
            "general": ["what", "why", "who"]
        }
        
        for category, keywords in categories.items():
            if any(keyword in question_lower for keyword in keywords):
                return category
        
        return "uncategorized"

    def log_performance(self, response_time: float, confidence: float, used_fallback: bool, match_type: str = "unknown"):
        """Enhanced performance tracking"""
        self.performance_metrics["response_times"].append(response_time)
        self.performance_metrics["confidence_scores"].append(confidence)
        
        if used_fallback:
            self.performance_metrics["fallback_count"] += 1
        
        # Track match types for analytics
        if match_type == "keyword":
            self.performance_metrics["keyword_matches"] += 1
        elif match_type == "semantic":
            self.performance_metrics["semantic_matches"] += 1
        elif match_type == "small_talk":
            self.performance_metrics["small_talk_count"] += 1
        elif not used_fallback:
            self.performance_metrics["successful_matches"] += 1
        
        # Keep only last 1000 records
        if len(self.performance_metrics["response_times"]) > 1000:
            self.performance_metrics["response_times"] = self.performance_metrics["response_times"][-1000:]
            self.performance_metrics["confidence_scores"] = self.performance_metrics["confidence_scores"][-1000:]

    def get_system_status(self) -> Dict:
        """FIXED: Enhanced system health and performance monitoring"""
        try:
            total_queries = self.performance_metrics["total_queries"] or 1
            response_times = self.performance_metrics["response_times"]
            confidence_scores = self.performance_metrics["confidence_scores"]
            
            avg_response_time = sum(response_times) / len(response_times) if response_times else 0
            fallback_rate = (self.performance_metrics["fallback_count"] / total_queries) * 100
            
            # Calculate match rates
            keyword_match_rate = (self.performance_metrics["keyword_matches"] / total_queries) * 100
            semantic_match_rate = (self.performance_metrics["semantic_matches"] / total_queries) * 100
            
            return {
                "total_queries": total_queries,
                "avg_response_time": f"{avg_response_time:.1f}s",
                "fallback_rate": f"{fallback_rate:.1f}%",
                "active_users": len(self.conversation_memory),
                "keyword_match_rate": f"{keyword_match_rate:.1f}%",
                "semantic_match_rate": f"{semantic_match_rate:.1f}%",
                "small_talk_count": self.performance_metrics["small_talk_count"]
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }

    def clear_embedding_cache(self):
        """FIXED: Enhanced cache clearing"""
        print("🧹 Clearing embedding cache...")
        self.embedding_cache.clear()
        self.keyword_embeddings.clear()
        self.category_embeddings.clear()
        self.user_embedding_cache.clear()
        
        # Force garbage collection
        gc.collect()
        
        try:
            import torch
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        except ImportError:
            pass
        
        # Reinitialize embeddings
        self.precompute_embeddings()
        print("✅ Embedding cache cleared and reinitialized")

    # Keep all your existing enhanced methods below (they're compatible):
    def get_answer(self, question: str) -> str:
        """Main function to get answer for a question"""
        try:
            temp_session = {"message_count": 1, "has_greeted": True}
            result = self.process_message(question, temp_session)
            return result["answer"]
        except Exception as e:
            return f"I encountered an error: {str(e)}"

    def add_to_memory(self, user_id: str, user_message: str, bot_response: str):
        """Enhanced memory storage with topic tracking"""
        if user_id not in self.conversation_memory:
            self.conversation_memory[user_id] = []
        
        current_topic = self._detect_topic(user_message, bot_response)
        
        self.conversation_memory[user_id].append({
            "user": user_message,
            "bot": bot_response,
            "timestamp": datetime.datetime.now(),
            "topic": current_topic
        })
        
        if user_id not in self.topic_tracking:
            self.topic_tracking[user_id] = []
        
        if current_topic and (not self.topic_tracking[user_id] or self.topic_tracking[user_id][-1] != current_topic):
            self.topic_tracking[user_id].append(current_topic)
        
        # Keep only recent context
        if len(self.conversation_memory[user_id]) > self.context_window:
            self.conversation_memory[user_id] = self.conversation_memory[user_id][-self.context_window:]
        
        if len(self.topic_tracking[user_id]) > 5:
            self.topic_tracking[user_id] = self.topic_tracking[user_id][-5:]

    def _detect_topic(self, user_message: str, bot_response: str) -> str:
        """Detect the topic of conversation"""
        user_lower = user_message.lower()
        response_lower = bot_response.lower()
        
        topic_indicators = {
            "academics": ["strand", "stem", "abm", "humss", "tvl", "class", "subject", "course"],
            "schedules": ["time", "when", "schedule", "hours", "open", "close"],
            "facilities": ["library", "cafeteria", "canteen", "building", "room"],
            "admissions": ["admission", "enroll", "requirements", "documents"],
            "history": ["history", "founded", "founder", "established"],
            "financial": ["tuition", "fee", "payment", "scholarship"],
            "faculty": ["faculty", "teacher", "professor", "sir", "ma'am"]
        }
        
        for topic, indicators in topic_indicators.items():
            if any(indicator in user_lower or indicator in response_lower for indicator in indicators):
                return topic
        
        return "general"

    def get_contextual_response(self, user_message: str, user_id: str, session: Dict) -> Dict:
        """Enhanced contextual response using conversation history"""
        history = self.conversation_memory.get(user_id, [])
        
        if history and self._is_follow_up(user_message, history[-1]):
            return self._handle_follow_up(user_message, history[-1], session)
        
        return self.process_message(user_message, session)

    def _is_follow_up(self, current_message: str, last_exchange: Dict) -> bool:
        """Enhanced follow-up detection"""
        follow_up_indicators = [
            "what about", "how about", "and also", "another thing",
            "more about", "tell me more", "explain further", "can you elaborate"
        ]
        
        current_lower = current_message.lower()
        return any(indicator in current_lower for indicator in follow_up_indicators)

    def _handle_follow_up(self, user_message: str, last_exchange: Dict, session: Dict) -> Dict:
        """Enhanced follow-up handling"""
        last_bot_response = last_exchange["bot"]
        last_user_question = last_exchange["user"]
        
        enhanced_response = self.get_best_match(user_message + " " + last_user_question, session)
        if enhanced_response[0]:
            return {
                "answer": f"To elaborate further: {enhanced_response[0]}",
                "confidence": min(enhanced_response[1] + 0.1, 0.99),
                "source": "contextual_followup"
            }
        
        return {
            "answer": "Could you rephrase your follow-up question?",
            "confidence": 0.5,
            "source": "followup_fallback"
        }

    def handle_system_query(self, user_message: str) -> Optional[Dict]:
        """Enhanced system query handling"""
        system_queries = {
            "how are you doing": "system_status",
            "system status": "system_status", 
            "performance": "performance",
            "what can you do": "capabilities"
        }
        
        user_lower = user_message.lower()
        for query, response_type in system_queries.items():
            if query in user_lower:
                if response_type == "system_status":
                    status = self.get_system_status()
                    return {
                        "answer": f"🤖 SYSTEM STATUS:\n• Total Queries: {status['total_queries']}\n• Avg Response Time: {status['avg_response_time']}\n• Fallback Rate: {status['fallback_rate']}\n• Active Users: {status['active_users']}",
                        "confidence": 0.95,
                        "source": "system_info"
                    }
                elif response_type == "capabilities":
                    return {
                        "answer": "🎯 I can help with:\n• Campus Information & History\n• Class Schedules & Hours\n• Admission & Enrollment\n• Senior High School Strands\n• Tuition & Fees\n• Campus Facilities\n• Faculty Locations\n• And much more!",
                        "confidence": 0.9,
                        "source": "system_info"
                    }
        
        return None

    def check_announcements(self, user_message: str) -> Optional[str]:
        """Enhanced announcement checking"""
        user_lower = user_message.lower()
        
        announcement_categories = {
            "urgent": ["urgent", "important", "emergency", "critical"],
            "general": ["announcement", "news", "update", "what's new"],
            "academic": ["exam", "test", "midterm", "final", "grades"]
        }
        
        for category, keywords in announcement_categories.items():
            if any(kw in user_lower for kw in keywords) and self.announcements[category]:
                if category == "urgent":
                    return "🚨 URGENT: " + self.announcements[category][-1]
                elif category == "academic":
                    return "📝 ACADEMIC: " + self.announcements[category][-1]
                else:
                    return "📢 Recent: " + self.announcements[category][-1]
        
        return None

    def handle_small_talk(self, user_message: str, session: Dict) -> Tuple[Optional[str], Optional[str], float]:
        """Enhanced small talk handling"""
        user_lower = user_message.lower().strip()
        
        for category, data in self.small_talk_responses.items():
            for pattern in data["patterns"]:
                if re.search(r'\b' + re.escape(pattern) + r'\b', user_lower):
                    reply = self.pick_non_repeating_response(session, category, data["responses"])
                    return reply, category, 0.9
        return None, None, 0.0

    def pick_non_repeating_response(self, session: Dict, category: str, responses: List[str]) -> str:
        """Enhanced response selection"""
        used = session.get("used_responses", {}).get(category, [])
        available = [r for r in responses if r not in used]
        
        if not available:
            available = responses
            used = []
        
        reply = random.choice(available)
        session.setdefault("used_responses", {})[category] = used + [reply]
        return reply

    def get_fallback_response(self, user_message: str) -> str:
        """Enhanced contextual fallback responses"""
        user_lower = user_message.lower()
        
        fallback_categories = {
            "schedules": ["when", "what time", "schedule", "hours"],
            "locations": ["where", "location", "place", "find"],
            "academics": ["strand", "course", "subject", "stem", "abm"],
            "financial": ["how much", "tuition", "fee", "cost"],
            "faculty": ["faculty", "teacher", "professor", "sir", "ma'am"]
        }
        
        for category, keywords in fallback_categories.items():
            if any(kw in user_lower for kw in keywords):
                category_fallbacks = {
                    "schedules": "I can help with class schedules, library hours, and cafeteria times!",
                    "locations": "I have information about campus facilities and faculty locations!",
                    "academics": "I have detailed information about Senior High School strands!",
                    "financial": "I can provide general information about fees!",
                    "faculty": "I can help you find faculty locations! Try asking about specific faculty members."
                }
                return category_fallbacks.get(category, "I'm here to help with campus information!")
        
        general_fallbacks = [
            "I'm not sure about that specific detail. Try asking about campus facilities, schedules, faculty locations, or academic programs!",
            "That's an interesting question! I'm best at helping with campus information, faculty locations, and academic programs.",
            "I'm still learning! Could you ask me about campus life, classes, faculty locations, or facilities?"
        ]
        return random.choice(general_fallbacks)

    def _get_match_type(self, source: str) -> str:
        """Determine match type from source"""
        match_types = {
            "campus_knowledge": "keyword",
            "contextual_followup": "keyword", 
            "semantic_match": "semantic",
            "small_talk": "small_talk",
            "system_info": "system",
            "announcement": "announcement"
        }
        return match_types.get(source, "unknown")

    def debug_embeddings(self):
        """Enhanced debugging"""
        print("\n=== EMBEDDING DEBUG ===")
        loaded_count = sum(1 for emb in self.embedding_cache.values() if emb is not None)
        total_count = len(self.embedding_cache)
        print(f"Embeddings: {loaded_count}/{total_count} keywords loaded")
        print(f"Categories: {len(self.category_embeddings)} loaded")
        print("=== DEBUG COMPLETE ===\n")


# Global enhanced instance
retriever = SimpleRetriever()

# Enhanced testing
if __name__ == "__main__":
    print("\n🧪 TESTING UPGRADED RETRIEVER SYSTEM...")
    
    # Test the faculty location queries
    faculty_test_cases = [
        "where is sir jimmy paccial",
        "which faculty is sir jhune polangcos located",
        "location of ma'am sara amplayo",
        "where can i find sir rico sabijon",
        "faculty location of sir chuck cuares"
    ]
    
    print("\n👨‍🏫 TESTING FACULTY LOCATIONS:")
    for test_case in faculty_test_cases:
        result = retriever.get_answer(test_case)
        print(f"❓ '{test_case}' -> '{result}'")
    
    # Test the original functionality
    original_test_cases = [
        "what time will school start",
        "when does class start", 
        "lunch time",
        "tuition fees",
        "art and design strand"
    ]
    
    print("\n📚 TESTING ORIGINAL FUNCTIONALITY:")
    for test_case in original_test_cases:
        result = retriever.get_answer(test_case)
        print(f"❓ '{test_case}' -> '{result}'")
    
    # Test system status
    status = retriever.get_system_status()
    print(f"\n📈 System Status: {status}")