"""Face detection using MediaPipe FaceMesh."""

import cv2
import mediapipe as mp
import numpy as np
from typing import List, Tuple, Optional
import logging
from dataclasses import dataclass

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class FaceDetection:
    """Face detection result."""
    face_id: int
    bbox: Tuple[int, int, int, int]  # (x, y, width, height)
    landmarks: np.ndarray
    confidence: float


class FaceDetector:
    """Detect faces using MediaPipe FaceMesh (max 10 faces)."""
    
    def __init__(self, max_faces: int = 10):
        """
        Initialize face detector.
        
        Args:
            max_faces: Maximum number of faces to detect (default: 10)
        """
        self.max_faces = max_faces
        self.mp_face_mesh = mp.solutions.face_mesh
        self.mp_drawing = mp.solutions.drawing_utils
        
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=self.max_faces,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        logger.info(f"FaceDetector initialized with max_faces={max_faces}")
    
    def detect_faces(self, frame: np.ndarray) -> List[FaceDetection]:
        """
        Detect faces in a frame.
        
        Args:
            frame: Input image frame (BGR format)
            
        Returns:
            List of FaceDetection objects
        """
        if frame is None:
            logger.warning("Empty frame provided")
            return []
        
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)
        
        detections = []
        if results.multi_face_landmarks:
            h, w = frame.shape[:2]
            
            for idx, face_landmarks in enumerate(results.multi_face_landmarks):
                # Extract bounding box
                landmarks_array = np.array([
                    (lm.x * w, lm.y * h) for lm in face_landmarks.landmark
                ])
                
                x_min = int(landmarks_array[:, 0].min())
                y_min = int(landmarks_array[:, 1].min())
                x_max = int(landmarks_array[:, 0].max())
                y_max = int(landmarks_array[:, 1].max())
                
                bbox = (x_min, y_min, x_max - x_min, y_max - y_min)
                
                # Convert landmarks to numpy array
                landmarks_3d = np.array([
                    [lm.x, lm.y, lm.z] for lm in face_landmarks.landmark
                ])
                
                # Calculate confidence based on visibility of key points
                confidence = self._calculate_confidence(face_landmarks)
                
                detection = FaceDetection(
                    face_id=idx,
                    bbox=bbox,
                    landmarks=landmarks_3d,
                    confidence=confidence
                )
                detections.append(detection)
        
        logger.debug(f"Detected {len(detections)} faces")
        return detections
    
    def _calculate_confidence(self, face_landmarks) -> float:
        """
        Calculate confidence score based on landmark visibility.
        
        Args:
            face_landmarks: MediaPipe face landmarks
            
        Returns:
            Confidence score (0.0 to 1.0)
        """
        # Key points for confidence calculation (nose, eyes, mouth corners)
        key_indices = [0, 1, 2, 33, 61, 133, 157, 158, 159, 160, 161, 362, 385, 387, 388, 466]
        
        visibilities = [
            face_landmarks.landmark[i].z if i < len(face_landmarks.landmark) else 0
            for i in key_indices
        ]
        
        # Normalize visibility (closer to 0 is better)
        avg_visibility = np.mean(np.abs(visibilities))
        confidence = max(0.0, min(1.0, 1.0 - avg_visibility * 10))
        
        return confidence
    
    def draw_detections(self, frame: np.ndarray, detections: List[FaceDetection]) -> np.ndarray:
        """
        Draw face detections on frame.
        
        Args:
            frame: Input frame
            detections: List of face detections
            
        Returns:
            Frame with drawn detections
        """
        output_frame = frame.copy()
        
        for detection in detections:
            x, y, w, h = detection.bbox
            cv2.rectangle(output_frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(
                output_frame,
                f"Face {detection.face_id} ({detection.confidence:.2f})",
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 0),
                2
            )
        
        return output_frame
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.face_mesh.close()
