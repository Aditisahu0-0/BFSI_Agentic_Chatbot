import os
import hashlib
from typing import Optional
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

class HybridAIAgent:
    """
    Hybrid AI Agent with multi-provider failover and caching
    Primary: Groq (fastest, 14k requests/day free)
    Fallback: Google Gemini (if you add the key)
    Caching: In-memory (upgrade to Redis for production)
    """
    
    def __init__(self):
        # Initialize Groq client
        self.groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        
        # In-memory cache (use Redis/Upstash in production)
        self.cache = {}
        
        # Gemini as fallback (optional)
        self.gemini_available = False
        try:
            from google import genai
            gemini_key = os.getenv("GEMINI_API_KEY")
            if gemini_key and gemini_key != "your_gemini_key_here_optional":
                self.gemini_client = genai.Client(api_key=gemini_key)
                self.gemini_available = True
                print("[INFO] Gemini fallback enabled")
        except Exception as e:
            print(f"[INFO] Gemini not available: {e}")
        
        print("[INFO] Hybrid AI Agent initialized with Groq")
    
    def get_cache_key(self, prompt: str, system_prompt: str) -> str:
        """Generate cache key from prompts"""
        combined = f"{system_prompt}:{prompt}"
        return hashlib.md5(combined.lower().encode()).hexdigest()
    
    def get_cached_response(self, prompt: str, system_prompt: str) -> Optional[str]:
        """Check cache first"""
        cache_key = self.get_cache_key(prompt, system_prompt)
        if cache_key in self.cache:
            print(f"[CACHE HIT] Returning cached response")
            return self.cache[cache_key]
        return None
    
    def set_cache(self, prompt: str, system_prompt: str, response: str):
        """Save to cache"""
        cache_key = self.get_cache_key(prompt, system_prompt)
        self.cache[cache_key] = response
        # Limit cache size to prevent memory issues
        if len(self.cache) > 1000:
            # Remove oldest entries (simple LRU)
            oldest_key = next(iter(self.cache))
            del self.cache[oldest_key]
    
    def chat(self, user_input: str, system_prompt: str = "You are a helpful assistant", 
             max_tokens: int = 200, temperature: float = 0.7) -> str:
        """
        Main chat method with failover and caching
        
        Args:
            user_input: User's message
            system_prompt: System instruction for the AI
            max_tokens: Maximum response length
            temperature: Creativity (0.0-1.0)
        
        Returns:
            AI-generated response
        """
        
        # Check cache first
        cached = self.get_cached_response(user_input, system_prompt)
        if cached:
            return cached
        
        try:
            # Try Groq first (primary)
            print(f"[AI] Calling Groq API...")
            response = self._call_groq(user_input, system_prompt, max_tokens, temperature)
            
            # Cache successful response
            self.set_cache(user_input, system_prompt, response)
            return response
            
        except Exception as e:
            print(f"[ERROR] Groq failed: {str(e)}")
            
            # Fallback to Gemini if available
            if self.gemini_available:
                try:
                    print(f"[AI] Falling back to Gemini...")
                    response = self._call_gemini(user_input, system_prompt)
                    self.set_cache(user_input, system_prompt, response)
                    return response
                except Exception as gem_error:
                    print(f"[ERROR] Gemini also failed: {str(gem_error)}")
            
            # All AI providers failed - return polite error
            return "I apologize, but I'm experiencing technical difficulties. Please try again in a moment."
    
    def _call_groq(self, user_input: str, system_prompt: str, 
                   max_tokens: int, temperature: float) -> str:
        """Call Groq API"""
        response = self.groq_client.chat.completions.create(
            model="llama-3.1-8b-instant",  # Fastest model
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_input}
            ],
            temperature=temperature,
            max_tokens=max_tokens
        )
        return response.choices[0].message.content.strip()
    
    def _call_gemini(self, user_input: str, system_prompt: str) -> str:
        """Call Gemini API (fallback)"""
        full_prompt = f"{system_prompt}\n\nUser: {user_input}\nAssistant:"
        response = self.gemini_client.models.generate_content(
            model="gemini-flash-lite-latest",
            contents=full_prompt
        )
        return response.text.strip()
    
    def clear_cache(self):
        """Clear the response cache"""
        self.cache.clear()
        print("[INFO] Cache cleared")
    
    def get_cache_stats(self):
        """Get cache statistics"""
        return {
            "cache_size": len(self.cache),
            "cache_keys": list(self.cache.keys())[:10]  # First 10 keys
        }
