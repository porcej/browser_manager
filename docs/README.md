# Browser Manager

A Python library for managing Chrome browser instances with persistent profiles. This tool provides a clean, object-oriented interface for browser automation with support for persistent Chrome profiles, cookie management, and various browser configurations.

## Features

- **Persistent Chrome Profiles**: Maintain login sessions across browser restarts
- **Cookie Management**: Extract, analyze, and save cookies from web pages
- **Context Manager Support**: Clean resource management with `with` statements
- **Configurable Logging**: Control output verbosity with quiet/verbose modes
- **Type Hints**: Full type annotations for better IDE support
- **Error Handling**: Proper exception hierarchy with meaningful error messages
- **CLI Interface**: Command-line tool for quick browser automation tasks

## Installation

```bash
# Install dependencies
pip install selenium webdriver-manager
```

## Usage

### As a Library

```python
from browser_manager import BrowserManager, BrowserConfig

# Simple usage
with BrowserManager() as browser:
    browser.navigate_to("https://example.com")
    cookies = browser.get_cookies()

# Advanced usage with custom configuration
config = BrowserConfig(
    profile_path="work_profile",
    headless=True,
    wait_time=10
)

with BrowserManager(config, verbose=True) as browser:
    browser.navigate_to("https://example.com")
    browser.analyze_cookies("https://example.com")
    browser.save_cookies_to_file("cookies.json")
```

### As a Command-Line Tool

```bash
# Basic usage
python cli.py --url https://example.com

# With custom profile
python cli.py --url https://example.com --profile ./my_profile

# Verbose mode with cookie analysis
python cli.py --url https://example.com --verbose

# Quiet mode (errors only)
python cli.py --url https://example.com --quiet

# Save cookies to file
python cli.py --url https://example.com --save-cookies exported.json
```

### Legacy Compatibility

The original `check_cookies.py` script still works exactly as before:

```bash
python check_cookies.py --url https://example.com --verbose
```

## API Reference

### BrowserManager

The main class for browser automation.

```python
class BrowserManager:
    def __init__(self, config: BrowserConfig = None, quiet: bool = False, verbose: bool = False)
    def start_browser(self) -> None
    def close_browser(self) -> None
    def navigate_to(self, url: str) -> None
    def get_cookies(self) -> List[Dict]
    def save_cookies_to_file(self, filename: str) -> None
    def analyze_cookies(self, url: str) -> None
```

### BrowserConfig

Configuration class for browser settings.

```python
@dataclass
class BrowserConfig:
    profile_path: str = "chrome_profiles/default"
    headless: bool = False
    wait_time: int = 5
    chrome_options: List[str] = ["--no-sandbox", "--disable-dev-shm-usage"]
```

### Exceptions

- `BrowserManagerError`: Base exception for all browser-related errors
- `ProfileNotFoundError`: Raised when profile directory cannot be created
- `NavigationError`: Raised when navigation fails

## Examples

### Basic Browser Automation

```python
from browser_manager import BrowserManager

with BrowserManager() as browser:
    browser.navigate_to("https://example.com")
    # Browser will automatically close when exiting the context
```

### Cookie Analysis

```python
from browser_manager import BrowserManager, BrowserConfig

config = BrowserConfig(profile_path="my_profile")
with BrowserManager(config, verbose=True) as browser:
    browser.navigate_to("https://example.com")
    browser.analyze_cookies("https://example.com")
    # Shows formatted table of all cookies
```

### Headless Automation

```python
from browser_manager import BrowserManager, BrowserConfig

config = BrowserConfig(headless=True, wait_time=3)
with BrowserManager(config, quiet=True) as browser:
    browser.navigate_to("https://example.com")
    cookies = browser.get_cookies()
    print(f"Found {len(cookies)} cookies")
```

### Custom Chrome Options

```python
from browser_manager import BrowserManager, BrowserConfig

config = BrowserConfig(
    profile_path="test_profile",
    chrome_options=["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"]
)

with BrowserManager(config) as browser:
    browser.navigate_to("https://example.com")
```

## File Structure

```
tools/
├── browser_manager.py    # Core library functionality
├── cli.py               # New CLI interface
├── check_cookies.py     # Legacy CLI script (backward compatibility)
├── __init__.py          # Package initialization
└── README.md           # This file
```

## Logging

The library uses Python's standard logging module with configurable levels:

- **ERROR**: Only error messages (quiet mode)
- **INFO**: Normal operational messages (default)
- **DEBUG**: Detailed messages (verbose mode)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is open source. Please check the license file for details.
