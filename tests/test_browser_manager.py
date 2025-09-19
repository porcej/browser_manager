"""
Unit tests for the Browser Manager library.

This module contains tests for the core functionality of the BrowserManager
class and related components.
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import tempfile
import os

# Import the classes we want to test
from browser_manager import (
    BrowserManager, 
    BrowserConfig, 
    BrowserManagerError,
    ProfileNotFoundError,
    NavigationError
)


class TestBrowserConfig(unittest.TestCase):
    """Test cases for BrowserConfig class."""
    
    def test_default_config(self):
        """Test default configuration values."""
        config = BrowserConfig()
        
        self.assertEqual(config.profile_path, "chrome_profiles/default")
        self.assertFalse(config.headless)
        self.assertEqual(config.wait_time, 5)
        self.assertIn("--no-sandbox", config.chrome_options)
        self.assertIn("--disable-dev-shm-usage", config.chrome_options)
    
    def test_custom_config(self):
        """Test custom configuration values."""
        config = BrowserConfig(
            profile_path="test_profile",
            headless=True,
            wait_time=10,
            chrome_options=["--custom-option"]
        )
        
        self.assertEqual(config.profile_path, "test_profile")
        self.assertTrue(config.headless)
        self.assertEqual(config.wait_time, 10)
        self.assertEqual(config.chrome_options, ["--custom-option"])


class TestBrowserManager(unittest.TestCase):
    """Test cases for BrowserManager class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.config = BrowserConfig(
            profile_path=os.path.join(self.temp_dir, "test_profile"),
            headless=True
        )
    
    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_initialization(self):
        """Test BrowserManager initialization."""
        manager = BrowserManager(self.config)
        
        self.assertEqual(manager.config, self.config)
        self.assertFalse(manager.quiet)
        self.assertFalse(manager.verbose)
        self.assertIsNone(manager.driver)
    
    def test_initialization_with_defaults(self):
        """Test BrowserManager initialization with default config."""
        manager = BrowserManager()
        
        self.assertIsInstance(manager.config, BrowserConfig)
        self.assertEqual(manager.config.profile_path, "chrome_profiles/default")
    
    @patch('browser_manager.core.webdriver.Chrome')
    @patch('browser_manager.core.ChromeDriverManager')
    @patch('browser_manager.core.Service')
    def test_start_browser_success(self, mock_service, mock_driver_manager, mock_chrome):
        """Test successful browser startup."""
        # Mock the WebDriver components
        mock_service_instance = Mock()
        mock_service.return_value = mock_service_instance
        mock_driver_manager.return_value.install.return_value = "path/to/chromedriver"
        mock_driver = Mock()
        mock_chrome.return_value = mock_driver
        
        manager = BrowserManager(self.config, quiet=True)
        manager.start_browser()
        
        # Verify the browser was started
        self.assertEqual(manager.driver, mock_driver)
        mock_chrome.assert_called_once()
    
    def test_profile_setup_creates_directory(self):
        """Test that profile directory is created if it doesn't exist."""
        profile_path = os.path.join(self.temp_dir, "new_profile")
        config = BrowserConfig(profile_path=profile_path)
        manager = BrowserManager(config, quiet=True)
        
        # Profile directory should not exist initially
        self.assertFalse(os.path.exists(profile_path))
        
        # Setup profile
        manager._setup_profile()
        
        # Profile directory should now exist
        self.assertTrue(os.path.exists(profile_path))
    
    def test_profile_setup_with_existing_directory(self):
        """Test profile setup with existing directory."""
        profile_path = os.path.join(self.temp_dir, "existing_profile")
        os.makedirs(profile_path, exist_ok=True)
        
        config = BrowserConfig(profile_path=profile_path)
        manager = BrowserManager(config, quiet=True)
        
        # Should not raise an exception
        manager._setup_profile()
        self.assertTrue(os.path.exists(profile_path))
    
    def test_navigate_without_browser(self):
        """Test navigation without starting browser raises error."""
        manager = BrowserManager(self.config, quiet=True)
        
        with self.assertRaises(BrowserManagerError):
            manager.navigate_to("https://example.com")
    
    def test_get_cookies_without_browser(self):
        """Test getting cookies without starting browser raises error."""
        manager = BrowserManager(self.config, quiet=True)
        
        with self.assertRaises(BrowserManagerError):
            manager.get_cookies()


class TestExceptions(unittest.TestCase):
    """Test cases for custom exceptions."""
    
    def test_browser_manager_error_inheritance(self):
        """Test that custom exceptions inherit from BrowserManagerError."""
        self.assertTrue(issubclass(ProfileNotFoundError, BrowserManagerError))
        self.assertTrue(issubclass(NavigationError, BrowserManagerError))
    
    def test_exception_messages(self):
        """Test that exceptions can be created with messages."""
        error_msg = "Test error message"
        
        browser_error = BrowserManagerError(error_msg)
        profile_error = ProfileNotFoundError(error_msg)
        navigation_error = NavigationError(error_msg)
        
        self.assertEqual(str(browser_error), error_msg)
        self.assertEqual(str(profile_error), error_msg)
        self.assertEqual(str(navigation_error), error_msg)


if __name__ == '__main__':
    # Run the tests
    unittest.main(verbosity=2)
