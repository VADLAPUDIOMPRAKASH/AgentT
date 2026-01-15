"""Code generator for creating Playwright automation code."""

from typing import List, Dict, Any
from pathlib import Path

from agent_t.utils.helpers import logger, get_timestamp, sanitize_filename, format_code
from agent_t.config import settings


class CodeGenerator:
    """Generate Playwright Python code from executed actions."""
    
    def __init__(self):
        """Initialize code generator."""
        pass
    
    def generate_from_actions(self, actions: List[Dict[str, Any]], 
                             test_name: str = "test_automated") -> str:
        """Generate Playwright code from action list.
        
        Args:
            actions: List of executed actions
            test_name: Name for the test function
            
        Returns:
            Generated Python code
        """
        code_lines = []
        
        # Add imports
        code_lines.extend([
            "import asyncio",
            "from playwright.async_api import async_playwright",
            "",
            "",
            f"async def {test_name}():",
            '    """Auto-generated test case."""',
            "    async with async_playwright() as p:",
            "        # Launch browser",
            "        browser = await p.chromium.launch(headless=False)",
            "        context = await browser.new_context()",
            "        page = await context.new_page()",
            "",
            "        try:",
        ])
        
        # Generate code for each action
        for action in actions:
            action_type = action.get("action", "").lower()
            description = action.get("description", "")
            
            # Add comment
            if description:
                code_lines.append(f"            # {description}")
            
            # Generate action code
            if action_type == "navigate":
                url = action.get("url", "")
                code_lines.append(f'            await page.goto("{url}")')
                code_lines.append('            await page.wait_for_load_state("networkidle")')
            
            elif action_type == "click":
                selector = action.get("selector", "")
                text = action.get("text", "")
                
                if text:
                    code_lines.append(f'            await page.get_by_text("{text}").click()')
                elif selector:
                    code_lines.append(f'            await page.click("{selector}")')
            
            elif action_type == "type":
                selector = action.get("selector", "")
                value = action.get("value", action.get("text", ""))
                code_lines.append(f'            await page.fill("{selector}", "{value}")')
            
            elif action_type == "select":
                selector = action.get("selector", "")
                value = action.get("value", "")
                code_lines.append(f'            await page.select_option("{selector}", "{value}")')
            
            elif action_type == "wait":
                selector = action.get("selector", "")
                duration = action.get("duration", 0)
                
                if selector:
                    code_lines.append(f'            await page.wait_for_selector("{selector}")')
                elif duration:
                    code_lines.append(f'            await asyncio.sleep({duration / 1000})')
                else:
                    code_lines.append('            await asyncio.sleep(1)')
            
            elif action_type == "verify":
                selector = action.get("selector", "")
                text = action.get("text", "")
                
                if text:
                    code_lines.append(f'            await page.get_by_text("{text}").wait_for(state="visible")')
                elif selector:
                    code_lines.append(f'            await page.wait_for_selector("{selector}", state="visible")')
            
            elif action_type == "screenshot":
                name = action.get("name", "screenshot.png")
                code_lines.append(f'            await page.screenshot(path="{name}")')
            
            elif action_type == "hover":
                selector = action.get("selector", "")
                code_lines.append(f'            await page.hover("{selector}")')
            
            elif action_type == "press":
                key = action.get("key", "")
                code_lines.append(f'            await page.keyboard.press("{key}")')
            
            code_lines.append("")
        
        # Add cleanup
        code_lines.extend([
            "        finally:",
            "            # Cleanup",
            "            await browser.close()",
            "",
            "",
            "if __name__ == '__main__':",
            f"    asyncio.run({test_name}())",
        ])
        
        code = "\n".join(code_lines)
        return format_code(code)
    
    def save_code(self, code: str, filename: str = None) -> Path:
        """Save generated code to file.
        
        Args:
            code: Python code to save
            filename: Output filename (optional)
            
        Returns:
            Path to saved file
        """
        if not filename:
            filename = f"test_{get_timestamp()}.py"
        
        filename = sanitize_filename(filename)
        if not filename.endswith('.py'):
            filename += '.py'
        
        output_path = settings.GENERATED_CODE_DIR / filename
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(code)
        
        logger.info(f"Code saved to: {output_path}")
        return output_path
