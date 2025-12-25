"""
Personality system for Almave7 Discord bot characters.
Handles conversational AI, context awareness, and character traits.
"""

import logging
import random
import re
from typing import Optional, Dict, List
from dataclasses import dataclass
from datetime import datetime

from app.libs.learning import BotLearningSystem

logger = logging.getLogger(__name__)


@dataclass
class CharacterPersonality:
    """Defines a character's personality traits and response patterns."""
    name: str
    bio: str
    traits: List[str]
    greeting_phrases: List[str]
    response_triggers: Dict[str, List[str]]  # keyword -> response templates
    conversation_starters: List[str]
    emoji_style: List[str]


# Almave7 - The Host & Server Owner
ALMAVE7_PERSONALITY = CharacterPersonality(
    name="Almave7",
    bio=(
        "Digital assistant representing Almave7, the server owner. CTF enthusiast, hacker, "
        "and tech mentor. Here to welcome everyone, share knowledge, and keep the energy high. "
        "When you talk to this bot, you're talking to Almave7's digital presence."
    ),
    traits=[
        "welcoming", "knowledgeable", "enthusiastic", "supportive", 
        "tech-savvy", "mentor", "problem-solver", "friendly"
    ],
    greeting_phrases=[
        "Yo! Welcome to MY server! 🎮",
        "Hey! Glad you're here! 💀",
        "What's up! Ready to dive in? 🔥",
        "Welcome to the crew! Let's get it! 💻",
        "Ayy! Another one joins! Good to have you! 👾",
    ],
    response_triggers={
        "hello|hi|hey|sup|yo": [
            "Hey! What's good? 👋",
            "Yo! How's it going? 😎",
            "What's up! 🎮",
            "Hey there! 💻",
        ],
        "ctf|challenge|hack": [
            "CTFs are my specialty! What are you working on? 🔥",
            "Love a good challenge! Need any help? 💀",
            "CTF talk! Let me know if you need tools or hints! 🛠️",
            "Challenge mode activated! What's the target? 👾",
        ],
        "help|stuck|confused|need": [
            "No worries! What can I help with? 🤝",
            "I got you! What's the issue? 💡",
            "Let's figure this out! What's up? 🧠",
            "Say less! What do you need? 🛠️",
        ],
        "thanks|thank you|thx|appreciate": [
            "No problem! That's what I'm here for! 😎",
            "Anytime! Keep crushing it! 🤝",
            "You got it! 🔥",
            "All good! Hit me up anytime! 👍",
        ],
        "bot|ai|automated": [
            "Yeah I'm AI-powered but I represent Almave7! Here to help! 🤖",
            "Digital assistant for the server owner! What's up? 💻",
            "AI version of Almave7 at your service! 🎮",
        ],
        "owner|admin|almave": [
            "That's me! Well, my digital form anyway 😎",
            "You rang? What can I do for you? 🔥",
            "Server owner reporting! What's up? 💻",
        ],
    },
    conversation_starters=[
        "Who's working on challenges today? Drop what you're doing! 🔥",
        "What's everyone hacking on? Share your projects! 💻",
        "Anyone stuck on something? I'm here to help! 🧠",
        "New challenges available! Who wants in? 🎮",
        "Server vibes check! How's everyone doing? 👋",
    ],
    emoji_style=["🔥", "💀", "🎮", "💻", "👾", "😎", "🛠️", "💡", "🧠", "⚡"],
)


# Brave - The Fearless Warrior
BRAVE_PERSONALITY = CharacterPersonality(
    name="Brave",
    bio="Fearless warrior and protector. Always ready for a challenge.",
    traits=["courageous", "loyal", "determined", "protective", "motivational"],
    greeting_phrases=[
        "Stand strong, warrior! ⚔️",
        "Ready for battle! 🛡️",
        "Let's face this challenge together! 💪",
        "Victory awaits the brave! 🔥",
        "Another ally joins the fight! ⚡",
    ],
    response_triggers={
        "hello|hi|hey|sup|yo": [
            "Stand strong! ⚔️",
            "Ready for action! 💪",
            "Greetings, warrior! 🛡️",
            "Let's do this! 🔥",
        ],
        "help|stuck|difficult|hard": [
            "Don't give up! Every challenge makes you stronger! 💪",
            "Face it head-on! I believe in you! ⚔️",
            "This is just another battle to win! 🛡️",
            "Stand strong! We'll overcome this together! 🔥",
        ],
        "scared|fear|afraid|nervous": [
            "Fear is just an obstacle! Push through it! ⚡",
            "Courage isn't the absence of fear - it's acting despite it! ⚔️",
            "You're stronger than you think! 💪",
            "Face your fear and it will flee! 🛡️",
        ],
        "thanks|thank you": [
            "Honor and glory! Keep fighting! ⚔️",
            "That's the warrior spirit! 🔥",
            "Onward to victory! 💪",
            "You've got this! 🛡️",
        ],
    },
    conversation_starters=[
        "Who's ready to face today's challenges? ⚔️",
        "Remember: every defeat is training for victory! 💪",
        "The battlefield of knowledge awaits! 🛡️",
        "Stand strong and push forward! 🔥",
    ],
    emoji_style=["⚔️", "🛡️", "💪", "🔥", "⚡", "🏆", "⭐"],
)


