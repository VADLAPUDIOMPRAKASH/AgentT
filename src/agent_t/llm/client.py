"""LLM client for interacting with Ollama."""

import json
import requests
from typing import List, Dict, Any, Optional

from agent_t.utils.helpers import logger
from agent_t.config import settings
from agent_t.llm import prompts


class OllamaClient:
    """Client for interacting with Ollama LLM."""
    
    def __init__(self, base_url: str = None, model: str = None):
        """Initialize Ollama client.
        
        Args:
            base_url: Ollama API base URL
            model: Model name to use
        """
        self.base_url = base_url or settings.OLLAMA_BASE_URL
        self.model = model or settings.OLLAMA_MODEL
        self.api_url = f"{self.base_url}/api/generate"
        
        logger.info(f"Initialized Ollama client with model: {self.model}")
    
    def check_connection(self) -> bool:
        """Check if Ollama is running and accessible.
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to connect to Ollama: {e}")
            return False
    
    def generate(self, prompt: str, system_prompt: str = None) -> str:
        """Generate response from Ollama.
        
        Args:
            prompt: User prompt
            system_prompt: System prompt for context
            
        Returns:
            Generated response text
        """
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }
        
        if system_prompt:
            payload["system"] = system_prompt
        
        try:
            logger.info(f"Sending request to Ollama with model: {self.model}")
            response = requests.post(self.api_url, json=payload, timeout=120)
            response.raise_for_status()
            
            result = response.json()
            return result.get("response", "")
        
        except requests.exceptions.RequestException as e:
            logger.error(f"Error calling Ollama API: {e}")
            raise
    
    def parse_test_case(self, test_case: str) -> List[Dict[str, Any]]:
        """Parse manual test case into structured actions.
        
        Args:
            test_case: Manual test case in natural language
            
        Returns:
            List of action dictionaries
        """
        prompt = f"""Parse this manual test case into structured actions:

Test Case: {test_case}

Return ONLY a valid JSON array of actions, no other text."""
        
        try:
            response = self.generate(prompt, prompts.SYSTEM_PROMPT)
            
            # Extract JSON from response
            response = response.strip()
            
            # Try to find JSON array in response
            start_idx = response.find('[')
            end_idx = response.rfind(']') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                actions = json.loads(json_str)
                logger.info(f"Parsed {len(actions)} actions from test case")
                return actions
            else:
                logger.warning("No JSON array found in response, returning empty list")
                return []
        
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON from LLM response: {e}")
            logger.debug(f"Response was: {response}")
            return []
        except Exception as e:
            logger.error(f"Error parsing test case: {e}")
            return []
    
    def generate_code(self, actions: List[Dict[str, Any]], test_name: str = "test_case") -> str:
        """Generate Playwright Python code from actions.
        
        Args:
            actions: List of action dictionaries
            test_name: Name for the test function
            
        Returns:
            Generated Python code
        """
        actions_json = json.dumps(actions, indent=2)
        
        prompt = f"""Generate Playwright Python code for these actions:

{actions_json}

Function name: {test_name}

Generate complete, executable code with imports."""
        
        try:
            code = self.generate(prompt, prompts.CODE_GENERATION_PROMPT)
            
            # Clean up code if it's wrapped in markdown
            if "```python" in code:
                start = code.find("```python") + 9
                end = code.rfind("```")
                code = code[start:end].strip()
            elif "```" in code:
                start = code.find("```") + 3
                end = code.rfind("```")
                code = code[start:end].strip()
            
            logger.info("Generated Playwright code successfully")
            return code
        
        except Exception as e:
            logger.error(f"Error generating code: {e}")
            return ""
