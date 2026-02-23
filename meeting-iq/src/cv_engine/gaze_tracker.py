"""Gaze direction estimation and attention scoring."""

import cv2
import numpy as np
from typing import List, Tuple, Optional
import logging
from dataclasses import dataclass
import mediapipe as mp

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class GazeResult:
    """Gaze tracking result."""
    face_id: int
    gaze_direction: Tuple[float, float]  # (pitch, yaw) in degrees
    gaze_point: Tuple[float, float]  # (x, y) normalized [0, 1]
    attention_score: float  # 0.0 to 1.0
    is_looking_at_screen: bool
    timestamp: float


class GazeTracker:
    """Estimate gaze direction and attention score."""
    
    def __init__(self):
        """Initialize gaze tracker."""
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=10,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        # Key landmarks for gaze estimation (left eye, right eye, nose tip)
        self.LEFT_EYE_INDICES = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
        self.RIGHT_EYE_INDICES = [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398]
        self.NOSE_TIP_INDEX = 4
        
        logger.info("GazeTracker initialized")
    
    def estimate_gaze(
        self,
        frame: np.ndarray,
        landmarks: np.ndarray,
        face_id: int = 0
    ) -> GazeResult:
        """
        Estimate gaze direction from face landmarks.
        
        Args:
            frame: Input image frame
            landmarks: Face landmarks from MediaPipe (3D coordinates)
            face_id: Face identifier
            
        Returns:
            GazeResult object
        """
        if landmarks is None or len(landmarks) < 468:
            logger.warning("Invalid landmarks provided")
            return self._default_gaze_result(face_id)
        
        h, w = frame.shape[:2]
        
        # Extract eye centers
        left_eye_center = self._get_eye_center(landmarks, self.LEFT_EYE_INDICES, w, h)
        right_eye_center = self._get_eye_center(landmarks, self.RIGHT_EYE_INDICES, w, h)
        nose_tip = np.array([landmarks[self.NOSE_TIP_INDEX][0] * w, 
                            landmarks[self.NOSE_TIP_INDEX][1] * h])
        
        # Calculate head pose (simplified)
        eye_center = (left_eye_center + right_eye_center) / 2
        face_center = (eye_center + nose_tip) / 2
        
        # Estimate gaze direction based on head orientation
        # This is a simplified model - for production, use more sophisticated methods
        gaze_vector = nose_tip - eye_center
        
        # Normalize
        norm = np.linalg.norm(gaze_vector)
        if norm > 0:
            gaze_vector = gaze_vector / norm
        
        # Convert to pitch and yaw (simplified estimation)
        yaw = np.arctan2(gaze_vector[0], gaze_vector[1]) * 180 / np.pi
        pitch = np.arcsin(-gaze_vector[1]) * 180 / np.pi if norm > 0 else 0.0
        
        # Estimate gaze point (normalized coordinates)
        gaze_x = 0.5 + yaw / 90.0 * 0.5  # Rough estimate
        gaze_y = 0.5 + pitch / 90.0 * 0.5
        gaze_x = max(0.0, min(1.0, gaze_x))
        gaze_y = max(0.0, min(1.0, gaze_y))
        
        # Calculate attention score
        # Looking at center of screen (0.4-0.6) is optimal
        center_distance = np.sqrt((gaze_x - 0.5)**2 + (gaze_y - 0.5)**2)
        attention_score = max(0.0, 1.0 - center_distance * 2.0)
        
        # Determine if looking at screen (simplified heuristic)
        is_looking_at_screen = (abs(yaw) < 30 and abs(pitch) < 20) or attention_score > 0.6
        
        return GazeResult(
            face_id=face_id,
            gaze_direction=(pitch, yaw),
            gaze_point=(gaze_x, gaze_y),
            attention_score=attention_score,
            is_looking_at_screen=is_looking_at_screen,
            timestamp=0.0
        )
    
    def _get_eye_center(
        self,
        landmarks: np.ndarray,
        eye_indices: List[int],
        width: int,
        height: int
    ) -> np.ndarray:
        """Calculate eye center from landmarks."""
        eye_points = np.array([
            [landmarks[i][0] * width, landmarks[i][1] * height]
            for i in eye_indices if i < len(landmarks)
        ])
        
        if len(eye_points) == 0:
            return np.array([width / 2, height / 2])
        
        return np.mean(eye_points, axis=0)
    
    def _default_gaze_result(self, face_id: int) -> GazeResult:
        """Return default gaze result when detection fails."""
        return GazeResult(
            face_id=face_id,
            gaze_direction=(0.0, 0.0),
            gaze_point=(0.5, 0.5),
            attention_score=0.5,
            is_looking_at_screen=False,
            timestamp=0.0
        )
    
    def calculate_average_attention(self, gaze_results: List[GazeResult]) -> float:
        """
        Calculate average attention score across multiple gaze results.
        
        Args:
            gaze_results: List of GazeResult objects
            
        Returns:
            Average attention score (0.0 to 1.0)
        """
        if not gaze_results:
            return 0.0
        
        return np.mean([result.attention_score for result in gaze_results])
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        if hasattr(self, 'face_mesh'):
            self.face_mesh.close()
