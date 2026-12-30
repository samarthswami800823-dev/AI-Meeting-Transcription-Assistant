import os
import sys
import cv2
import pytesseract

# Set Tesseract path for Windows
if sys.platform.startswith('win'):
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

image_path = "yy.jpg"

print("--- DIAGNOSTIC START ---")

# Step 1: Check if image file exists
if not os.path.exists(image_path):
    print(f"ERROR: Image file '{image_path}' not found in folder: {os.getcwd()}")
    sys.exit()
else:
    print(f"1. Image found: {image_path}")

# Step 2: Test OpenCV image loading
img = cv2.imread(image_path)
if img is None:
    print("ERROR: OpenCV could not read the image file.")
    sys.exit()
else:
    print(f"2. Image loaded successfully (Dimensions: {img.shape})")

# Step 3: Run OCR directly
try:
    text = pytesseract.image_to_string(img)
    print("3. Tesseract ran successfully!")
    print("--- EXTRACTED TEXT ---")
    if text.strip():
        print(text)
    else:
        print("[WARNING: Tesseract completed, but found 0 characters in the image.]")
except Exception as e:
    print(f"ERROR running Tesseract: {e}")

print("--- DIAGNOSTIC END ---")