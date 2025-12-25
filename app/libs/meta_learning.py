"""
Few-Shot Meta-Learning Module (ICML-Inspired)
Quick adaptation from minimal user interactions.
Learns from few examples to personalize bot behavior rapidly.
"""

import json
import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from collections import defaultdict

logger = logging.getLogger(__name__)


@dataclass
class UserExample:
    """A single interaction example for learning."""
    user_id: int
    message: str
    bot_response: str
    user_reaction: Optional[str] = None  # positive, negative, neutral
    timestamp: str = None
    context: Dict = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now().isoformat()
        if self.context is None:
            self.context = {}


@dataclass
class UserProfile:
    """Quick user profile built from few interactions."""
    user_id: int
    username: str
    communication_style: str = "balanced"  # casual, formal, technical, balanced
    response_preference: float = 0.5  # 0-1 scale
    topic_interests: Dict[str, float] = None
    language_patterns: List[str] = None
    interaction_examples: List[UserExample] = None
    last_updated: str = None
    
    def __post_init__(self):
        if self.topic_interests is None:
            self.topic_interests = {}
        if self.language_patterns is None:
            self.language_patterns = []
        if self.interaction_examples is None:
            self.interaction_examples = []
        if self.last_updated is None:
            self.last_updated = datetime.now().isoformat()


