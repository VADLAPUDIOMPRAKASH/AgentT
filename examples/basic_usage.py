"""Example: Run the agent with a simple test case."""

import asyncio
from agent_t.core.agent import TestAutomationAgent
from rich.console import Console

console = Console()


async def run_example():
    """Run a simple example test case."""
    
    # Simple test case
    test_case = """
    1. Navigate to https://example.com
    2. Verify the page contains "Example Domain"
    3. Take a screenshot
    """
    
    console.print("[bold cyan]Running Example Test Case[/bold cyan]\n")
    console.print(f"Test Case:\n{test_case}\n")
    
    # Create agent
    agent = TestAutomationAgent(browser_type="chromium", headless=False)
    
    # Run the test
    try:
        code_file = await agent.run(
            test_case=test_case,
            test_name="test_example_com",
            use_llm=True  # Set to False to test without LLM
        )
        
        if code_file:
            console.print(f"\n[green]✓ Success! Generated code saved to: {code_file}[/green]")
        else:
            console.print("\n[red]✗ Failed to generate code[/red]")
    
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")


if __name__ == "__main__":
    asyncio.run(run_example())
