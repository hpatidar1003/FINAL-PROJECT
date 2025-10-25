"""
Steganography Toolkit - Main Entry Point
========================================

Author: HARSH PATIDAR
Date: 2025
Description: A comprehensive steganography toolkit for hiding and extracting
             information within PNG images using LSB techniques.

This is the main entry point that intelligently routes between CLI and GUI modes
based on command line arguments.
"""

from __future__ import annotations

import sys


def main() -> int:
    """
    Main entry point for the steganography toolkit.
    
    Intelligently routes to CLI mode if arguments are provided,
    otherwise launches the user-friendly GUI interface.
    
    Returns:
        int: Exit code (0 for success, 1 for error)
    """
    # Smart routing: CLI for power users, GUI for beginners
    if len(sys.argv) > 1:
        # Use local cli module
        from cli import main as cli_main
        return cli_main(sys.argv[1:])
    else:
        # Use local gui module
        from gui import main as gui_main
        gui_main()
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
