# Steganography Toolkit 🕵️‍♂️

**Author:** Harsh Patidar 
**Date:** 2025 

## Overview
This is my personal steganography toolkit that I developed to explore the fascinating world of hiding information within digital images. The project provides a complete solution for hiding and extracting text or arbitrary files inside PNG images using Least Significant Bit (LSB) encoding techniques.

### What I Built
- **Core Library**: Robust Python library for LSB encode/decode operations
- **Security Layer**: Optional password-based encryption using Fernet/AES
- **Command Line Interface**: Full-featured CLI for power users
- **Graphical Interface**: User-friendly Tkinter GUI for easy demonstration
- **Video Support**: Advanced frame-sequence steganography for video content

## Key Features I Implemented
- **Lossless Encoding**: PNG-only support to preserve pixel data integrity
- **Efficient Storage**: Uses 1 LSB per RGB channel (3 bits/pixel) for optimal capacity
- **Smart Validation**: Built-in capacity checking with clear error messages
- **Robust Format**: Custom payload format with magic header and length for reliable extraction
- **Military-Grade Security**: Optional encryption using PBKDF2 + Fernet/AES
- **Video Steganography**: Advanced frame-sequence support for hiding data across video frames
- **Cross-Platform**: Works on Windows, macOS, and Linux

## Getting Started

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Installation
1. **Clone or download this repository**
   ```bash
   git clone https://github.com/hpatidar1003/final-project-.git
   cd final-project-
   ```

2. **Set up a virtual environment (recommended)**
   ```bash
   python -m venv .venv
   # On Windows:
   .venv\Scripts\activate
   # On macOS/Linux:
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

### Usage Examples
#### Command Line Interface (CLI)

**Basic text encoding:**
```bash
python -m stega_tool.cli encode --in input.png --out output.png --text "My secret message"
```

**Encrypted text encoding:**
```bash
python -m stega_tool.cli encode --in input.png --out output.png --text "Top secret" --password "mySecurePassword"
```

**File encoding with encryption:**
```bash
python -m stega_tool.cli encode --in input.png --out output.png --file secret_document.pdf --password "mySecurePassword"
```

**Decoding (auto-detects encryption):**
```bash
python -m stega_tool.cli decode --in output.png --out extracted_file.bin --password "mySecurePassword"
```

#### Graphical User Interface (GUI)
For a user-friendly experience, launch the GUI:
```bash
python -m stega_tool.gui
```

#### Video Steganography
**Encode across video frames:**
```bash
python -m stega_tool.cli video-encode --in-dir frames_input --out-dir frames_output --text "Hidden in video" --password "secure"
```

**Decode from video frames:**
```bash
python -m stega_tool.cli video-decode --in-dir frames_output --expect-text --password "secure"
```

## Technical Details & Considerations

### Important Notes
- **Format Requirements**: Only PNG images are supported to preserve lossless pixel data. JPEG compression destroys hidden information.
- **Capacity Calculation**: Available bytes ≈ floor((width × height × 3) / 8) minus header overhead. Larger payloads require larger images.
- **Security Considerations**: While encryption protects payload content, steganalysis can still detect statistical anomalies. Use responsibly and don't rely solely on steganography for high-security applications.
- **Video Processing**: Works with PNG frame sequences, not compressed video containers. Use external tools to extract/assemble frames as needed.

### Performance Characteristics
- **Encoding Speed**: ~1-5 seconds for typical images (depends on image size and payload)
- **Memory Usage**: Minimal - processes images in chunks
- **Compatibility**: Tested on Python 3.8+ across Windows, macOS, and Linux

## Project Architecture

```
steganography-toolkit/
├── stega_tool/              # Main package directory
│   ├── __init__.py         # Package initialization
│   ├── lsb.py              # Core LSB encoding/decoding engine
│   ├── crypto.py           # Encryption utilities (PBKDF2 + Fernet)
│   ├── cli.py              # Command-line interface
│   ├── gui.py              # Tkinter graphical interface
│   └── video.py            # Video frame sequence processing
├── main.py                 # Entry point (CLI/GUI router)
├── config.py               # Configuration settings
├── utils.py                # Utility functions
├── demo.py                 # Demo script
├── requirements.txt        # Python dependencies
├── requirements-dev.txt    # Development dependencies
├── DEVELOPMENT.md          # Development guidelines
├── LICENSE                 # MIT License
└── README.md              # This documentation
```

### Core Components I Developed
- **`lsb.py`**: The heart of the system - implements LSB steganography with robust error handling
- **`crypto.py`**: Security layer using industry-standard encryption (PBKDF2 + Fernet)
- **`cli.py`**: Comprehensive command-line interface with subcommands
- **`gui.py`**: User-friendly graphical interface built with Tkinter
- **`video.py`**: Advanced multi-frame steganography for video content
- **`utils.py`**: Advanced analysis tools and performance monitoring
- **`demo.py`**: Comprehensive demonstration script

## Development Journey

This project represents my exploration into the fascinating field of steganography and digital forensics. I built this toolkit to understand how information can be hidden in plain sight within digital images, and to create a practical tool for educational and research purposes.

### What I Learned
- **LSB Techniques**: Deep dive into least significant bit manipulation
- **Cryptography Integration**: Combining steganography with encryption for layered security
- **Image Processing**: Working with PIL/Pillow for pixel-level manipulation
- **GUI Development**: Creating intuitive interfaces with Tkinter
- **CLI Design**: Building robust command-line tools with argparse
- **Analysis Tools**: Implementing steganography detection and capacity analysis

### Future Enhancements
- Support for additional image formats (BMP, TIFF)
- Advanced steganography algorithms (DCT-based)
- Steganalysis detection capabilities
- Batch processing features
- Web-based interface

## License
MIT License - Feel free to use, modify, and distribute!

---

*Built with ❤️ and Python*

## Repository Information

**GitHub Repository:** https://github.com/hpatidar1003/final-project-
