#!/usr/bin/env python3
"""
Legacy CLI script - imports from the new modular structure.

This script maintains backward compatibility while using the new
modular browser_manager library.
"""

from browser_manager import open_browser_with_profile, setup_logging
import argparse
import sys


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
        # Open browser with profile
        open_browser_with_profile(
            url=args.url,
            headless=args.headless,
            wait_time=args.wait,
            save_cookies_file=args.save_cookies,
            profile_path=args.profile,
            verbose=args.verbose,
            quiet=args.quiet
        )
    except Exception as e:
        logger.error(f"✗ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()