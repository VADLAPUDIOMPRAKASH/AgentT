"""Browser automation executor using Playwright."""

import asyncio
from typing import Dict, Any, List, Optional
from pathlib import Path
from playwright.async_api import async_playwright, Browser, Page, BrowserContext

from agent_t.utils.helpers import logger, get_timestamp, sanitize_filename, validate_url
from agent_t.config import settings


class BrowserExecutor:
    """Execute browser automation actions using Playwright."""
    
    def __init__(self, browser_type: str = "chromium", headless: bool = False):
        """Initialize browser executor.
        
        Args:
            browser_type: Browser type (chromium, firefox, webkit)
            headless: Run in headless mode
        """
        self.browser_type = browser_type
        self.headless = headless
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self.playwright = None
        self.action_history: List[Dict[str, Any]] = []
        
        logger.info(f"Initialized BrowserExecutor with {browser_type} (headless={headless})")
    
    async def start(self):
        """Start the browser."""
        self.playwright = await async_playwright().start()
        
        # Select browser
        if self.browser_type == "firefox":
            self.browser = await self.playwright.firefox.launch(headless=self.headless)
        elif self.browser_type == "webkit":
            self.browser = await self.playwright.webkit.launch(headless=self.headless)
        else:  # chromium
            self.browser = await self.playwright.chromium.launch(headless=self.headless)
        
        self.context = await self.browser.new_context()
        self.page = await self.context.new_page()
        
        logger.info(f"Browser started: {self.browser_type}")
    
    async def stop(self):
        """Stop the browser."""
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        
        logger.info("Browser stopped")
    
    async def execute_action(self, action: Dict[str, Any]) -> bool:
        """Execute a single browser action.
        
        Args:
            action: Action dictionary with type and parameters
            
        Returns:
            True if successful, False otherwise
        """
        if not self.page:
            logger.error("Browser not started")
            return False
        
        action_type = action.get("action", "").lower()
        
        try:
            if action_type == "navigate":
                await self._navigate(action)
            elif action_type == "click":
                await self._click(action)
            elif action_type == "type":
                await self._type(action)
            elif action_type == "select":
                await self._select(action)
            elif action_type == "wait":
                await self._wait(action)
            elif action_type == "verify":
                await self._verify(action)
            elif action_type == "screenshot":
                await self._screenshot(action)
            elif action_type == "hover":
                await self._hover(action)
            elif action_type == "press":
                await self._press(action)
            else:
                logger.warning(f"Unknown action type: {action_type}")
                return False
            
            # Record action in history
            self.action_history.append({
                **action,
                "timestamp": get_timestamp(),
                "status": "success"
            })
            
            logger.info(f"Executed action: {action_type} - {action.get('description', '')}")
            return True
        
        except Exception as e:
            logger.error(f"Error executing action {action_type}: {e}")
            self.action_history.append({
                **action,
                "timestamp": get_timestamp(),
                "status": "failed",
                "error": str(e)
            })
            return False
    
    async def _navigate(self, action: Dict[str, Any]):
        """Navigate to URL."""
        url = validate_url(action.get("url", ""))
        await self.page.goto(url, timeout=settings.BROWSER_TIMEOUT)
        await self.page.wait_for_load_state("networkidle")
    
    async def _click(self, action: Dict[str, Any]):
        """Click an element."""
        selector = action.get("selector", "")
        text = action.get("text", "")
        
        if text:
            # Click by text
            await self.page.get_by_text(text).click(timeout=settings.BROWSER_TIMEOUT)
        elif selector:
            # Click by selector
            await self.page.click(selector, timeout=settings.BROWSER_TIMEOUT)
        else:
            raise ValueError("Either 'selector' or 'text' must be provided for click action")
    
    async def _type(self, action: Dict[str, Any]):
        """Type text into an element."""
        selector = action.get("selector", "")
        text = action.get("text", "")
        value = action.get("value", text)  # Support both 'text' and 'value'
        
        if not selector:
            raise ValueError("'selector' must be provided for type action")
        
        await self.page.fill(selector, value, timeout=settings.BROWSER_TIMEOUT)
    
    async def _select(self, action: Dict[str, Any]):
        """Select from dropdown."""
        selector = action.get("selector", "")
        value = action.get("value", "")
        
        if not selector or not value:
            raise ValueError("Both 'selector' and 'value' must be provided for select action")
        
        await self.page.select_option(selector, value, timeout=settings.BROWSER_TIMEOUT)
    
    async def _wait(self, action: Dict[str, Any]):
        """Wait for element or time."""
        selector = action.get("selector", "")
        duration = action.get("duration", 0)
        
        if selector:
            # Wait for element
            await self.page.wait_for_selector(selector, timeout=settings.BROWSER_TIMEOUT)
        elif duration:
            # Wait for time (in milliseconds)
            await asyncio.sleep(duration / 1000)
        else:
            # Default wait
            await asyncio.sleep(1)
    
    async def _verify(self, action: Dict[str, Any]):
        """Verify element or text presence."""
        selector = action.get("selector", "")
        text = action.get("text", "")
        
        if text:
            # Verify text is visible
            element = self.page.get_by_text(text)
            await element.wait_for(state="visible", timeout=settings.BROWSER_TIMEOUT)
        elif selector:
            # Verify element is visible
            await self.page.wait_for_selector(selector, state="visible", timeout=settings.BROWSER_TIMEOUT)
        else:
            raise ValueError("Either 'selector' or 'text' must be provided for verify action")
    
    async def _screenshot(self, action: Dict[str, Any]):
        """Take a screenshot."""
        name = action.get("name", f"screenshot_{get_timestamp()}")
        name = sanitize_filename(name)
        
        if not name.endswith('.png'):
            name += '.png'
        
        screenshot_path = settings.SCREENSHOTS_DIR / name
        await self.page.screenshot(path=str(screenshot_path))
        
        logger.info(f"Screenshot saved: {screenshot_path}")
    
    async def _hover(self, action: Dict[str, Any]):
        """Hover over an element."""
        selector = action.get("selector", "")
        
        if not selector:
            raise ValueError("'selector' must be provided for hover action")
        
        await self.page.hover(selector, timeout=settings.BROWSER_TIMEOUT)
    
    async def _press(self, action: Dict[str, Any]):
        """Press a key."""
        key = action.get("key", "")
        
        if not key:
            raise ValueError("'key' must be provided for press action")
        
        await self.page.keyboard.press(key)
    
    async def execute_actions(self, actions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Execute a sequence of actions.
        
        Args:
            actions: List of action dictionaries
            
        Returns:
            Action history with execution results
        """
        logger.info(f"Executing {len(actions)} actions")
        
        for i, action in enumerate(actions, 1):
            logger.info(f"Action {i}/{len(actions)}: {action.get('action')} - {action.get('description', '')}")
            success = await self.execute_action(action)
            
            if not success:
                logger.warning(f"Action {i} failed, continuing with next action")
                # Continue with remaining actions even if one fails
        
        return self.action_history
    
    def get_action_history(self) -> List[Dict[str, Any]]:
        """Get the history of executed actions."""
        return self.action_history
