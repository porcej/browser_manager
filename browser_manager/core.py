"""
Core functionality for the Browser Manager library.

This module contains the main BrowserManager class and related functionality
for browser automation with persistent Chrome profiles.
"""

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import json
import sys
import os
import logging
from time import sleep
from typing import List, Dict, Optional
from dataclasses import dataclass, field

from .exceptions import BrowserManagerError, ProfileNotFoundError, NavigationError


@dataclass
class BrowserConfig:
    """Configuration for browser settings."""
    profile_path: str = "chrome_profiles/default"
    headless: bool = False
    wait_time: int = 5
    chrome_options: List[str] = field(default_factory=lambda: ["--no-sandbox", "--disable-dev-shm-usage"])


def setup_logging(quiet: bool = False, verbose: bool = False) -> logging.Logger:
    """
    Set up logging configuration.
    
    Args:
        quiet: If True, only show ERROR level messages
        verbose: If True, show DEBUG level messages
        
    Returns:
        Configured logger instance
    """
    # Create logger
    logger = logging.getLogger('browser_manager')
    logger.setLevel(logging.DEBUG)  # Set to lowest level to capture all messages
    
    # Remove existing handlers to avoid duplicates
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    # Create console handler
    console_handler = logging.StreamHandler(sys.stdout)
    
    # Set appropriate log level based on quiet/verbose flags
    if quiet:
        console_handler.setLevel(logging.ERROR)
    elif verbose:
        console_handler.setLevel(logging.DEBUG)
    else:
        console_handler.setLevel(logging.INFO)
    
    # Create formatter
    formatter = logging.Formatter('%(message)s')
    console_handler.setFormatter(formatter)
    
    # Add handler to logger
    logger.addHandler(console_handler)
    
    # Prevent propagation to root logger
    logger.propagate = False
    
    return logger


