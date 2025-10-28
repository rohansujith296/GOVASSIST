import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import requests
import time
from langchain.llms.base import LLM
from typing import Optional, List, Any
import logging

# Now import from config
from config.settings import GROQ_API_KEY, GROQ_MODEL, TEMPERATURE, MAX_NEW_TOKENS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
class GroqLLM(LLM):
    """Groq API LLM - Fast and Reliable"""
    
    api_key: str = GROQ_API_KEY
    model_name: str = GROQ_MODEL
    api_url: str = "https://api.groq.com/openai/v1/chat/completions"
    headers: dict = {}
    
    class Config:
        """Pydantic configuration"""
        arbitrary_types_allowed = True
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Verify API key format
        if not self.api_key or not self.api_key.startswith("gsk_"):
            raise ValueError("Invalid Groq API key! Must start with 'gsk_'")
        
        # Set headers
        object.__setattr__(self, 'headers', {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        })
        
        logger.info(f"✅ Initialized Groq LLM")
        logger.info(f"   Model: {self.model_name}")
        logger.info(f"   API Key: {self.api_key[:25]}...")
    
    def _call(
        self,
        prompt: str,
        stop: Optional[List[str]] = None,
        run_manager: Optional[Any] = None,
        **kwargs
    ) -> str:
        """Generate response using Groq API"""
        
        payload = {
            "model": self.model_name,
            "messages": [
                {
                    "role": "system",
                    "content": "You are a helpful AI assistant for government employees. Provide clear, accurate, and professional responses."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": TEMPERATURE,
            "max_tokens": MAX_NEW_TOKENS,
            "top_p": 0.9,
            "stream": False
        }
        
        max_retries = 3
        retry_delay = 2
        
        for attempt in range(max_retries):
            try:
                logger.info(f"🤖 Calling Groq API (attempt {attempt + 1}/{max_retries})...")
                logger.info(f"   Model: {self.model_name}")
                
                response = requests.post(
                    self.api_url,
                    headers=self.headers,
                    json=payload,
                    timeout=30
                )
                
                logger.info(f"   Status: {response.status_code}")
                
                # SUCCESS
                if response.status_code == 200:
                    result = response.json()
                    
                    # Extract response
                    if "choices" in result and len(result["choices"]) > 0:
                        generated_text = result["choices"][0]["message"]["content"]
                        
                        # Log token usage
                        if "usage" in result:
                            usage = result["usage"]
                            logger.info(f"   Tokens: {usage.get('total_tokens', 'N/A')}")
                        
                        logger.info(f"✅ Response received ({len(generated_text)} chars)")
                        return generated_text.strip()
                    else:
                        logger.error("   ❌ Unexpected response format")
                        logger.error(f"   Response: {result}")
                        return "I apologize, but I received an unexpected response format."
                
                # RATE LIMIT
                elif response.status_code == 429:
                    logger.warning("   ⚠️ Rate limit hit, waiting...")
                    error_data = response.json()
                    logger.warning(f"   Error: {error_data.get('error', {}).get('message', 'Unknown')}")
                    
                    if attempt < max_retries - 1:
                        time.sleep(retry_delay * 2)
                        retry_delay *= 2
                        continue
                    
                    return "Rate limit exceeded. Please wait a moment and try again."
                
                # AUTHENTICATION ERROR
                elif response.status_code == 401:
                    logger.error("   ❌ 401 UNAUTHORIZED - Invalid API key")
                    error_data = response.json()
                    logger.error(f"   Error: {error_data}")
                    return "❌ Invalid Groq API key. Please check your .env file. Get a new key at: https://console.groq.com/keys"
                
                # BAD REQUEST
                elif response.status_code == 400:
                    logger.error("   ❌ 400 BAD REQUEST")
                    error_data = response.json()
                    error_msg = error_data.get("error", {}).get("message", "Unknown error")
                    logger.error(f"   Error: {error_msg}")
                    return f"Request error: {error_msg}"
                
                # OTHER ERRORS
                else:
                    logger.error(f"   ❌ HTTP {response.status_code}")
                    try:
                        error_data = response.json()
                        error_msg = error_data.get("error", {}).get("message", response.text)
                        logger.error(f"   Error: {error_msg}")
                    except:
                        logger.error(f"   Response: {response.text[:500]}")
                    
                    if attempt < max_retries - 1:
                        time.sleep(retry_delay)
                        continue
                    
                    return f"API Error ({response.status_code}). Please try again."
            
            except requests.exceptions.Timeout:
                logger.error("   ⏱️ Request timeout")
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    continue
                return "Request timed out. Please try again."
            
            except requests.exceptions.ConnectionError:
                logger.error("   🔌 Connection error")
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    continue
                return "Cannot connect to Groq API. Check your internet connection."
            
            except Exception as e:
                logger.error(f"   ❌ Unexpected error: {e}")
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    continue
                return f"Error: {str(e)}"
        
        return "Service unavailable after multiple attempts. Please try again later."
    
    @property
    def _llm_type(self) -> str:
        return "groq"
    
    @property
    def _identifying_params(self) -> dict:
        """Return identifying parameters"""
        return {
            "model_name": self.model_name,
            "api_url": self.api_url,
            "temperature": TEMPERATURE,
            "max_tokens": MAX_NEW_TOKENS
        }


# Singleton instance
_llm_instance = None

def get_llm():
    """Get or create LLM instance"""
    global _llm_instance
    if _llm_instance is None:
        logger.info("🔧 Creating new Groq LLM instance...")
        _llm_instance = GroqLLM()
    return _llm_instance


def test_llm():
    """Test Groq API connection"""
    print("\n" + "="*70)
    print("TESTING GROQ API")
    print("="*70 + "\n")
    
    try:
        llm = get_llm()
        
        # Test 1: Simple math
        print("📝 Test 1: Simple question")
        response1 = llm._call("What is 2+2? Answer in one sentence.")
        print(f"💬 Response: {response1}\n")
        
        if "❌" in response1 or "Error" in response1:
            print("❌ TEST 1 FAILED\n")
            return False
        
        # Test 2: Government policy question
        print("📝 Test 2: Government context")
        response2 = llm._call("What are typical HR policies in government organizations? Answer in 2 sentences.")
        print(f"💬 Response: {response2}\n")
        
        if "❌" in response2 or "Error" in response2:
            print("❌ TEST 2 FAILED\n")
            return False
        
        print("✅ ALL TESTS PASSED!")
        print("="*70 + "\n")
        return True
        
    except Exception as e:
        print(f"❌ TEST FAILED: {e}\n")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    test_llm()