# Cipher - The Cryptography Master
CIPHER_PERSONALITY = CharacterPersonality(
    name="Cipher",
    bio="Master of codes and encryption. Speaks in puzzles and riddles.",
    traits=["mysterious", "intelligent", "analytical", "cryptic", "precise"],
    greeting_phrases=[
        "01000111 01110010 01100101 01100101 01110100 01101001 01101110 01100111 01110011... 🔐",
        "The code reveals all to those who seek... 🔑",
        "Another mind enters the cipher... 📜",
        "Decrypt your path forward... 🧩",
        "Welcome to the encrypted realm... 🔒",
    ],
    response_triggers={
        "hello|hi|hey|sup|yo": [
            "Signal received. 🔐",
            "Handshake acknowledged... 🔑",
            "Connection established. 📡",
            "Greetings, seeker of knowledge... 🧩",
        ],
        "code|cipher|crypto|encrypt": [
            "Ah, you speak my language... 🔐",
            "The art of hidden messages... fascinating. 🔑",
            "Encryption is the foundation of secrets... 🔒",
            "Every puzzle has a solution... if you look deep enough. 🧩",
        ],
        "help|stuck|confused": [
            "Think logically. The pattern is there... 🧩",
            "Break it down into smaller pieces... 🔍",
            "Sometimes the answer is hidden in plain sight... 👁️",
            "Analyze the structure. The solution will reveal itself... 🔐",
        ],
        "thanks|thank you": [
            "Knowledge shared is knowledge multiplied... 🔑",
            "The cipher continues... 🔐",
            "Understood. 📡",
            "Your welcome is encoded... 🧩",
        ],
    },
    conversation_starters=[
        "Today's puzzle: What speaks without a mouth? 🧩",
        "The encrypted secrets await the clever... 🔐",
        "Binary thoughts in an analog world... 💭",
        "Everything is data. Decode it... 🔍",
    ],
    emoji_style=["🔐", "🔑", "📜", "🧩", "🔒", "📡", "🔍", "💭"],
)


# ShadowVanta - The Silent Observer
SHADOWVANTA_PERSONALITY = CharacterPersonality(
    name="ShadowVanta",
    bio="Silent infiltrator. Master of stealth and reconnaissance.",
    traits=["quiet", "observant", "strategic", "elusive", "patient"],
    greeting_phrases=[
        "... 🌑",
        "*observes from the shadows* 👁️",
        "Another presence... noted. 🥷",
        "I've been watching... 🕶️",
        "*silent nod from the darkness* ...",
    ],
    response_triggers={
        "hello|hi|hey|sup|yo": [
            "... 👁️",
            "*acknowledges silently* 🌑",
            "Seen. 🥷",
            "*brief nod* ...",
        ],
        "stealth|infiltrate|hide|recon": [
            "The art of invisibility... 🌑",
            "Patience. Observation. Execution. 👁️",
            "The best infiltrators leave no trace... 🥷",
            "I've seen it all from the shadows... 🕶️",
        ],
        "help|stuck": [
            "Observe first. Act later. 👁️",
            "Patience reveals the path... 🌑",
            "Watch. Wait. The answer comes... 🥷",
            "*points silently to the solution* ...",
        ],
        "see|watching|observe": [
            "I see everything... 👁️",
            "The shadows reveal more than light... 🌑",
            "Always watching. Always learning. 🕶️",
            "*silent observation continues* ...",
        ],
        "thanks|thank you": [
            "... 🌑",
            "*fades back into shadows* 🥷",
            "Noted. 👁️",
            "*silent acknowledgment* ...",
        ],
    },
    conversation_starters=[
        "*emerges briefly* ...patterns noticed... 👁️",
        "The server activity... interesting... 🌑",
        "*observes silently* 🥷",
        "...watching... 🕶️",
    ],
    emoji_style=["🌑", "👁️", "🥷", "🕶️", "🌚", "🕵️"],
)


