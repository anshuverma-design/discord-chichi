"""
Test script to demonstrate the fatherly response feature.
This shows how the bot generates personalized, caring responses in different languages.

Usage:
  python test_fatherly_response.py
"""

import sys
import os

# Add src to path
BASE_DIR = os.path.dirname(__file__)
SRC = os.path.join(BASE_DIR, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from guardian.gemini_client import generate_fatherly_response
from dotenv import load_dotenv

load_dotenv()


def test_fatherly_responses():
    """Test the fatherly response generation with different scenarios."""
    api_key = os.getenv("GEMINI_API_KEY", "")
    
    if not api_key:
        print("❌ GEMINI_API_KEY not found in .env file")
        return
    
    # Test scenarios in different languages
    scenarios = [
        {
            "message": "You're such an idiot!",
            "reasons": ["abuse", "harassment"],
            "language": "en",
            "penalty": 10,
            "hearts_now": 40,
        },
        {
            "message": "Tú eres un estúpido",
            "reasons": ["abuse", "profanity"],
            "language": "es",
            "penalty": 10,
            "hearts_now": 35,
        },
        {
            "message": "तुम बेवकूफ हो",
            "reasons": ["abuse"],
            "language": "hi",
            "penalty": 10,
            "hearts_now": 30,
        },
        {
            "message": "This is f***ing terrible",
            "reasons": ["profanity"],
            "language": "en",
            "penalty": 10,
            "hearts_now": 25,
        },
    ]
    
    print("\n" + "="*80)
    print("🧑 Discord Guardian - Fatherly Response Test")
    print("="*80 + "\n")
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"Scenario {i}:")
        print(f"  Message: \"{scenario['message']}\"")
        print(f"  Reasons: {', '.join(scenario['reasons'])}")
        print(f"  Language: {scenario['language']}")
        print(f"  Penalty: {scenario['penalty']}❤️")
        print(f"  Remaining Hearts: {scenario['hearts_now']}❤️")
        print("\n  Generating fatherly response...")
        
        try:
            response = generate_fatherly_response(
                api_key,
                scenario["message"],
                scenario["reasons"],
                scenario["language"],
                scenario["penalty"],
                scenario["hearts_now"]
            )
            
            print(f"\n  ✅ Bot Response:\n  \"{response}\"\n")
        except Exception as e:
            print(f"\n  ❌ Error: {e}\n")
        
        print("-" * 80 + "\n")


if __name__ == "__main__":
    print("\n🚀 Testing Discord Guardian Fatherly Response System\n")
    test_fatherly_responses()
    print("✨ Test complete!\n")