class FewShotLearner:
    """
    Meta-learning system that adapts quickly from few examples.
    Inspired by MAML (Model-Agnostic Meta-Learning) concepts.
    """
    
    def __init__(self, bot_name: str, storage_path: str = "bot_memory"):
        self.bot_name = bot_name
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(exist_ok=True)
        
        self.profile_file = self.storage_path / f"{bot_name}_user_profiles.json"
        
        # User profiles (built from few examples)
        self.profiles: Dict[int, UserProfile] = {}
        
        # Meta-patterns learned across all users
        self.meta_patterns = {
            'greetings': defaultdict(int),
            'questions': defaultdict(int),
            'thanks': defaultdict(int),
            'complaints': defaultdict(int),
        }
        
        # Communication style indicators
        self.style_indicators = {
            'casual': ['lol', 'lmao', 'tbh', 'ngl', 'bruh', 'yo', 'sup', 'yeah', 'nah'],
            'formal': ['please', 'thank you', 'would you', 'could you', 'kindly', 'appreciate'],
            'technical': ['function', 'variable', 'exploit', 'payload', 'vulnerability', 'compile'],
        }
        
        # Topic keywords for quick classification
        self.topic_keywords = {
            'ctf': ['ctf', 'challenge', 'flag', 'competition', 'writeup'],
            'programming': ['code', 'python', 'javascript', 'function', 'debug'],
            'hacking': ['hack', 'exploit', 'vulnerability', 'pentest', 'security'],
            'help': ['help', 'stuck', 'confused', 'error', 'problem'],
            'social': ['hi', 'hello', 'hey', 'thanks', 'bye'],
        }
        
        self.load_profiles()
    
    def load_profiles(self):
        """Load user profiles from disk."""
        if self.profile_file.exists():
            try:
                with open(self.profile_file, 'r') as f:
                    data = json.load(f)
                
                for user_id_str, profile_data in data.get('profiles', {}).items():
                    user_id = int(user_id_str)
                    
                    # Reconstruct examples
                    examples = []
                    for ex_data in profile_data.get('interaction_examples', []):
                        examples.append(UserExample(
                            user_id=user_id,
                            message=ex_data['message'],
                            bot_response=ex_data['bot_response'],
                            user_reaction=ex_data.get('user_reaction'),
                            timestamp=ex_data['timestamp'],
                            context=ex_data.get('context', {})
                        ))
                    
                    self.profiles[user_id] = UserProfile(
                        user_id=user_id,
                        username=profile_data['username'],
                        communication_style=profile_data.get('communication_style', 'balanced'),
                        response_preference=profile_data.get('response_preference', 0.5),
                        topic_interests=profile_data.get('topic_interests', {}),
                        language_patterns=profile_data.get('language_patterns', []),
                        interaction_examples=examples,
                        last_updated=profile_data.get('last_updated')
                    )
                
                # Load meta-patterns
                for pattern_type, patterns in data.get('meta_patterns', {}).items():
                    self.meta_patterns[pattern_type] = defaultdict(int, patterns)
                
                logger.info(f"{self.bot_name}_profiles_loaded", extra={
                    'user_count': len(self.profiles)
                })
            except Exception as e:
                logger.error(f"{self.bot_name}_profile_load_error", extra={"error": str(e)})
    
    def save_profiles(self):
        """Save user profiles to disk."""
        try:
            profiles_data = {}
            for user_id, profile in self.profiles.items():
                examples_data = []
                for ex in profile.interaction_examples:
                    examples_data.append({
                        'message': ex.message,
                        'bot_response': ex.bot_response,
                        'user_reaction': ex.user_reaction,
                        'timestamp': ex.timestamp,
                        'context': ex.context
                    })
                
                profiles_data[str(user_id)] = {
                    'username': profile.username,
                    'communication_style': profile.communication_style,
                    'response_preference': profile.response_preference,
                    'topic_interests': profile.topic_interests,
                    'language_patterns': profile.language_patterns,
                    'interaction_examples': examples_data,
                    'last_updated': profile.last_updated
                }
            
            data = {
                'profiles': profiles_data,
                'meta_patterns': {
                    pattern_type: dict(patterns)
                    for pattern_type, patterns in self.meta_patterns.items()
                },
                'last_saved': datetime.now().isoformat()
            }
            
            with open(self.profile_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            logger.info(f"{self.bot_name}_profiles_saved")
        except Exception as e:
            logger.error(f"{self.bot_name}_profile_save_error", extra={"error": str(e)})
    
    def learn_from_interaction(
        self,
        user_id: int,
        username: str,
        message: str,
        bot_response: str,
        user_reaction: Optional[str] = None,
        context: Optional[Dict] = None
    ):
        """
        Learn from a single interaction (few-shot).
        Updates user profile quickly.
        """
        # Initialize profile if new user
        if user_id not in self.profiles:
            self.profiles[user_id] = UserProfile(
                user_id=user_id,
                username=username
            )
        
        profile = self.profiles[user_id]
        
        # Add example (keep only recent N examples for few-shot)
        example = UserExample(
            user_id=user_id,
            message=message,
            bot_response=bot_response,
            user_reaction=user_reaction,
            context=context or {}
        )
        profile.interaction_examples.append(example)
        
        # Keep only last 10 examples (few-shot learning)
        if len(profile.interaction_examples) > 10:
            profile.interaction_examples.pop(0)
        
        # Quick adaptation from examples
        self._adapt_communication_style(profile, message)
        self._adapt_topic_interests(profile, message)
        self._adapt_response_preference(profile, user_reaction)
        self._extract_language_patterns(profile, message)
        
        # Update meta-patterns
        self._update_meta_patterns(message, user_reaction)
        
        profile.last_updated = datetime.now().isoformat()
        
        # Save periodically
        if len(profile.interaction_examples) % 5 == 0:
            self.save_profiles()
    
    def _adapt_communication_style(self, profile: UserProfile, message: str):
        """Quickly adapt to user's communication style."""
        message_lower = message.lower()
        
        style_scores = {
            'casual': 0,
            'formal': 0,
            'technical': 0
        }
        
        for style, indicators in self.style_indicators.items():
            for indicator in indicators:
                if indicator in message_lower:
                    style_scores[style] += 1
        
        # Determine dominant style
        if max(style_scores.values()) > 0:
            dominant_style = max(style_scores, key=style_scores.get)
            profile.communication_style = dominant_style
        else:
            profile.communication_style = 'balanced'
    
    def _adapt_topic_interests(self, profile: UserProfile, message: str):
        """Quickly identify user's topic interests."""
        message_lower = message.lower()
        
        for topic, keywords in self.topic_keywords.items():
            for keyword in keywords:
                if keyword in message_lower:
                    if topic not in profile.topic_interests:
                        profile.topic_interests[topic] = 0.0
                    
                    # Increment interest score
                    profile.topic_interests[topic] += 0.2
                    
                    # Cap at 1.0
                    profile.topic_interests[topic] = min(1.0, profile.topic_interests[topic])
    
    def _adapt_response_preference(self, profile: UserProfile, user_reaction: Optional[str]):
        """Adapt response preference based on user reaction."""
        if user_reaction is None:
            return
        
        # Adjust preference quickly (meta-learning style)
        if user_reaction == 'positive':
            profile.response_preference = min(1.0, profile.response_preference + 0.1)
        elif user_reaction == 'negative':
            profile.response_preference = max(0.0, profile.response_preference - 0.15)
        # neutral doesn't change much
    
    def _extract_language_patterns(self, profile: UserProfile, message: str):
        """Extract common language patterns from user."""
        # Extract common phrases (2-3 words)
        words = message.lower().split()
        
        # Extract bigrams and trigrams
        patterns = []
        for i in range(len(words) - 1):
            bigram = f"{words[i]} {words[i+1]}"
            patterns.append(bigram)
        
        for i in range(len(words) - 2):
            trigram = f"{words[i]} {words[i+1]} {words[i+2]}"
            patterns.append(trigram)
        
        # Keep unique patterns
        for pattern in patterns:
            if pattern not in profile.language_patterns:
                profile.language_patterns.append(pattern)
        
        # Keep only top 20 patterns
        if len(profile.language_patterns) > 20:
            profile.language_patterns = profile.language_patterns[-20:]
    
    def _update_meta_patterns(self, message: str, user_reaction: Optional[str]):
        """Update global patterns learned across all users."""
        message_lower = message.lower()
        
        # Classify message type
        if any(word in message_lower for word in ['hi', 'hello', 'hey', 'sup']):
            pattern_type = 'greetings'
        elif '?' in message:
            pattern_type = 'questions'
        elif any(word in message_lower for word in ['thanks', 'thank you', 'thx']):
            pattern_type = 'thanks'
        elif any(word in message_lower for word in ['bad', 'wrong', 'error', 'broken']):
            pattern_type = 'complaints'
        else:
            return
        
        # Extract key phrase
        words = message_lower.split()[:5]  # First 5 words
        key_phrase = ' '.join(words)
        
        self.meta_patterns[pattern_type][key_phrase] += 1
    
    def get_personalized_context(self, user_id: int) -> Dict:
        """
        Get personalized context for user (from few examples).
        Returns context that can be used to personalize responses.
        """
        if user_id not in self.profiles:
            return {
                'style': 'balanced',
                'interests': [],
                'response_preference': 0.5,
                'is_new': True
            }
        
        profile = self.profiles[user_id]
        
        # Get top interests
        top_interests = sorted(
            profile.topic_interests.items(),
            key=lambda x: x[1],
            reverse=True
        )[:3]
        
        return {
            'style': profile.communication_style,
            'interests': [topic for topic, _ in top_interests],
            'response_preference': profile.response_preference,
            'language_patterns': profile.language_patterns[:5],
            'example_count': len(profile.interaction_examples),
            'is_new': len(profile.interaction_examples) < 3
        }
    
    def predict_user_reaction(self, user_id: int, proposed_response: str) -> Tuple[str, float]:
        """
        Predict how user will react to a proposed response.
        Uses few-shot learning from past examples.
        """
        if user_id not in self.profiles:
            return 'neutral', 0.5
        
        profile = self.profiles[user_id]
        
        # Analyze past examples
        positive_count = 0
        negative_count = 0
        total_with_reaction = 0
        
        for example in profile.interaction_examples:
            if example.user_reaction:
                total_with_reaction += 1
                if example.user_reaction == 'positive':
                    positive_count += 1
                elif example.user_reaction == 'negative':
                    negative_count += 1
        
        if total_with_reaction == 0:
            return 'neutral', 0.5
        
        # Check if proposed response matches user's style
        response_lower = proposed_response.lower()
        style_match = False
        
        if profile.communication_style == 'casual':
            style_match = any(word in response_lower for word in self.style_indicators['casual'][:3])
        elif profile.communication_style == 'formal':
            style_match = any(word in response_lower for word in self.style_indicators['formal'][:3])
        elif profile.communication_style == 'technical':
            style_match = any(word in response_lower for word in self.style_indicators['technical'][:3])
        
        # Predict based on style match and past reactions
        if positive_count > negative_count:
            if style_match:
                return 'positive', 0.8
            else:
                return 'positive', 0.6
        elif negative_count > positive_count:
            if style_match:
                return 'neutral', 0.5
            else:
                return 'negative', 0.7
        else:
            return 'neutral', 0.5
    
    def get_best_response_template(self, user_id: int, message_type: str) -> Optional[str]:
        """
        Get best response template based on few-shot learning.
        Uses successful past examples.
        """
        if user_id not in self.profiles:
            return None
        
        profile = self.profiles[user_id]
        
        # Find examples with positive reactions
        successful_responses = []
        for example in profile.interaction_examples:
            if example.user_reaction == 'positive':
                successful_responses.append(example.bot_response)
        
        if not successful_responses:
            return None
        
        # Return most recent successful response as template
        return successful_responses[-1]
    
    def get_meta_insights(self) -> Dict:
        """Get insights learned across all users (meta-learning)."""
        total_users = len(self.profiles)
        
        # Aggregate communication styles
        style_distribution = defaultdict(int)
        for profile in self.profiles.values():
            style_distribution[profile.communication_style] += 1
        
        # Most common patterns
        common_patterns = {}
        for pattern_type, patterns in self.meta_patterns.items():
            if patterns:
                top_pattern = max(patterns.items(), key=lambda x: x[1])
                common_patterns[pattern_type] = top_pattern[0]
        
        return {
            'total_users': total_users,
            'style_distribution': dict(style_distribution),
            'common_patterns': common_patterns,
            'avg_examples_per_user': sum(
                len(p.interaction_examples) for p in self.profiles.values()
            ) / total_users if total_users > 0 else 0
        }
    
    def export_user_profile(self, user_id: int) -> Optional[Dict]:
        """Export full user profile."""
        if user_id not in self.profiles:
            return None
        
        profile = self.profiles[user_id]
        
        return {
            'user_id': profile.user_id,
            'username': profile.username,
            'communication_style': profile.communication_style,
            'response_preference': profile.response_preference,
            'topic_interests': profile.topic_interests,
            'language_patterns': profile.language_patterns,
            'total_interactions': len(profile.interaction_examples),
            'last_updated': profile.last_updated
        }


# Factory function
def create_few_shot_learner(bot_name: str, storage_path: str = "bot_memory") -> FewShotLearner:
    """Create a few-shot learning system."""
    return FewShotLearner(bot_name, storage_path)
