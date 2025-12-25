"""
Self-learning system for Discord bots.
Learns from user interactions, preferences, and conversation patterns.
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class BotLearningSystem:
    """Self-learning system that improves bot responses over time."""
    
    def __init__(self, bot_name: str, storage_path: str = "bot_memory"):
        self.bot_name = bot_name
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(exist_ok=True)
        
        self.memory_file = self.storage_path / f"{bot_name}_memory.json"
        
        # Learning data structures
        self.user_preferences: Dict[int, Dict] = {}  # user_id -> preferences
        self.topic_interest: Dict[int, Dict[str, int]] = {}  # user_id -> {topic: count}
        self.response_success: Dict[str, Dict] = {}  # trigger -> success stats
        self.conversation_patterns: Dict[int, List[str]] = {}  # user_id -> message history
        self.interaction_times: Dict[int, List[datetime]] = {}  # user_id -> timestamps
        
        # Load existing memory
        self.load_memory()
    
    def load_memory(self):
        """Load learning data from disk."""
        if self.memory_file.exists():
            try:
                with open(self.memory_file, 'r') as f:
                    data = json.load(f)
                
                # Convert string keys back to integers where needed
                self.user_preferences = {int(k): v for k, v in data.get('user_preferences', {}).items()}
                self.topic_interest = {int(k): v for k, v in data.get('topic_interest', {}).items()}
                self.response_success = data.get('response_success', {})
                self.conversation_patterns = {int(k): v for k, v in data.get('conversation_patterns', {}).items()}
                
                logger.info(f"{self.bot_name}_memory_loaded", extra={
                    "users": len(self.user_preferences),
                    "topics": sum(len(topics) for topics in self.topic_interest.values())
                })
            except Exception as e:
                logger.error(f"{self.bot_name}_memory_load_error", extra={"error": str(e)})
    
    def save_memory(self):
        """Save learning data to disk."""
        try:
            data = {
                'user_preferences': self.user_preferences,
                'topic_interest': self.topic_interest,
                'response_success': self.response_success,
                'conversation_patterns': self.conversation_patterns,
                'last_updated': datetime.now().isoformat()
            }
            
            with open(self.memory_file, 'w') as f:
                json.dump(data, f, indent=2, default=str)
            
            logger.info(f"{self.bot_name}_memory_saved")
        except Exception as e:
            logger.error(f"{self.bot_name}_memory_save_error", extra={"error": str(e)})
    
    def learn_from_interaction(
        self, 
        user_id: int, 
        user_name: str,
        message: str, 
        bot_responded: bool,
        user_reacted: Optional[bool] = None
    ):
        """Learn from a user interaction."""
        
        # Initialize user data if new
        if user_id not in self.user_preferences:
            self.user_preferences[user_id] = {
                'name': user_name,
                'first_seen': datetime.now().isoformat(),
                'interaction_count': 0,
                'preferred_style': 'balanced',  # casual, formal, balanced
                'response_preference': 0.5  # 0-1, how often they want responses
            }
        
        if user_id not in self.topic_interest:
            self.topic_interest[user_id] = {}
        
        if user_id not in self.conversation_patterns:
            self.conversation_patterns[user_id] = []
        
        if user_id not in self.interaction_times:
            self.interaction_times[user_id] = []
        
        # Update interaction count
        self.user_preferences[user_id]['interaction_count'] += 1
        self.interaction_times[user_id].append(datetime.now())
        
        # Store conversation pattern (last 20 messages)
        self.conversation_patterns[user_id].append(message.lower())
        if len(self.conversation_patterns[user_id]) > 20:
            self.conversation_patterns[user_id].pop(0)
        
        # Extract and learn topics
        topics = self._extract_topics(message)
        for topic in topics:
            if topic not in self.topic_interest[user_id]:
                self.topic_interest[user_id][topic] = 0
            self.topic_interest[user_id][topic] += 1
        
        # Learn communication style
        self._learn_communication_style(user_id, message)
        
        # Learn response preference based on reactions
        if user_reacted is not None and bot_responded:
            current_pref = self.user_preferences[user_id]['response_preference']
            # Adjust preference based on positive/negative reaction
            adjustment = 0.05 if user_reacted else -0.05
            self.user_preferences[user_id]['response_preference'] = max(0, min(1, current_pref + adjustment))
        
        # Save periodically (every 10 interactions)
        if self.user_preferences[user_id]['interaction_count'] % 10 == 0:
            self.save_memory()
    
    def _extract_topics(self, message: str) -> List[str]:
        """Extract topics/keywords from message."""
        # Common topics to track
        topic_keywords = {
            'ctf': ['ctf', 'capture', 'flag', 'challenge', 'competition'],
            'hacking': ['hack', 'exploit', 'vulnerability', 'penetration', 'security'],
            'crypto': ['crypto', 'cipher', 'encrypt', 'decode', 'hash'],
            'programming': ['code', 'python', 'javascript', 'programming', 'script'],
            'web': ['web', 'http', 'website', 'server', 'api'],
            'binary': ['binary', 'assembly', 'reverse', 'decompile'],
            'forensics': ['forensic', 'steganography', 'analysis', 'investigate'],
            'networking': ['network', 'tcp', 'packet', 'wireshark'],
            'help': ['help', 'stuck', 'confused', 'problem', 'issue'],
            'learning': ['learn', 'tutorial', 'guide', 'teach', 'explain']
        }
        
        message_lower = message.lower()
        found_topics = []
        
        for topic, keywords in topic_keywords.items():
            if any(keyword in message_lower for keyword in keywords):
                found_topics.append(topic)
        
        return found_topics
    
    def _learn_communication_style(self, user_id: int, message: str):
        """Learn user's preferred communication style."""
        # Detect if user uses casual or formal language
        casual_indicators = ['lol', 'lmao', 'yo', 'hey', 'sup', 'yeah', 'nah', 'gonna', 'wanna']
        formal_indicators = ['please', 'thank you', 'could you', 'would you', 'appreciate']
        
        message_lower = message.lower()
        
        casual_count = sum(1 for word in casual_indicators if word in message_lower)
        formal_count = sum(1 for word in formal_indicators if word in message_lower)
        
        if casual_count > formal_count:
            self.user_preferences[user_id]['preferred_style'] = 'casual'
        elif formal_count > casual_count:
            self.user_preferences[user_id]['preferred_style'] = 'formal'
        else:
            self.user_preferences[user_id]['preferred_style'] = 'balanced'
    
    def should_respond_to_user(self, user_id: int, base_probability: float) -> bool:
        """Determine if bot should respond based on learned preferences."""
        if user_id not in self.user_preferences:
            return base_probability > 0.5
        
        user_pref = self.user_preferences[user_id]['response_preference']
        
        # Adjust base probability with learned preference
        adjusted_probability = (base_probability + user_pref) / 2
        
        import random
        return random.random() < adjusted_probability
    
    def get_user_interests(self, user_id: int) -> List[str]:
        """Get top interests for a user."""
        if user_id not in self.topic_interest:
            return []
        
        interests = self.topic_interest[user_id]
        sorted_interests = sorted(interests.items(), key=lambda x: x[1], reverse=True)
        return [topic for topic, _ in sorted_interests[:5]]
    
    def get_personalized_response_context(self, user_id: int, user_name: str) -> str:
        """Get context for personalizing responses."""
        if user_id not in self.user_preferences:
            return f"New user: {user_name}"
        
        prefs = self.user_preferences[user_id]
        interests = self.get_user_interests(user_id)
        
        context = f"User {user_name}: "
        context += f"Style: {prefs['preferred_style']}, "
        
        if interests:
            context += f"Interests: {', '.join(interests)}, "
        
        interaction_count = prefs['interaction_count']
        if interaction_count > 50:
            context += "Long-time member"
        elif interaction_count > 10:
            context += "Regular member"
        else:
            context += "New member"
        
        return context
    
    def track_response_success(self, trigger: str, success: bool):
        """Track if a response trigger was successful."""
        if trigger not in self.response_success:
            self.response_success[trigger] = {
                'attempts': 0,
                'successes': 0,
                'success_rate': 0.0
            }
        
        self.response_success[trigger]['attempts'] += 1
        if success:
            self.response_success[trigger]['successes'] += 1
        
        attempts = self.response_success[trigger]['attempts']
        successes = self.response_success[trigger]['successes']
        self.response_success[trigger]['success_rate'] = successes / attempts if attempts > 0 else 0
    
    def get_best_triggers(self, min_attempts: int = 5) -> List[str]:
        """Get triggers with highest success rates."""
        valid_triggers = {
            k: v for k, v in self.response_success.items() 
            if v['attempts'] >= min_attempts
        }
        
        sorted_triggers = sorted(
            valid_triggers.items(), 
            key=lambda x: x[1]['success_rate'], 
            reverse=True
        )
        
        return [trigger for trigger, _ in sorted_triggers[:10]]
    
    def get_learning_stats(self) -> Dict:
        """Get statistics about what the bot has learned."""
        return {
            'total_users': len(self.user_preferences),
            'total_interactions': sum(p['interaction_count'] for p in self.user_preferences.values()),
            'tracked_topics': len(set(topic for topics in self.topic_interest.values() for topic in topics)),
            'response_triggers_learned': len(self.response_success),
            'top_triggers': self.get_best_triggers()
        }
