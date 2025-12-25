"""
ICML-Inspired Adaptive Learning System
Uses Thompson Sampling (Multi-Armed Bandit) for optimal response rate tuning.
Implements online learning algorithms to prevent bot spam while maintaining engagement.
"""

import json
import logging
import numpy as np
from datetime import datetime
from pathlib import Path
from typing import Dict, Tuple, Optional
from dataclasses import dataclass
from collections import defaultdict

logger = logging.getLogger(__name__)


@dataclass
class BanditArm:
    """Represents one response strategy (arm) in the multi-armed bandit."""
    name: str
    alpha: float = 1.0  # Success count (Beta distribution parameter)
    beta: float = 1.0   # Failure count (Beta distribution parameter)
    total_pulls: int = 0
    
    @property
    def success_rate(self) -> float:
        """Estimated success rate."""
        return self.alpha / (self.alpha + self.beta)
    
    def sample(self) -> float:
        """Sample from Beta distribution (Thompson Sampling)."""
        return np.random.beta(self.alpha, self.beta)
    
    def update(self, reward: bool):
        """Update distribution based on outcome."""
        self.total_pulls += 1
        if reward:
            self.alpha += 1
        else:
            self.beta += 1


class AdaptiveResponseEngine:
    """
    Uses Thompson Sampling to automatically learn optimal response rates.
    Prevents bot spam by balancing exploration and exploitation.
    """
    
    def __init__(self, bot_name: str, storage_path: str = "bot_memory"):
        self.bot_name = bot_name
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(exist_ok=True)
        
        self.bandit_file = self.storage_path / f"{bot_name}_bandit.json"
        
        # Define response strategies (arms)
        self.arms: Dict[str, BanditArm] = {
            'aggressive': BanditArm('aggressive'),    # High response rate
            'moderate': BanditArm('moderate'),         # Medium response rate
            'conservative': BanditArm('conservative'), # Low response rate
            'silent': BanditArm('silent'),            # Minimal responses
        }
        
        # Response rate thresholds for each strategy
        self.strategy_thresholds = {
            'aggressive': 0.40,   # 40% chance to respond
            'moderate': 0.20,     # 20% chance to respond
            'conservative': 0.08, # 8% chance to respond
            'silent': 0.02,       # 2% chance to respond
        }
        
        # Contextual features
        self.recent_responses = defaultdict(list)  # channel_id -> [timestamps]
        self.spam_score = defaultdict(float)       # channel_id -> spam_score
        
        # Load existing bandit state
        self.load_bandit()
        
    def load_bandit(self):
        """Load bandit state from disk."""
        if self.bandit_file.exists():
            try:
                with open(self.bandit_file, 'r') as f:
                    data = json.load(f)
                
                for name, arm_data in data.get('arms', {}).items():
                    if name in self.arms:
                        self.arms[name].alpha = arm_data['alpha']
                        self.arms[name].beta = arm_data['beta']
                        self.arms[name].total_pulls = arm_data['total_pulls']
                
                logger.info(f"{self.bot_name}_bandit_loaded", extra={
                    'strategies': len(self.arms),
                    'total_pulls': sum(arm.total_pulls for arm in self.arms.values())
                })
            except Exception as e:
                logger.error(f"{self.bot_name}_bandit_load_error", extra={"error": str(e)})
    
    def save_bandit(self):
        """Save bandit state to disk."""
        try:
            data = {
                'arms': {
                    name: {
                        'alpha': arm.alpha,
                        'beta': arm.beta,
                        'total_pulls': arm.total_pulls,
                        'success_rate': arm.success_rate
                    }
                    for name, arm in self.arms.items()
                },
                'last_updated': datetime.now().isoformat()
            }
            
            with open(self.bandit_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            logger.info(f"{self.bot_name}_bandit_saved")
        except Exception as e:
            logger.error(f"{self.bot_name}_bandit_save_error", extra={"error": str(e)})
    
    def select_strategy(self, context: Optional[Dict] = None) -> Tuple[str, float]:
        """
        Select response strategy using Thompson Sampling.
        Returns: (strategy_name, response_probability)
        """
        # Sample from each arm's Beta distribution
        samples = {name: arm.sample() for name, arm in self.arms.items()}
        
        # Select arm with highest sample (Thompson Sampling)
        selected_strategy = max(samples, key=samples.get)
        response_probability = self.strategy_thresholds[selected_strategy]
        
        # Adjust based on context
        if context:
            response_probability = self._adjust_for_context(
                response_probability, 
                context
            )
        
        return selected_strategy, response_probability
    
    def _adjust_for_context(self, base_prob: float, context: Dict) -> float:
        """Adjust response probability based on contextual features."""
        prob = base_prob
        
        # Reduce if channel is getting spammy
        channel_id = context.get('channel_id')
        if channel_id:
            spam = self.spam_score.get(channel_id, 0.0)
            prob *= (1.0 - spam)  # Reduce by spam percentage
        
        # Increase if user is mentioned
        if context.get('is_mentioned', False):
            prob = 1.0  # Always respond to mentions
        
        # Increase if user is new
        if context.get('is_new_user', False):
            prob *= 1.5  # More welcoming to new users
        
        # Decrease if bot recently responded
        if channel_id and self._recently_responded(channel_id):
            prob *= 0.3  # Much less likely if just responded
        
        return min(1.0, max(0.0, prob))
    
    def _recently_responded(self, channel_id: str, window_seconds: int = 30) -> bool:
        """Check if bot responded recently in this channel."""
        if channel_id not in self.recent_responses:
            return False
        
        recent = self.recent_responses[channel_id]
        if not recent:
            return False
        
        last_response = recent[-1]
        time_diff = (datetime.now() - last_response).total_seconds()
        
        return time_diff < window_seconds
    
    def should_respond(
        self, 
        message: str,
        is_mentioned: bool = False,
        is_bot: bool = False,
        channel_id: str = "default",
        user_id: Optional[int] = None,
        is_new_user: bool = False
    ) -> bool:
        """
        Decide if bot should respond using adaptive learning.
        
        Args:
            message: Message content
            is_mentioned: Bot was directly mentioned
            is_bot: Message is from another bot
            channel_id: Channel identifier
            user_id: User identifier
            is_new_user: User is new to server
            
        Returns:
            True if bot should respond
        """
        # Never respond to bots
        if is_bot:
            return False
        
        # Always respond to mentions
        if is_mentioned:
            return True
        
        # Build context
        context = {
            'channel_id': channel_id,
            'is_mentioned': is_mentioned,
            'is_new_user': is_new_user,
            'message_length': len(message),
        }
        
        # Select strategy and get probability
        strategy, prob = self.select_strategy(context)
        
        # Make probabilistic decision
        should_respond = np.random.random() < prob
        
        # Log decision for learning
        if should_respond:
            self._record_response(channel_id)
        
        logger.debug(f"{self.bot_name}_response_decision", extra={
            'strategy': strategy,
            'probability': prob,
            'decision': should_respond,
            'channel': channel_id
        })
        
        return should_respond
    
    def _record_response(self, channel_id: str):
        """Record that bot responded in this channel."""
        self.recent_responses[channel_id].append(datetime.now())
        
        # Keep only last 10 responses
        if len(self.recent_responses[channel_id]) > 10:
            self.recent_responses[channel_id].pop(0)
    
    def update_strategy_outcome(
        self, 
        strategy: str, 
        success: bool,
        feedback_type: str = "engagement"
    ):
        """
        Update strategy based on outcome.
        
        Args:
            strategy: Strategy name that was used
            success: Whether response was successful
            feedback_type: Type of feedback (engagement, reaction, reply, etc.)
        """
        if strategy in self.arms:
            self.arms[strategy].update(success)
            
            logger.info(f"{self.bot_name}_strategy_updated", extra={
                'strategy': strategy,
                'success': success,
                'feedback': feedback_type,
                'new_rate': self.arms[strategy].success_rate
            })
            
            # Save periodically
            total_pulls = sum(arm.total_pulls for arm in self.arms.values())
            if total_pulls % 20 == 0:
                self.save_bandit()
    
    def calculate_spam_score(self, channel_id: str) -> float:
        """
        Calculate spam score for channel based on bot response frequency.
        Score ranges from 0.0 (no spam) to 1.0 (heavy spam).
        """
        if channel_id not in self.recent_responses:
            return 0.0
        
        recent = self.recent_responses[channel_id]
        if len(recent) < 3:
            return 0.0
        
        # Calculate response rate (responses per minute)
        time_span = (recent[-1] - recent[0]).total_seconds() / 60.0
        if time_span == 0:
            return 1.0  # Multiple responses in same second = spam
        
        response_rate = len(recent) / time_span
        
        # Score: 0-2 responses/min = low, 2-5 = medium, 5+ = high
        if response_rate < 2:
            score = 0.0
        elif response_rate < 5:
            score = (response_rate - 2) / 3  # 0.0 to 1.0
        else:
            score = 1.0
        
        self.spam_score[channel_id] = score
        return score
    
    def get_strategy_stats(self) -> Dict:
        """Get statistics about strategy performance."""
        stats = {}
        for name, arm in self.arms.items():
            stats[name] = {
                'success_rate': arm.success_rate,
                'total_uses': arm.total_pulls,
                'confidence': arm.alpha + arm.beta,  # Higher = more confident
                'response_threshold': self.strategy_thresholds[name]
            }
        
        # Find best strategy
        best_strategy = max(
            self.arms.items(),
            key=lambda x: x[1].success_rate if x[1].total_pulls > 5 else 0
        )
        stats['recommended_strategy'] = best_strategy[0]
        
        return stats
    
    def reset_channel_spam(self, channel_id: str):
        """Reset spam tracking for a channel."""
        if channel_id in self.recent_responses:
            self.recent_responses[channel_id].clear()
        if channel_id in self.spam_score:
            self.spam_score[channel_id] = 0.0


class SemanticSimilarity:
    """
    Simple semantic similarity for context understanding.
    Upgradeable to sentence transformers for better results.
    """
    
    def __init__(self):
        # Common conversation patterns
        self.patterns = {
            'greeting': ['hello', 'hi', 'hey', 'sup', 'yo', 'greetings', 'howdy'],
            'question': ['what', 'how', 'why', 'when', 'where', 'who', 'can', 'could', 'would'],
            'help_request': ['help', 'stuck', 'confused', 'problem', 'issue', 'error'],
            'thanks': ['thanks', 'thank you', 'thx', 'appreciate', 'grateful'],
            'ctf': ['ctf', 'challenge', 'flag', 'hack', 'exploit', 'vulnerability'],
        }
    
    def classify_intent(self, message: str) -> str:
        """Classify message intent."""
        message_lower = message.lower()
        
        for intent, keywords in self.patterns.items():
            if any(keyword in message_lower for keyword in keywords):
                return intent
        
        return 'general'
    
    def is_conversation_continuation(
        self, 
        message: str, 
        recent_messages: list
    ) -> bool:
        """Check if message is continuing an existing conversation."""
        if not recent_messages:
            return False
        
        message_words = set(message.lower().split())
        
        # Check overlap with recent messages
        for recent in recent_messages[-3:]:  # Last 3 messages
            recent_words = set(recent.lower().split())
            overlap = len(message_words & recent_words)
            
            # Significant overlap suggests continuation
            if overlap >= 2:
                return True
        
        return False


# Factory function for easy integration
def create_adaptive_engine(bot_name: str, storage_path: str = "bot_memory") -> AdaptiveResponseEngine:
    """Create an adaptive learning engine for a bot."""
    return AdaptiveResponseEngine(bot_name, storage_path)