class BrowserManager:
    """
    A class to manage Chrome browser instances with persistent profiles.
    
    This class provides a context manager interface for browser automation
    with support for persistent Chrome profiles, cookie management, and
    various browser configurations.
    
    Example:
        >>> from browser_manager import BrowserManager, BrowserConfig
        >>> 
        >>> # Simple usage
        >>> with BrowserManager() as browser:
        ...     browser.navigate_to("https://example.com")
        ...     cookies = browser.get_cookies()
        >>> 
        >>> # Advanced usage
        >>> config = BrowserConfig(headless=True, wait_time=10)
        >>> with BrowserManager(config, verbose=True) as browser:
        ...     browser.navigate_to("https://example.com")
        ...     browser.save_cookies_to_file("cookies.json")
    """
    
    def __init__(self, config: Optional[BrowserConfig] = None, quiet: bool = False, verbose: bool = False):
        """
        Initialize the BrowserManager.
        
        Args:
            config: Browser configuration. If None, uses default settings.
            quiet: If True, suppresses non-error output.
            verbose: If True, shows debug-level output.
        """
        self.config = config or BrowserConfig()
        self.quiet = quiet
        self.verbose = verbose
        self.driver: Optional[webdriver.Chrome] = None
        
        # Set up logging
        self.logger = setup_logging(quiet=quiet, verbose=verbose)
    
    def __enter__(self) -> 'BrowserManager':
        """Context manager entry - starts the browser."""
        self.start_browser()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Context manager exit - closes the browser."""
        self.close_browser()
    
    def start_browser(self) -> None:
        """
        Start the Chrome browser with the configured profile.
        
        Raises:
            ProfileNotFoundError: If profile directory cannot be created.
            BrowserManagerError: If browser fails to start.
        """
        try:
            # Set up Chrome profile
            self._setup_profile()
            
            # Configure Chrome options
            options = Options()
            if self.config.headless:
                options.add_argument("--headless")
            
            for option in self.config.chrome_options:
                options.add_argument(option)
            
            options.add_argument(f"--user-data-dir={self.config.profile_path}")
            options.add_argument("--profile-directory=Default")
            
            # Set up WebDriver
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)
            
            self.logger.info(f"🌐 Opening browser with profile...")
            self.logger.info(f"📱 Using profile cookies (persistent session)")
            
        except Exception as e:
            raise BrowserManagerError(f"Failed to start browser: {e}") from e
    
    def close_browser(self) -> None:
        """Close the browser if it's running."""
        if self.driver:
            self.logger.info("👋 Closing browser...")
            self.driver.quit()
            self.driver = None
    
    def navigate_to(self, url: str) -> None:
        """
        Navigate to the specified URL.
        
        Args:
            url: The URL to navigate to.
            
        Raises:
            NavigationError: If navigation fails.
            BrowserManagerError: If browser is not started.
        """
        if not self.driver:
            raise BrowserManagerError("Browser not started. Call start_browser() first.")
        
        try:
            self.logger.info(f"🔄 Navigating to target URL: {url}")
            self.driver.get(url)
            self.logger.debug(f"⏱️  Waiting {self.config.wait_time} seconds...")
            sleep(self.config.wait_time)
        except Exception as e:
            self.logger.error(f"✗ Failed to navigate to {url}: {e}")
            raise NavigationError(f"Failed to navigate to {url}: {e}") from e
    
    def get_cookies(self) -> List[Dict]:
        """
        Get all cookies from the current page.
        
        Returns:
            List of cookie dictionaries.
            
        Raises:
            BrowserManagerError: If browser is not started.
        """
        if not self.driver:
            raise BrowserManagerError("Browser not started. Call start_browser() first.")
        
        try:
            return self.driver.get_cookies()
        except Exception as e:
            raise BrowserManagerError(f"Failed to get cookies: {e}") from e
    
    def save_cookies_to_file(self, filename: str) -> None:
        """
        Save current cookies to a JSON file.
        
        Args:
            filename: Path to save the cookies file.
            
        Raises:
            BrowserManagerError: If saving fails.
        """
        try:
            self.logger.info("📥 Collecting current cookies...")
            cookies = self.get_cookies()
            self.logger.info(f"✓ Collected {len(cookies)} cookies")
            
            with open(filename, 'w') as f:
                json.dump(cookies, f, indent=2)
            
            self.logger.info(f"💾 Saved {len(cookies)} cookies to {filename}")
        except Exception as e:
            self.logger.error(f"✗ Failed to save cookies to {filename}: {e}")
            raise BrowserManagerError(f"Failed to save cookies to {filename}: {e}") from e
    
    def analyze_cookies(self, url: str) -> None:
        """
        Display cookie analysis in a formatted table.
        
        Args:
            url: The URL to display in the analysis.
        """
        try:
            # Always print verbose output regardless of quiet mode
            print(f"\n🍪 Analyzing cookies...")
            cookies_list = self.get_cookies()
            cookies = {cookie['name']: cookie['value'] for cookie in cookies_list}
            
            if cookies:
                print(f"  📊 Cookies for {url}:")
                print(f"  |{'='*83}|")
                print(f"  |{'Name':<26} | {'Value':<54}|")
                print(f"  |{'-'*26}-|-{'-'*54}|")
                
                for cookie_name in sorted(cookies.keys()):
                    value = cookies.get(cookie_name, "N/A")
                    print(f"  |{cookie_name:<26} | {value:<54}|")
                
                print(f"  |{'='*83}|")
                print(f"  📈 Summary: {len(cookies)} cookies found.")
            else:
                print(f"  ℹ️  No cookies found for this domain")
                
        except Exception as e:
            self.logger.error(f"  ✗ Error analyzing cookies: {e}")
    
    def get_cookies_dict(self) -> Dict[str, str]:
        """
        Get all cookies from the current page as a dictionary.
        
        Returns:
            Dictionary mapping cookie names to values.
            
        Raises:
            BrowserManagerError: If browser is not started.
        """
        cookies_list = self.get_cookies()
        return {cookie['name']: cookie['value'] for cookie in cookies_list}

    def automated_session(self, url: str, save_cookies_file: Optional[str] = None) -> Dict[str, str]:
        """
        Run an automated browser session without user input.
        
        This method opens the browser, navigates to the URL, waits for the configured
        wait time, optionally saves cookies to a file, and returns the cookies as a dictionary.
        
        Args:
            url: The URL to visit
            save_cookies_file: Optional filename to save cookies to
            
        Returns:
            Dictionary mapping cookie names to values
            
        Raises:
            BrowserManagerError: If browser operations fail
            NavigationError: If navigation fails
        """
        try:
            self.navigate_to(url)
            
            if self.verbose:
                self.analyze_cookies(url)
            
            # Get cookies as dictionary
            cookies_dict = self.get_cookies_dict()
            
            self.logger.info(f"✅ Session completed successfully. Found {len(cookies_dict)} cookies.")
            
            # Save cookies if requested
            if save_cookies_file:
                self.save_cookies_to_file(save_cookies_file)
            
            return cookies_dict
            
        except Exception as e:
            self.logger.error(f"✗ Automated session failed: {e}")
            raise BrowserManagerError(f"Automated session failed: {e}") from e

    def _setup_profile(self) -> None:
        """Set up the Chrome profile directory."""
        if not self.config.profile_path:
            raise ProfileNotFoundError("Profile path is required")
        
        if not os.path.exists(self.config.profile_path):
            try:
                os.makedirs(self.config.profile_path, exist_ok=True)
                self.logger.info(f"📁 Created new profile directory: {self.config.profile_path}")
            except Exception as e:
                self.logger.error(f"✗ Cannot create profile directory {self.config.profile_path}: {e}")
                raise ProfileNotFoundError(f"Cannot create profile directory {self.config.profile_path}: {e}") from e
        else:
            self.logger.info(f"📁 Using existing profile: {self.config.profile_path}")


