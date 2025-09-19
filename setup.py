#!/usr/bin/env python3
"""
Setup script for the Browser Manager package.

This script allows the package to be installed via pip and provides
entry points for command-line usage.
"""

from setuptools import setup, find_packages
import os

# Read the README file
def read_readme():
    readme_path = os.path.join(os.path.dirname(__file__), 'docs', 'README.md')
    if os.path.exists(readme_path):
        with open(readme_path, 'r', encoding='utf-8') as f:
            return f.read()
    return "Browser Manager - A library for managing Chrome browser instances with persistent profiles."

# Read requirements
def read_requirements():
    requirements_path = os.path.join(os.path.dirname(__file__), 'requirements.txt')
    if os.path.exists(requirements_path):
        with open(requirements_path, 'r', encoding='utf-8') as f:
            return [line.strip() for line in f if line.strip() and not line.startswith('#')]
    return [
        'selenium>=4.0.0',
        'webdriver-manager>=3.8.0'
    ]

setup(
    name="browser-manager",
    version="1.0.0",
    author="Browser Manager Team",
    author_email="team@browsermanager.dev",
    description="A library for managing Chrome browser instances with persistent profiles",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/browsermanager/browser-manager",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Software Development :: Testing",
        "Topic :: Internet :: WWW/HTTP :: Browsers",
    ],
    python_requires=">=3.8",
    install_requires=read_requirements(),
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-cov>=2.0",
            "black>=21.0",
            "flake8>=3.8",
            "mypy>=0.800",
        ],
        "test": [
            "pytest>=6.0",
            "pytest-cov>=2.0",
            "pytest-mock>=3.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "browser-manager=browser_manager.cli:main",
            "check-cookies=browser_manager.scripts.check_cookies:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
    keywords="browser automation selenium chrome profiles cookies web scraping",
    project_urls={
        "Bug Reports": "https://github.com/browsermanager/browser-manager/issues",
        "Source": "https://github.com/browsermanager/browser-manager",
        "Documentation": "https://browsermanager.readthedocs.io/",
    },
)
