import barcode
from barcode.writer import ImageWriter
from pathlib import Path
from datetime import datetime
from typing import Optional
import cv2
from pyzbar import pyzbar
from PIL import Image


class BarcodeService:
    """Barcode generation and scanning"""
    
    @staticmethod
    def generate_barcode_number() -> str:
        """Generate unique barcode from timestamp"""
        # Remove century from year (2024 -> 24)
        timestamp = datetime.now().strftime('%y%m%d%H%M%S')
        return timestamp.ljust(13, '0')  # Pad to 13 digits
    
    @staticmethod
    def create_barcode_image(code: str, output_path: str = None) -> str:
        """Create barcode image file"""
        if not output_path:
            output_path = Path.home() / 'Desktop' / f'barcode_{code}'
        
        # Use Code39 format
        code39 = barcode.get('code39', code, writer=ImageWriter())
        filename = code39.save(str(output_path))
        
        return filename
    
    @staticmethod
    def decode_from_image(image_path: str) -> Optional[str]:
        """Decode barcode from image file"""
        try:
            # Try with PIL first
            img = Image.open(image_path)
            decoded = pyzbar.decode(img)
            
            if decoded:
                return decoded[0].data.decode('utf-8')
            
            # Try with OpenCV
            img_cv = cv2.imread(image_path)
            decoded = pyzbar.decode(img_cv)
            
            if decoded:
                return decoded[0].data.decode('utf-8')
            
            return None
            
        except Exception as e:
            print(f'Barcode decode error: {e}')
            return None
    
    @staticmethod
    def decode_from_webcam() -> Optional[str]:
        """Decode barcode from webcam (single capture)"""
        try:
            cap = cv2.VideoCapture(0)
            
            if not cap.isOpened():
                return None
            
            # Try to capture and decode for 10 seconds
            for _ in range(100):  # 10 seconds at ~10fps
                ret, frame = cap.read()
                if not ret:
                    continue
                
                decoded = pyzbar.decode(frame)
                if decoded:
                    cap.release()
                    return decoded[0].data.decode('utf-8')
                
                cv2.waitKey(100)
            
            cap.release()
            return None
            
        except Exception as e:
            print(f'Webcam barcode error: {e}')
            return None
