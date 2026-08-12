# Custom ROM Integrity Validator

A modern, multi-threaded Python desktop application built with CustomTkinter to calculate and verify cryptographic hashes of Android Custom ROMs and recovery images. This utility prevents soft-bricking by ensuring massive `.zip` and `.img` files are not corrupted before flashing them via fastboot or recovery.

## Features
* **Multi-Threaded Processing:** Calculates hashes for massive files (3GB+) in the background without freezing the UI.
* **Algorithm Support:** Easily switch between SHA-256, MD5, and SHA-1 hashing algorithms.
* **Live Progress Tracking:** Visual progress bar tracking chunk-based file reading.
* **Safety First:** Instantly compares the calculated hash against the developer's provided signature with clear pass/fail visual feedback.

## Requirements
* Python 3.x
* CustomTkinter library

## Installation & Usage
1. Clone the repository.
2. Install dependencies: `pip install -r requirements.txt`
3. Run the application: `python validator.py`