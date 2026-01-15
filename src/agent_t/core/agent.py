"""Core orchestration logic for the AI Test Automation Agent."""

import asyncio
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

from agent_t.llm.client import OllamaClient
from agent_t.browser.executor import BrowserExecutor
from agent_t.parsers.test_case_parser import TestCaseParser
from agent_t.generators.code_generator import CodeGenerator
from agent_t.utils.helpers import logger, save_action_log
from agent_t.config import settings

console = Console()


class TestAutomationAgent:
    """Main orchestrator for the AI Test Automation Agent."""
    
    def __init__(self, browser_type: str = "chromium", headless: bool = False):
        """Initialize the agent.
        
        Args:
            browser_type: Browser to use (chromium, firefox, webkit)
            headless: Run browser in headless mode
        """
        self.llm_client = OllamaClient()
        self.browser_executor = BrowserExecutor(browser_type, headless)
        self.parser = TestCaseParser()
        self.code_generator = CodeGenerator()
    
    async def run(self, test_case: str, test_name: str = "test_automated", 
                  use_llm: bool = True) -> Path:
        """Run the complete automation workflow.
        
        Args:
            test_case: Manual test case in natural language
            test_name: Name for the generated test
            use_llm: Use LLM for parsing (if False, use simple parser)
            
        Returns:
            Path to generated code file
        """
        console.print(Panel.fit(
            "[bold cyan]AI Test Automation Agent[/bold cyan]\n"
            "Converting manual test cases to automation code",
            border_style="cyan"
        ))
        
        # Step 1: Check Ollama connection
        if use_llm:
            console.print("\n[yellow]Checking Ollama connection...[/yellow]")
            if not self.llm_client.check_connection():
                console.print("[red]❌ Failed to connect to Ollama![/red]")
                console.print("[yellow]Make sure Ollama is running: ollama serve[/yellow]")
                return None
            console.print("[green]✓ Ollama connected[/green]")
        
        # Step 2: Parse test case
        console.print(f"\n[yellow]Parsing test case...[/yellow]")
        console.print(f"[dim]{test_case}[/dim]")
        
        if use_llm:
            actions = self.llm_client.parse_test_case(test_case)
        else:
            # Fallback: create simple actions
            actions = self._create_simple_actions(test_case)
        
        if not actions:
            console.print("[red]❌ Failed to parse test case into actions[/red]")
            return None
        
        actions = self.parser.validate_actions(actions)
        console.print(f"[green]✓ Parsed {len(actions)} actions[/green]")
        
        # Display actions
        console.print("\n[bold]Actions to execute:[/bold]")
        for i, action in enumerate(actions, 1):
            console.print(f"  {i}. {action.get('action')} - {action.get('description', '')}")
        
        # Step 3: Execute in browser
        console.print(f"\n[yellow]Starting browser and executing actions...[/yellow]")
        
        try:
            await self.browser_executor.start()
            
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console
            ) as progress:
                task = progress.add_task("Executing actions...", total=len(actions))
                
                for action in actions:
                    progress.update(task, description=f"Executing: {action.get('action')}")
                    await self.browser_executor.execute_action(action)
                    progress.advance(task)
            
            action_history = self.browser_executor.get_action_history()
            console.print(f"[green]✓ Executed {len(action_history)} actions[/green]")
            
            # Save action log
            save_action_log(action_history, settings.OUTPUT_DIR)
            
        except Exception as e:
            console.print(f"[red]❌ Error during execution: {e}[/red]")
            logger.error(f"Execution error: {e}", exc_info=True)
            return None
        
        finally:
            # Keep browser open for a moment to see results
            console.print("\n[yellow]Keeping browser open for 3 seconds...[/yellow]")
            await asyncio.sleep(3)
            await self.browser_executor.stop()
        
        # Step 4: Generate code
        console.print(f"\n[yellow]Generating Playwright code...[/yellow]")
        
        # Try LLM-based generation first, fallback to template-based
        if use_llm:
            try:
                code = self.llm_client.generate_code(actions, test_name)
                if not code:
                    raise ValueError("LLM returned empty code")
            except Exception as e:
                logger.warning(f"LLM code generation failed: {e}, using template-based generation")
                code = self.code_generator.generate_from_actions(actions, test_name)
        else:
            code = self.code_generator.generate_from_actions(actions, test_name)
        
        # Save code
        code_file = self.code_generator.save_code(code, f"{test_name}.py")
        console.print(f"[green]✓ Code generated and saved to: {code_file}[/green]")
        
        # Display code preview
        console.print("\n[bold]Generated Code Preview:[/bold]")
        console.print(Panel(code[:500] + "..." if len(code) > 500 else code, 
                          border_style="green", title="Playwright Code"))
        
        return code_file
    
    def _create_simple_actions(self, test_case: str) -> list:
        """Create simple actions from test case without LLM.
        
        Args:
            test_case: Test case text
            
        Returns:
            List of basic actions
        """
        # Very basic parsing for demo purposes
        actions = []
        
        # Check for navigation
        if "go to" in test_case.lower() or "navigate to" in test_case.lower():
            # Extract URL (very simple)
            words = test_case.split()
            for word in words:
                if "." in word and ("http" in word or "www" in word or ".com" in word):
                    actions.append({
                        "action": "navigate",
                        "url": word,
                        "description": f"Navigate to {word}"
                    })
                    break
        
        return actions