# Convenience function for simple usage
def open_browser_with_profile(url: str, headless: bool = False, wait_time: int = 5, 
                             save_cookies_file: Optional[str] = None, 
                             profile_path: Optional[str] = None, 
                             verbose: bool = False, quiet: bool = False) -> None:
    """
    Convenience function for simple browser automation.
    
    Args:
        url: The URL to visit
        headless: Run browser in headless mode
        wait_time: Time to wait after loading page (seconds)
        save_cookies_file: Optional filename to save final cookies to
        profile_path: Path to Chrome profile directory (required)
        verbose: Show cookie analysis
        quiet: Suppress all output except errors
    """
    config = BrowserConfig(
        profile_path=profile_path or "chrome_profiles/default",
        headless=headless,
        wait_time=wait_time
    )
    
    with BrowserManager(config, quiet=quiet, verbose=verbose) as browser:
        browser.navigate_to(url)
        
        if verbose:
            browser.analyze_cookies(url)
        
        # Use logger for these messages
        logger = setup_logging(quiet=quiet, verbose=verbose)
        logger.info("\n✅ Done! Browser window is open.")
        logger.info("   Press ENTER to close the browser and exit...")
        
        # Wait for user to press Enter
        input()
        
        if save_cookies_file:
            browser.save_cookies_to_file(save_cookies_file)


def get_cookies_automated(url: str, headless: bool = True, wait_time: int = 5, 
                         save_cookies_file: Optional[str] = None, 
                         profile_path: Optional[str] = None, 
                         verbose: bool = False, quiet: bool = False) -> Dict[str, str]:
    """
    Convenience function for automated cookie retrieval without user input.
    
    This function opens a browser, navigates to the URL, waits for the specified
    time, and returns the cookies as a dictionary. No user interaction required.
    
    Args:
        url: The URL to visit
        headless: Run browser in headless mode (default: True for automation)
        wait_time: Time to wait after loading page (seconds)
        save_cookies_file: Optional filename to save final cookies to
        profile_path: Path to Chrome profile directory
        verbose: Show cookie analysis
        quiet: Suppress all output except errors
        
    Returns:
        Dictionary mapping cookie names to values
        
    Raises:
        BrowserManagerError: If browser operations fail
        NavigationError: If navigation fails
    """
    config = BrowserConfig(
        profile_path=profile_path or "chrome_profiles/default",
        headless=headless,
        wait_time=wait_time
    )
    
    with BrowserManager(config, quiet=quiet, verbose=verbose) as browser:
        return browser.automated_session(url, save_cookies_file)
