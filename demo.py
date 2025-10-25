#!/usr/bin/env python3
"""
Steganography Toolkit Demo Script
=================================

Author: [Your Name]
Date: 2024

This script demonstrates the capabilities of the steganography toolkit
with various examples and use cases.
"""

import os
import sys
from pathlib import Path

# Add the current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from stega_tool.lsb import encode_image, decode_image
from stega_tool import crypto as crypto_utils
from utils import SteganographyAnalyzer, PerformanceMonitor, format_file_size


def create_demo_image():
    """Create a simple demo image for testing."""
    from PIL import Image, ImageDraw
    
    # Create a 400x300 RGB image with a gradient
    img = Image.new('RGB', (400, 300), color='white')
    draw = ImageDraw.Draw(img)
    
    # Draw a gradient background
    for y in range(300):
        color_value = int(255 * y / 300)
        draw.line([(0, y), (400, y)], fill=(color_value, 100, 255 - color_value))
    
    # Add some text
    try:
        from PIL import ImageFont
        font = ImageFont.load_default()
    except:
        font = None
    
    draw.text((50, 50), "Steganography Demo", fill='white', font=font)
    draw.text((50, 80), "This image contains hidden data!", fill='white', font=font)
    
    demo_path = "demo_image.png"
    img.save(demo_path, format="PNG")
    print(f"✅ Created demo image: {demo_path}")
    return demo_path


def demo_basic_steganography():
    """Demonstrate basic steganography without encryption."""
    print("\n🔍 Demo 1: Basic Steganography")
    print("=" * 50)
    
    # Create demo image
    demo_image = create_demo_image()
    
    # Prepare secret message
    secret_message = "This is a secret message hidden using LSB steganography! 🕵️"
    print(f"📝 Secret message: {secret_message}")
    
    # Encode the message
    output_image = "hidden_message.png"
    try:
        encode_image(demo_image, output_image, secret_message.encode('utf-8'))
        print(f"✅ Message encoded into: {output_image}")
        
        # Decode the message
        decoded_data = decode_image(output_image)
        decoded_message = decoded_data.decode('utf-8')
        print(f"🔓 Decoded message: {decoded_message}")
        
        # Verify integrity
        if secret_message == decoded_message:
            print("✅ Message integrity verified!")
        else:
            print("❌ Message integrity check failed!")
            
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_encrypted_steganography():
    """Demonstrate steganography with encryption."""
    print("\n🔐 Demo 2: Encrypted Steganography")
    print("=" * 50)
    
    demo_image = create_demo_image()
    
    # Prepare secret data
    secret_data = "This is highly sensitive information that must be encrypted! 🔐"
    password = "MySecurePassword123!"
    
    print(f"📝 Secret data: {secret_data}")
    print(f"🔑 Password: {password}")
    
    # Encrypt the data
    encrypted_data = crypto_utils.encrypt_with_password(secret_data.encode('utf-8'), password)
    print(f"🔒 Data encrypted: {len(encrypted_data)} bytes")
    
    # Encode encrypted data
    output_image = "encrypted_hidden.png"
    try:
        encode_image(demo_image, output_image, encrypted_data)
        print(f"✅ Encrypted data encoded into: {output_image}")
        
        # Decode and decrypt
        decoded_encrypted = decode_image(output_image)
        print(f"🔓 Encrypted data extracted: {len(decoded_encrypted)} bytes")
        
        # Check if it's encrypted
        if crypto_utils.is_encrypted(decoded_encrypted):
            print("🔍 Detected encrypted payload")
            decrypted_data = crypto_utils.decrypt_with_password(decoded_encrypted, password)
            decrypted_message = decrypted_data.decode('utf-8')
            print(f"🔓 Decrypted message: {decrypted_message}")
            
            if secret_data == decrypted_message:
                print("✅ Encrypted message integrity verified!")
            else:
                print("❌ Encrypted message integrity check failed!")
        else:
            print("❌ Expected encrypted data but found plain text")
            
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_file_steganography():
    """Demonstrate hiding a file within an image."""
    print("\n📁 Demo 3: File Steganography")
    print("=" * 50)
    
    demo_image = create_demo_image()
    
    # Create a demo text file
    demo_file_content = """This is a demo file that will be hidden inside an image!

It contains multiple lines of text and demonstrates how any file
can be hidden using steganography techniques.

Features:
- Multi-line content
- Special characters: !@#$%^&*()
- Unicode: 🕵️🔐🔓
- Numbers: 1234567890

End of demo file."""
    
    demo_file_path = "demo_secret.txt"
    with open(demo_file_path, 'w', encoding='utf-8') as f:
        f.write(demo_file_content)
    
    print(f"📝 Created demo file: {demo_file_path}")
    print(f"📊 File size: {format_file_size(len(demo_file_content.encode('utf-8')))}")
    
    # Read file content
    with open(demo_file_path, 'rb') as f:
        file_data = f.read()
    
    # Encode file
    output_image = "hidden_file.png"
    password = "FilePassword123!"
    
    try:
        # Encrypt file data
        encrypted_file_data = crypto_utils.encrypt_with_password(file_data, password)
        
        # Encode into image
        encode_image(demo_image, output_image, encrypted_file_data)
        print(f"✅ File encoded into: {output_image}")
        
        # Decode and extract file
        decoded_data = decode_image(output_image)
        decrypted_file_data = crypto_utils.decrypt_with_password(decoded_data, password)
        
        # Save extracted file
        extracted_file = "extracted_secret.txt"
        with open(extracted_file, 'wb') as f:
            f.write(decrypted_file_data)
        
        print(f"🔓 File extracted to: {extracted_file}")
        
        # Verify content
        with open(extracted_file, 'r', encoding='utf-8') as f:
            extracted_content = f.read()
        
        if demo_file_content == extracted_content:
            print("✅ File integrity verified!")
        else:
            print("❌ File integrity check failed!")
            
    except Exception as e:
        print(f"❌ Error: {e}")


