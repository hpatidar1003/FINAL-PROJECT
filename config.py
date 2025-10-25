"""
Configuration Settings for Steganography Toolkit
================================================

Author: [Your Name]
Date: 2024

This module contains all configuration settings and constants
used throughout the steganography toolkit.
"""

from __future__ import annotations

import os
from pathlib import Path

# Application metadata
APP_NAME = "Steganography Toolkit"
APP_VERSION = "1.0.0"
APP_AUTHOR = "[Your Name]"
APP_DESCRIPTION = "Advanced LSB steganography toolkit for hiding secrets in images"

# File paths and directories
BASE_DIR = Path(__file__).parent
TEMP_DIR = BASE_DIR / "temp"
LOG_DIR = BASE_DIR / "logs"

# Ensure directories exist
TEMP_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)

# Steganography settings
MAGIC_HEADER = b"STEGAPAY"  # Custom magic identifier
HEADER_SIZE = len(MAGIC_HEADER) + 4  # Magic + length field
MAX_PAYLOAD_SIZE = 10 * 1024 * 1024  # 10MB maximum payload

# Encryption settings
PBKDF2_ITERATIONS = 200_000
SALT_SIZE = 16
ENCRYPTION_MAGIC = b"STEGAENC"

# GUI settings
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
MIN_WINDOW_WIDTH = 700
MIN_WINDOW_HEIGHT = 500

# Supported file formats
SUPPORTED_IMAGE_FORMATS = [".png"]
SUPPORTED_VIDEO_FORMATS = [".mp4", ".avi", ".mov"]

# Logging configuration
LOG_LEVEL = os.getenv("STEGA_LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Performance settings
CHUNK_SIZE = 8192  # For file processing
MAX_MEMORY_USAGE = 100 * 1024 * 1024  # 100MB

# Security settings
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128
