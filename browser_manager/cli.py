"""
Command-line interface for the Browser Manager library.

This module provides the CLI interface for browser automation with persistent
Chrome profiles. It imports the core functionality from the browser_manager
package and provides a command-line interface for it.
"""

import argparse
import sys
from .core import BrowserManager, BrowserConfig, setup_logging


def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='Open browser with Chrome profile and navigate to URL',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Using default profile directory (chrome_profiles/default):
  %(prog)s --url https://example.com
  %(prog)s -u https://example.com --save-cookies exported.json
  %(prog)s -u https://example.com --verbose
  
  # Quiet mode (errors only):
  %(prog)s --url https://example.com --quiet
  %(prog)s -u https://example.com -q --verbose  # Shows only verbose output and errors
  
  # Using custom profile directory:
  %(prog)s --url https://example.com --profile ./my_profile
  %(prog)s -u https://example.com -p ./profiles/work --save-cookies exported.json --quiet
        """
    )
    
    parser.add_argument('--url', '-u',
                       required=True,
                       help='URL to visit (required)')
    
    parser.add_argument('--profile', '-p',
                       default='chrome_profiles/default',
                       help='Path to Chrome profile directory (default: chrome_profiles/default, creates if doesn\'t exist)')
    
    parser.add_argument('--headless',
                       action='store_true',
                       help='Run browser in headless mode')
    
    parser.add_argument('--wait', '-w',
                       type=int,
                       default=5,
                       help='Time to wait after loading page in seconds (default: 5)')
    
    parser.add_argument('--save-cookies', '-s',
                       help='Save final cookies to specified JSON file when closing')
    
    parser.add_argument('--verbose', '-v',
                       action='store_true',
                       help='Show detailed debug output including cookie analysis')
    
    parser.add_argument('--quiet', '-q',
                       action='store_true',
                       help='Suppress all output except errors (verbose output still shown if --verbose is also set)')
    
    return parser.parse_args()


def main():
    """Main function."""
    args = parse_arguments()
    
    # Set up logging for the main function
    logger = setup_logging(quiet=args.quiet, verbose=args.verbose)
    
    try:
        # Create browser configuration
        config = BrowserConfig(
            profile_path=args.profile,
            headless=args.headless,
            wait_time=args.wait
        )
        
        # Open browser with profile
        with BrowserManager(config, quiet=args.quiet, verbose=args.verbose) as browser:
            browser.navigate_to(args.url)
            
            if args.verbose:
                browser.analyze_cookies(args.url)
            
            logger.info("\n✅ Done! Browser window is open.")
            logger.info("   Press ENTER to close the browser and exit...")
            
            # Wait for user to press Enter
            input()
            
            if args.save_cookies:
                browser.save_cookies_to_file(args.save_cookies)
                
    except Exception as e:
        logger.error(f"✗ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
