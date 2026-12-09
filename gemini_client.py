"""The Gemini call (Module 1). The tracing and the error type are given; call_gemini() is yours to fill.

handler.py calls call_gemini(message_text, system_instruction) for every message, and shows the
reply and the token counts under the answer in the chat page.
"""

import logging
import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types
from langsmith import traceable
from tenacity import retry, stop_after_attempt, wait_exponential

load_dotenv()  # the keys come from .env; never print them

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

MODEL_NAME = "gemini-3.5-flash-lite"


class GeminiAPIError(Exception):
    """Raised when Gemini still fails after the retries. handler.py turns it into a friendly reply."""


# Given: LangSmith records each call as an AI step, with its model, tokens and cost.
# It reads the token counts from the "usage_metadata" in the dict you return.
@traceable(run_type="llm", name="gemini_call",
           metadata={"ls_provider": "google_genai", "ls_model_name": MODEL_NAME})
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """Ask Gemini one question and return its answer with the real token counts.

    Use genai.Client(api_key=os.getenv("GEMINI_API_KEY")) and client.models.generate_content(), with
    model=MODEL_NAME, contents=message_text and
    config=types.GenerateContentConfig(system_instruction=system_instruction).

    If a call fails, try again: at most 3 attempts in all, waiting a little longer each time
    (for example with tenacity: stop_after_attempt(3), wait_exponential(multiplier=1, min=1, max=4)).
    If all 3 attempts fail, raise GeminiAPIError with a short message.

    Return a dict with:
    - reply: the answer's text ("" if there is none);
    - usage_metadata: {"input_tokens", "output_tokens", "total_tokens"}, read from the response's
      usage_metadata (prompt_token_count, candidates_token_count, total_token_count);
    - duration: the seconds the call took, including any retries.
    """
    
    # Inner function with retry logic: tenacity will retry this function up to 3 times
    # with exponential backoff between attempts.
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
    def _call_gemini_with_retries():
        """Make one call to Gemini. Tenacity retries this on any exception."""
        logger.info(f"Calling Gemini with model {MODEL_NAME}")
        
        # Create the Gemini client with the API key from .env
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        
        # Call Gemini with the user's message and system instruction
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=message_text,
            config=types.GenerateContentConfig(system_instruction=system_instruction)
        )
        
        logger.info(f"Gemini responded: {response.usage_metadata.total_token_count} tokens")
        return response
    
    # Outer function: measure total time and handle retry exhaustion
    start_time = time.time()
    
    try:
        # Call the inner function; tenacity will retry it if it raises any exception
        response = _call_gemini_with_retries()
        
        # Extract the reply text (empty string if no text)
        reply = response.text or ""
        
        # Extract token counts from the response's usage_metadata
        # These are the real counts that Gemini actually used, never estimated
        input_tokens = response.usage_metadata.prompt_token_count
        output_tokens = response.usage_metadata.candidates_token_count
        total_tokens = response.usage_metadata.total_token_count
        
        # Calculate how long the entire call took (including any retries and waits)
        duration = time.time() - start_time
        
        logger.info(f"call_gemini completed in {duration:.2f}s: {total_tokens} total tokens")
        
        # Return the dict that handler.py expects and LangSmith will record for cost tracking
        return {
            "reply": reply,
            "usage_metadata": {
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": total_tokens
            },
            "duration": duration
        }
        
    except Exception as e:
        # If tenacity gave up after 3 attempts, it raises RetryError wrapping the last exception
        # Convert it to our GeminiAPIError so handler.py can show a friendly message
        duration = time.time() - start_time
        logger.error(f"call_gemini failed after {duration:.2f}s: {e}")
        
        # Extract a short message from the exception for the error log
        error_message = f"Gemini API failed after 3 attempts: {str(e)[:100]}"
        raise GeminiAPIError(error_message) from e
