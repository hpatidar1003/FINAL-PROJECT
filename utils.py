"""
Utility Functions for Steganography Toolkit
==========================================

Author: [Your Name]
Date: 2024

This module contains utility functions and helper classes
that enhance the functionality of the steganography toolkit.
"""

from __future__ import annotations

import hashlib
import logging
import time
from pathlib import Path
from typing import Optional, Tuple

from PIL import Image

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class SteganographyAnalyzer:
    """
    Advanced analyzer for steganographic content detection and analysis.
    
    This class provides tools to analyze images for potential
    steganographic content and estimate capacity.
    """
    
    def __init__(self):
        self.analysis_results = {}
    
    def analyze_image_capacity(self, image_path: str) -> dict:
        """
        Analyze an image to determine its steganographic capacity.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            dict: Analysis results including capacity, dimensions, etc.
        """
        try:
            with Image.open(image_path) as img:
                if img.mode != "RGB":
                    img = img.convert("RGB")
                
                width, height = img.size
                total_pixels = width * height
                capacity_bytes = (total_pixels * 3) // 8
                
                # Calculate file size
                file_size = Path(image_path).stat().st_size
                
                analysis = {
                    "dimensions": (width, height),
                    "total_pixels": total_pixels,
                    "capacity_bytes": capacity_bytes,
                    "capacity_mb": capacity_bytes / (1024 * 1024),
                    "file_size_bytes": file_size,
                    "file_size_mb": file_size / (1024 * 1024),
                    "compression_ratio": file_size / capacity_bytes if capacity_bytes > 0 else 0,
                    "format": img.format,
                    "mode": img.mode
                }
                
                logger.info(f"Analyzed {image_path}: {capacity_bytes} bytes capacity")
                return analysis
                
        except Exception as e:
            logger.error(f"Error analyzing {image_path}: {e}")
            return {"error": str(e)}
    
    def detect_potential_steganography(self, image_path: str) -> dict:
        """
        Detect potential steganographic content in an image.
        
        This is a basic implementation that looks for statistical
        anomalies that might indicate hidden data.
        """
        try:
            with Image.open(image_path) as img:
                if img.mode != "RGB":
                    img = img.convert("RGB")
                
                pixels = list(img.getdata())
                
                # Analyze LSB distribution
                lsb_counts = [0, 0]
                for r, g, b in pixels:
                    lsb_counts[r & 1] += 1
                    lsb_counts[g & 1] += 1
                    lsb_counts[b & 1] += 1
                
                total_lsbs = sum(lsb_counts)
                lsb_ratio = lsb_counts[1] / total_lsbs if total_lsbs > 0 else 0
                
                # Normal LSB distribution should be close to 0.5
                anomaly_score = abs(lsb_ratio - 0.5) * 2
                
                detection_result = {
                    "lsb_distribution": {
                        "zeros": lsb_counts[0],
                        "ones": lsb_counts[1],
                        "ratio": lsb_ratio
                    },
                    "anomaly_score": anomaly_score,
                    "suspicion_level": self._get_suspicion_level(anomaly_score),
                    "recommendation": self._get_recommendation(anomaly_score)
                }
                
                logger.info(f"Steganography detection for {image_path}: {detection_result['suspicion_level']}")
                return detection_result
                
        except Exception as e:
            logger.error(f"Error detecting steganography in {image_path}: {e}")
            return {"error": str(e)}
    
    def _get_suspicion_level(self, anomaly_score: float) -> str:
        """Convert anomaly score to suspicion level."""
        if anomaly_score < 0.1:
            return "Low"
        elif anomaly_score < 0.3:
            return "Medium"
        else:
            return "High"
    
    def _get_recommendation(self, anomaly_score: float) -> str:
        """Get recommendation based on anomaly score."""
        if anomaly_score < 0.1:
            return "Image appears normal"
        elif anomaly_score < 0.3:
            return "Consider further analysis"
        else:
            return "High probability of hidden content"


class PerformanceMonitor:
    """
    Monitor and track performance metrics for steganographic operations.
    """
    
    def __init__(self):
        self.operations = {}
        self.start_time = None
    
    def start_operation(self, operation_name: str):
        """Start timing an operation."""
        self.start_time = time.time()
        self.operations[operation_name] = {
            "start_time": self.start_time,
            "end_time": None,
            "duration": None
        }
        logger.info(f"Started operation: {operation_name}")
    
    def end_operation(self, operation_name: str):
        """End timing an operation."""
        if operation_name in self.operations and self.start_time:
            end_time = time.time()
            duration = end_time - self.start_time
            self.operations[operation_name]["end_time"] = end_time
            self.operations[operation_name]["duration"] = duration
            logger.info(f"Completed operation '{operation_name}' in {duration:.2f} seconds")
    
    def get_performance_summary(self) -> dict:
        """Get a summary of all tracked operations."""
        summary = {}
        for op_name, op_data in self.operations.items():
            if op_data["duration"] is not None:
                summary[op_name] = {
                    "duration": op_data["duration"],
                    "start_time": op_data["start_time"],
                    "end_time": op_data["end_time"]
                }
        return summary


def calculate_file_hash(file_path: str, algorithm: str = "sha256") -> str:
    """
    Calculate hash of a file for integrity verification.
    
    Args:
        file_path: Path to the file
        algorithm: Hash algorithm to use (default: sha256)
        
    Returns:
        str: Hexadecimal hash of the file
    """
    hash_obj = hashlib.new(algorithm)
    
    try:
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_obj.update(chunk)
        return hash_obj.hexdigest()
    except Exception as e:
        logger.error(f"Error calculating hash for {file_path}: {e}")
        return ""


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        str: Formatted size string
    """
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"


def validate_image_file(file_path: str) -> Tuple[bool, str]:
    """
    Validate that a file is a supported image format.
    
    Args:
        file_path: Path to the file to validate
        
    Returns:
        Tuple[bool, str]: (is_valid, error_message)
    """
    try:
        path = Path(file_path)
        if not path.exists():
            return False, "File does not exist"
        
        if not path.suffix.lower() == ".png":
            return False, "Only PNG files are supported"
        
        # Try to open with PIL to verify it's a valid image
        with Image.open(file_path) as img:
            img.verify()
        
        return True, ""
        
    except Exception as e:
        return False, f"Invalid image file: {e}"


def create_backup(file_path: str) -> Optional[str]:
    """
    Create a backup of a file before modification.
    
    Args:
        file_path: Path to the file to backup
        
    Returns:
        Optional[str]: Path to backup file, or None if failed
    """
    try:
        path = Path(file_path)
        backup_path = path.with_suffix(f"{path.suffix}.backup")
        
        # If backup already exists, add timestamp
        if backup_path.exists():
            timestamp = int(time.time())
            backup_path = path.with_suffix(f"{path.suffix}.backup.{timestamp}")
        
        # Copy file
        import shutil
        shutil.copy2(file_path, backup_path)
        
        logger.info(f"Created backup: {backup_path}")
        return str(backup_path)
        
    except Exception as e:
        logger.error(f"Failed to create backup for {file_path}: {e}")
        return None
