"""CLI commands for the AI Test Automation Agent."""

import asyncio
import click
from rich.console import Console

from agent_t.core.agent import TestAutomationAgent
from agent_t.utils.helpers import logger

console = Console()


@click.command()
@click.option('--browser', '-b', 
              type=click.Choice(['chromium', 'firefox', 'webkit']), 
              default='chromium',
              help='Browser to use for automation')
@click.option('--headless', '-h', 
              is_flag=True, 
              help='Run browser in headless mode')
@click.option('--test-case', '-t', 
              type=str,
              help='Test case in natural language')
@click.option('--test-file', '-f', 
              type=click.Path(exists=True),
              help='File containing test case')
@click.option('--test-name', '-n', 
              default='test_automated',
              help='Name for the generated test function')
@click.option('--no-llm', 
              is_flag=True,
              help='Disable LLM and use simple parser')
def main(browser, headless, test_case, test_file, test_name, no_llm):
    """AI Test Automation Agent - Convert manual test cases to automation code."""
    
    # Get test case
    if test_file:
        with open(test_file, 'r', encoding='utf-8') as f:
            test_case = f.read()
    elif not test_case:
        # Interactive mode
        console.print("[bold cyan]Enter your test case (press Enter twice to finish):[/bold cyan]")
        lines = []
        while True:
            line = input()
            if line == "" and lines and lines[-1] == "":
                break
            lines.append(line)
        test_case = "\n".join(lines[:-1])  # Remove last empty line
    
    if not test_case or not test_case.strip():
        console.print("[red]Error: No test case provided[/red]")
        return
    
    # Run agent
    agent = TestAutomationAgent(browser, headless)
    
    try:
        asyncio.run(agent.run(test_case, test_name, use_llm=not no_llm))
    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted by user[/yellow]")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        logger.error(f"Main error: {e}", exc_info=True)


if __name__ == '__main__':
    main()
