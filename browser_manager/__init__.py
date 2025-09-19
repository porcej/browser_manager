"""
Browser Manager - A library for managing Chrome browser instances with persistent profiles.

This package provides a clean, object-oriented interface for browser automation
with support for persistent Chrome profiles, cookie management, and various
browser configurations.
"""

# Import exceptions first (no dependencies)
from .exceptions import (
    BrowserManagerError,
    ProfileNotFoundError,
    NavigationError
)

# Import core functionality (requires selenium)
try:
    from .core import (
        BrowserManager,
        BrowserConfig,
        setup_logging,
        open_browser_with_profile,
        get_cookies_automated
    )
except ImportError as e:
    # Handle case where selenium is not installed
    BrowserManager = None
    BrowserConfig = None
    setup_logging = None
    open_browser_with_profile = None
    get_cookies_automated = None
    _import_error = e

__version__ = "1.0.0"
__author__ = "Browser Manager Team"

# Define __all__ based on what's available
if BrowserManager is not None:
    __all__ = [
        'BrowserManager',
        'BrowserConfig', 
        'BrowserManagerError',
        'ProfileNotFoundError',
        'NavigationError',
        'setup_logging',
        'open_browser_with_profile',
        'get_cookies_automated'
    ]
else:
    __all__ = [
        'BrowserManagerError',
        'ProfileNotFoundError',
        'NavigationError'
    ]
