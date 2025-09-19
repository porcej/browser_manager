#!/usr/bin/env python3
"""
Basic usage examples for the Browser Manager library.

This script demonstrates how to use the BrowserManager class for common
browser automation tasks.
"""

from browser_manager import BrowserManager, BrowserConfig, get_cookies_automated


def example_simple_usage():
    """Example of simple browser automation."""
    print("=== Simple Usage Example ===")
    
    with BrowserManager() as browser:
        browser.navigate_to("https://example.com")
        cookies = browser.get_cookies()
        print(f"Found {len(cookies)} cookies on example.com")


def example_advanced_usage():
    """Example of advanced browser automation with custom configuration."""
    print("\n=== Advanced Usage Example ===")
    
    config = BrowserConfig(
        profile_path="example_profile",
        headless=False,  # Set to True for headless mode
        wait_time=3,
        chrome_options=["--no-sandbox", "--disable-dev-shm-usage"]
    )
    
    with BrowserManager(config, verbose=True) as browser:
        browser.navigate_to("https://httpbin.org/cookies")
        browser.analyze_cookies("https://httpbin.org/cookies")
        
        # Save cookies to file
        browser.save_cookies_to_file("example_cookies.json")
        print("Cookies saved to example_cookies.json")


def example_automated_session():
    """Example of automated cookie retrieval without user input."""
    print("\n=== Automated Session Example ===")
    
    try:
        # Get cookies automatically without user input
        cookies = get_cookies_automated(
            url="https://httpbin.org/cookies/set?test_cookie=automated_value",
            headless=True,
            wait_time=3,
            verbose=True
        )
        
        print(f"Retrieved {len(cookies)} cookies automatically:")
        for name, value in cookies.items():
            print(f"  {name}: {value}")
            
    except Exception as e:
        print(f"Error in automated session: {e}")


def example_automated_with_browser_manager():
    """Example using BrowserManager's automated_session method."""
    print("\n=== BrowserManager Automated Session Example ===")
    
    config = BrowserConfig(headless=True, wait_time=2)
    
    try:
        with BrowserManager(config, quiet=True) as browser:
            cookies = browser.automated_session(
                "https://httpbin.org/cookies/set?session_id=12345",
                save_cookies_file="automated_cookies.json"
            )
            print(f"Automated session completed. Found {len(cookies)} cookies.")
            
    except Exception as e:
        print(f"Error in automated session: {e}")


def example_error_handling():
    """Example of proper error handling."""
    print("\n=== Error Handling Example ===")
    
    try:
        with BrowserManager() as browser:
            browser.navigate_to("https://invalid-url-that-does-not-exist.com")
    except Exception as e:
        print(f"Caught expected error: {e}")


if __name__ == "__main__":
    print("Browser Manager Examples")
    print("=" * 50)
    
    try:
        example_simple_usage()
        example_advanced_usage()
        example_automated_session()
        example_automated_with_browser_manager()
        example_error_handling()
    except Exception as e:
        print(f"Error running examples: {e}")
    
    print("\nExamples completed!")
