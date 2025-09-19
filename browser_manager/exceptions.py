"""
Custom exceptions for the Browser Manager library.
"""


class BrowserManagerError(Exception):
    """Base exception for browser manager errors."""
    pass


class ProfileNotFoundError(BrowserManagerError):
    """Raised when profile directory cannot be found or created."""
    pass


class NavigationError(BrowserManagerError):
    """Raised when navigation fails."""
    pass