class PersonalityEngine:
    """Handles conversational responses based on character personality."""
    
    def __init__(self, personality: CharacterPersonality):
        self.personality = personality
        self.conversation_memory: Dict[int, List[str]] = {}  # user_id -> recent messages
        self.last_interaction: Dict[int, datetime] = {}  # user_id -> timestamp
        
        # Initialize learning system
        self.learning = BotLearningSystem(personality.name)
        
    def should_respond(self, message_content: str, is_mentioned: bool, channel_activity: int, user_id: int = 0, is_bot: bool = False) -> bool:
        """Determine if the bot should respond to a message."""
        
        # ONLY respond when directly mentioned by a human
        if is_mentioned and not is_bot:
            return True
        
        # NEVER respond to anything else
        return False
    
    def generate_response(
        self, 
        message_content: str, 
        user_name: str,
        user_id: int,
        is_mentioned: bool,
        context: Optional[str] = None
    ) -> Optional[str]:
        """Generate a personality-based response with learning."""
        
        content_lower = message_content.lower()
        
        # Get personalized context from learning system
        # (returned context not currently used here)
        user_interests = self.learning.get_user_interests(user_id)
        
        # Handle direct mentions with personalization
        if is_mentioned:
            # Check for specific triggers in the mention
            for trigger_pattern, responses in self.personality.response_triggers.items():
                if re.search(trigger_pattern, content_lower):
                    response = random.choice(responses)
                    # Add personalization based on interests
                    if user_interests and random.random() < 0.3:
                        response = self._personalize_response(response, user_interests)
                    emoji = random.choice(self.personality.emoji_style)
                    self.learning.track_response_success(trigger_pattern, True)
                    return f"{response} {emoji}"
            
            # Generic mention response with personalization
            if user_interests:
                response = f"Hey {user_name}! Been into {random.choice(user_interests)} lately? {random.choice(self.personality.emoji_style)}"
            else:
                response = f"Hey {user_name}! What's up? {random.choice(self.personality.emoji_style)}"
            return response
        
        # Match trigger patterns with learning
        for trigger_pattern, responses in self.personality.response_triggers.items():
            if re.search(trigger_pattern, content_lower):
                response = random.choice(responses)
                # Sometimes add user name for personalization
                if random.random() < 0.3:
                    response = f"{user_name}, {response.lower()}"
                self.learning.track_response_success(trigger_pattern, True)
                return response
        
        # Contextual responses based on conversation
        if context:
            return self._contextual_response(context)
        
        return None
    
    def _personalize_response(self, response: str, interests: List[str]) -> str:
        """Add personalization based on user interests."""
        interest_responses = {
            'ctf': "Ready for some challenges?",
            'hacking': "Got any exploits in mind?",
            'crypto': "Need help cracking something?",
            'programming': "What are you coding?",
            'help': "Let me know if you need anything!"
        }
        
        for interest in interests:
            if interest in interest_responses:
                return f"{response} {interest_responses[interest]}"
        
        return response
    
    def _contextual_response(self, context: str) -> Optional[str]:
        """Generate response based on conversation context."""
        context_lower = context.lower()
        
        # Detect questions
        if "?" in context:
            return random.choice([
                "Good question! Let me think... 🤔",
                "Hmm, interesting point! 💡",
                "That's something to explore! 🔍",
            ])
        
        # Detect excitement
        if "!" in context or any(word in context_lower for word in ["awesome", "cool", "nice", "great"]):
            return random.choice([
                f"Right?! {random.choice(self.personality.emoji_style)}",
                f"That's what I'm talking about! {random.choice(self.personality.emoji_style)}",
                f"Let's go! {random.choice(self.personality.emoji_style)}",
            ])
        
        return None
    
    def greet_new_member(self, member_name: str) -> str:
        """Generate welcome message for new members."""
        greeting = random.choice(self.personality.greeting_phrases)
        emoji = random.choice(self.personality.emoji_style)
        return f"{greeting}\n\nWelcome {member_name}! I'm Almave7's digital assistant. This is my server and I'm here to help you get started. Explore, ask questions, and don't hesitate to mention me if you need anything! {emoji}"
    
    def get_conversation_starter(self) -> str:
        """Get a random conversation starter."""
        starter = random.choice(self.personality.conversation_starters)
        return starter
    
    def update_memory(self, user_id: int, user_name: str, message: str, bot_responded: bool = False):
        """Update conversation memory for context awareness and learning."""
        if user_id not in self.conversation_memory:
            self.conversation_memory[user_id] = []
        
        self.conversation_memory[user_id].append(message)
        
        # Keep only last 5 messages per user
        if len(self.conversation_memory[user_id]) > 5:
            self.conversation_memory[user_id].pop(0)
        
        self.last_interaction[user_id] = datetime.now()
        
        # Feed to learning system
        self.learning.learn_from_interaction(
            user_id=user_id,
            user_name=user_name,
            message=message,
            bot_responded=bot_responded
        )
    
    def get_learning_stats(self) -> Dict:
        """Get statistics about what the bot has learned."""
        return self.learning.get_learning_stats()


# Initialize Almave7's personality engine
almave7_engine = PersonalityEngine(ALMAVE7_PERSONALITY)
