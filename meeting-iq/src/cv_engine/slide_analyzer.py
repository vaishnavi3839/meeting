"""OCR slides using Tesseract."""

import cv2
import numpy as np
from typing import List, Dict, Optional, Tuple
import logging
from dataclasses import dataclass
from pathlib import Path
import pytesseract
from PIL import Image

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class SlideText:
    """Extracted text from slide."""
    frame_number: int
    timestamp: float
    text: str
    confidence: float
    bbox: Optional[Tuple[int, int, int, int]]  # (x, y, width, height)


class SlideAnalyzer:
    """OCR slides using Tesseract."""
    
    def __init__(self, tesseract_cmd: Optional[str] = None):
        """
        Initialize slide analyzer.
        
        Args:
            tesseract_cmd: Path to tesseract executable (if not in PATH)
        """
        if tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
        
        # Verify Tesseract is available
        try:
            version = pytesseract.get_tesseract_version()
            logger.info(f"Tesseract version {version} initialized")
        except Exception as e:
            logger.warning(f"Tesseract not found or not accessible: {str(e)}")
            logger.warning("Slide OCR will not work. Install Tesseract: https://github.com/tesseract-ocr/tesseract")
    
    def extract_text_from_frame(
        self,
        frame: np.ndarray,
        frame_number: int = 0,
        timestamp: float = 0.0,
        preprocess: bool = True
    ) -> SlideText:
        """
        Extract text from a single frame.
        
        Args:
            frame: Input image frame (BGR format)
            frame_number: Frame number
            timestamp: Frame timestamp in seconds
            preprocess: Whether to preprocess image for better OCR
            
        Returns:
            SlideText object
        """
        if frame is None:
            logger.warning("Empty frame provided")
            return SlideText(
                frame_number=frame_number,
                timestamp=timestamp,
                text="",
                confidence=0.0,
                bbox=None
            )
        
        try:
            # Preprocess image for better OCR
            if preprocess:
                processed_frame = self._preprocess_image(frame)
            else:
                processed_frame = frame
            
            # Convert to PIL Image
            pil_image = Image.fromarray(cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB))
            
            # Run OCR
            ocr_data = pytesseract.image_to_data(
                pil_image,
                output_type=pytesseract.Output.DICT,
                config='--psm 6'  # Assume uniform block of text
            )
            
            # Extract text and confidence
            texts = []
            confidences = []
            
            for i in range(len(ocr_data['text'])):
                text = ocr_data['text'][i].strip()
                conf = int(ocr_data['conf'][i])
                
                if text and conf > 0:
                    texts.append(text)
                    confidences.append(conf)
            
            combined_text = ' '.join(texts)
            avg_confidence = np.mean(confidences) if confidences else 0.0
            
            # Calculate bounding box (if text detected)
            bbox = None
            if ocr_data['left'] and ocr_data['top']:
                valid_indices = [i for i in range(len(ocr_data['text'])) if ocr_data['text'][i].strip()]
                if valid_indices:
                    x = min(ocr_data['left'][i] for i in valid_indices)
                    y = min(ocr_data['top'][i] for i in valid_indices)
                    w = max(ocr_data['left'][i] + ocr_data['width'][i] for i in valid_indices) - x
                    h = max(ocr_data['top'][i] + ocr_data['height'][i] for i in valid_indices) - y
                    bbox = (x, y, w, h)
            
            return SlideText(
                frame_number=frame_number,
                timestamp=timestamp,
                text=combined_text,
                confidence=avg_confidence / 100.0,  # Normalize to [0, 1]
                bbox=bbox
            )
            
        except Exception as e:
            logger.error(f"OCR failed for frame {frame_number}: {str(e)}")
            return SlideText(
                frame_number=frame_number,
                timestamp=timestamp,
                text="",
                confidence=0.0,
                bbox=None
            )
    
    def _preprocess_image(self, frame: np.ndarray) -> np.ndarray:
        """
        Preprocess image for better OCR results.
        
        Args:
            frame: Input image frame
            
        Returns:
            Preprocessed image
        """
        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Apply adaptive thresholding
        thresh = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 11, 2
        )
        
        # Denoise
        denoised = cv2.fastNlMeansDenoising(thresh, None, 10, 7, 21)
        
        # Convert back to BGR for consistency
        return cv2.cvtColor(denoised, cv2.COLOR_GRAY2BGR)
    
    def extract_text_from_video(
        self,
        video_path: str,
        sample_rate: int = 10,
        start_time: float = 0.0,
        end_time: Optional[float] = None
    ) -> List[SlideText]:
        """
        Extract text from video frames (useful for slide presentations).
        
        Args:
            video_path: Path to video file
            sample_rate: Sample every N seconds (default: 10)
            start_time: Start time in seconds (default: 0.0)
            end_time: End time in seconds (None = end of video)
            
        Returns:
            List of SlideText objects
        """
        video_path = Path(video_path)
        if not video_path.exists():
            raise FileNotFoundError(f"Video file not found: {video_path}")
        
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            raise ValueError(f"Could not open video file: {video_path}")
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps if fps > 0 else 0
        
        if end_time is None:
            end_time = duration
        
        # Calculate frame sampling
        frame_interval = int(fps * sample_rate) if fps > 0 else sample_rate * 30
        start_frame = int(start_time * fps) if fps > 0 else 0
        end_frame = int(end_time * fps) if fps > 0 else total_frames
        
        slide_texts = []
        frame_number = 0
        processed_count = 0
        
        logger.info(f"Extracting text from video: {video_path}")
        logger.info(f"Sampling every {sample_rate}s ({frame_interval} frames)")
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Skip frames before start_time
                if frame_number < start_frame:
                    frame_number += 1
                    continue
                
                # Stop after end_time
                if frame_number >= end_frame:
                    break
                
                # Sample frames based on sample_rate
                if frame_number % frame_interval == 0 or frame_number == start_frame:
                    timestamp = frame_number / fps if fps > 0 else frame_number / 30.0
                    
                    logger.debug(f"Extracting text from frame {frame_number} at {timestamp:.2f}s")
                    slide_text = self.extract_text_from_frame(frame, frame_number, timestamp)
                    
                    # Only include frames with detected text
                    if slide_text.text.strip():
                        slide_texts.append(slide_text)
                        processed_count += 1
                
                frame_number += 1
                
                # Progress logging
                if processed_count % 5 == 0 and processed_count > 0:
                    logger.info(f"Processed {processed_count} frames with text")
        
        finally:
            cap.release()
        
        logger.info(f"Text extraction complete. Found text in {len(slide_texts)} frames")
        
        return slide_texts
