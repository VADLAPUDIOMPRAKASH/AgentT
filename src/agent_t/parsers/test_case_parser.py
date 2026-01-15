"""Test case parser for processing manual test cases."""

from typing import List, Dict, Any

from agent_t.utils.helpers import logger


class TestCaseParser:
    """Parse and process manual test cases."""
    
    def __init__(self):
        """Initialize test case parser."""
        self.test_cases = []
    
    def parse_text(self, text: str) -> List[str]:
        """Parse text-based test case into steps.
        
        Args:
            text: Test case as plain text
            
        Returns:
            List of test steps
        """
        # Split by common delimiters
        steps = []
        
        # Try splitting by numbers (1. 2. 3. or 1) 2) 3))
        if any(line.strip().startswith(f"{i}.") or line.strip().startswith(f"{i})") 
               for i in range(1, 10) for line in text.split('\n')):
            for line in text.split('\n'):
                line = line.strip()
                if line:
                    # Remove numbering
                    for i in range(1, 100):
                        if line.startswith(f"{i}.") or line.startswith(f"{i})"):
                            line = line[len(str(i))+1:].strip()
                            break
                    if line:
                        steps.append(line)
        else:
            # Split by newlines or common separators
            for separator in ['\n', ';', ',']:
                if separator in text:
                    potential_steps = [s.strip() for s in text.split(separator) if s.strip()]
                    if len(potential_steps) > 1:
                        steps = potential_steps
                        break
            
            # If no separators found, treat as single step
            if not steps:
                steps = [text.strip()]
        
        logger.info(f"Parsed {len(steps)} steps from text")
        return steps
    
    def validate_actions(self, actions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Validate and normalize actions.
        
        Args:
            actions: List of action dictionaries
            
        Returns:
            Validated and normalized actions
        """
        validated = []
        
        for action in actions:
            if not isinstance(action, dict):
                logger.warning(f"Skipping invalid action (not a dict): {action}")
                continue
            
            if "action" not in action:
                logger.warning(f"Skipping action without 'action' field: {action}")
                continue
            
            # Normalize action type
            action["action"] = action["action"].lower()
            
            # Add default description if missing
            if "description" not in action:
                action["description"] = f"{action['action']} action"
            
            validated.append(action)
        
        logger.info(f"Validated {len(validated)} actions")
        return validated
    
    def merge_steps(self, steps: List[str]) -> str:
        """Merge multiple steps into a single test case description.
        
        Args:
            steps: List of test steps
            
        Returns:
            Merged test case description
        """
        return "\n".join(f"{i+1}. {step}" for i, step in enumerate(steps))