def demo_analysis_tools():
    """Demonstrate the analysis tools."""
    print("\n🔬 Demo 4: Analysis Tools")
    print("=" * 50)
    
    analyzer = SteganographyAnalyzer()
    
    # Analyze the demo image
    demo_image = "demo_image.png"
    if os.path.exists(demo_image):
        print(f"📊 Analyzing: {demo_image}")
        
        # Capacity analysis
        capacity_analysis = analyzer.analyze_image_capacity(demo_image)
        if "error" not in capacity_analysis:
            print(f"📐 Dimensions: {capacity_analysis['dimensions']}")
            print(f"🔢 Total pixels: {capacity_analysis['total_pixels']:,}")
            print(f"💾 Capacity: {format_file_size(capacity_analysis['capacity_bytes'])}")
            print(f"📁 File size: {format_file_size(capacity_analysis['file_size_bytes'])}")
            print(f"📈 Compression ratio: {capacity_analysis['compression_ratio']:.2f}")
        
        # Steganography detection
        detection_result = analyzer.detect_potential_steganography(demo_image)
        if "error" not in detection_result:
            print(f"🔍 Suspicion level: {detection_result['suspicion_level']}")
            print(f"📊 LSB ratio: {detection_result['lsb_distribution']['ratio']:.3f}")
            print(f"💡 Recommendation: {detection_result['recommendation']}")
    else:
        print("❌ Demo image not found. Run other demos first.")


def demo_performance_monitoring():
    """Demonstrate performance monitoring."""
    print("\n⏱️ Demo 5: Performance Monitoring")
    print("=" * 50)
    
    monitor = PerformanceMonitor()
    
    # Monitor encoding operation
    monitor.start_operation("encode_demo")
    demo_image = create_demo_image()
    secret_message = "Performance monitoring demo message!"
    
    try:
        encode_image(demo_image, "perf_test.png", secret_message.encode('utf-8'))
        monitor.end_operation("encode_demo")
        
        # Monitor decoding operation
        monitor.start_operation("decode_demo")
        decoded_data = decode_image("perf_test.png")
        monitor.end_operation("decode_demo")
        
        # Show performance summary
        summary = monitor.get_performance_summary()
        print("📊 Performance Summary:")
        for operation, data in summary.items():
            print(f"  {operation}: {data['duration']:.3f} seconds")
            
    except Exception as e:
        print(f"❌ Error: {e}")


def cleanup_demo_files():
    """Clean up demo files."""
    print("\n🧹 Cleaning up demo files...")
    
    demo_files = [
        "demo_image.png",
        "hidden_message.png", 
        "encrypted_hidden.png",
        "hidden_file.png",
        "perf_test.png",
        "demo_secret.txt",
        "extracted_secret.txt"
    ]
    
    for file_path in demo_files:
        if os.path.exists(file_path):
            os.remove(file_path)
            print(f"🗑️ Removed: {file_path}")


def main():
    """Run all demonstrations."""
    print("🕵️ Steganography Toolkit Demo")
    print("=" * 60)
    print("This demo showcases the capabilities of the steganography toolkit.")
    print("Author: [Your Name]")
    print("=" * 60)
    
    try:
        # Run all demos
        demo_basic_steganography()
        demo_encrypted_steganography()
        demo_file_steganography()
        demo_analysis_tools()
        demo_performance_monitoring()
        
        print("\n🎉 All demos completed successfully!")
        print("\nKey Features Demonstrated:")
        print("✅ Basic LSB steganography")
        print("✅ Encrypted steganography")
        print("✅ File hiding capabilities")
        print("✅ Analysis and detection tools")
        print("✅ Performance monitoring")
        
    except KeyboardInterrupt:
        print("\n⏹️ Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo failed with error: {e}")
    finally:
        # Ask user if they want to clean up
        try:
            response = input("\n🧹 Clean up demo files? (y/n): ").lower().strip()
            if response in ['y', 'yes']:
                cleanup_demo_files()
                print("✅ Cleanup completed!")
            else:
                print("📁 Demo files preserved for inspection")
        except:
            pass


if __name__ == "__main__":
    main()
