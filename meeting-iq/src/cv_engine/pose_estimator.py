"""Head pose estimation (pitch, yaw, roll) and engagement calculation."""

import cv2
import numpy as np
from typing import List, Tuple, Optional
import logging
from dataclasses import dataclass
import mediapipe as mp

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class PoseResult:
    """Head pose estimation result."""
    face_id: int
    pitch: float  # Nodding up/down (degrees)
    yaw: float    # Turning left/right (degrees)
    roll: float   # Tilting left/right (degrees)
    engagement_score: float  # 0.0 to 1.0
    timestamp: float


class PoseEstimator:
    """Calculate head pose (pitch, yaw, roll) and engagement."""
    
    def __init__(self):
        """Initialize pose estimator."""
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=10,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        # 3D model points for head pose estimation
        # These are approximate 3D positions of facial landmarks in a normalized face model
        self.model_points = np.array([
            (0.0, 0.0, 0.0),          # Nose tip
            (0.0, -330.0, -65.0),     # Chin
            (-225.0, 170.0, -135.0),  # Left eye left corner
            (225.0, 170.0, -135.0),   # Right eye right corner
            (-150.0, -150.0, -125.0), # Left mouth corner
            (150.0, -150.0, -125.0)   # Right mouth corner
        ])
        
        logger.info("PoseEstimator initialized")
    
    def estimate_pose(
        self,
        frame: np.ndarray,
        landmarks: np.ndarray,
        face_id: int = 0
    ) -> PoseResult:
        """
        Estimate head pose from face landmarks.
        
        Args:
            frame: Input image frame
            landmarks: Face landmarks from MediaPipe (3D coordinates)
            face_id: Face identifier
            
        Returns:
            PoseResult object
        """
        if landmarks is None or len(landmarks) < 468:
            logger.warning("Invalid landmarks provided")
            return self._default_pose_result(face_id)
        
        h, w = frame.shape[:2]
        
        # Extract 2D image points (key facial features)
        # MediaPipe landmarks indices
        image_points = np.array([
            [landmarks[4][0] * w, landmarks[4][1] * h],      # Nose tip
            [landmarks[152][0] * w, landmarks[152][1] * h],  # Chin
            [landmarks[33][0] * w, landmarks[33][1] * h],    # Left eye left corner
            [landmarks[263][0] * w, landmarks[263][1] * h],  # Right eye right corner
            [landmarks[61][0] * w, landmarks[61][1] * h],    # Left mouth corner
            [landmarks[291][0] * w, landmarks[291][1] * h]   # Right mouth corner
        ], dtype=np.float32)
        
        # Camera internals (approximate, should be calibrated for production)
        focal_length = w
        center = (w / 2, h / 2)
        camera_matrix = np.array([
            [focal_length, 0, center[0]],
            [0, focal_length, center[1]],
            [0, 0, 1]
        ], dtype=np.float32)
        
        dist_coeffs = np.zeros((4, 1))  # Assuming no lens distortion
        
        # Solve PnP to get rotation and translation vectors
        success, rotation_vector, translation_vector = cv2.solvePnP(
            self.model_points,
            image_points,
            camera_matrix,
            dist_coeffs,
            flags=cv2.SOLVEPNP_ITERATIVE
        )
        
        if not success:
            logger.warning("PnP solving failed")
            return self._default_pose_result(face_id)
        
        # Convert rotation vector to rotation matrix
        rotation_matrix, _ = cv2.Rodrigues(rotation_vector)
        
        # Extract Euler angles (pitch, yaw, roll)
        pitch, yaw, roll = self._rotation_matrix_to_euler_angles(rotation_matrix)
        
        # Convert to degrees
        pitch = np.degrees(pitch)
        yaw = np.degrees(yaw)
        roll = np.degrees(roll)
        
        # Calculate engagement score based on head pose
        engagement_score = self._calculate_engagement_from_pose(pitch, yaw, roll)
        
        return PoseResult(
            face_id=face_id,
            pitch=pitch,
            yaw=yaw,
            roll=roll,
            engagement_score=engagement_score,
            timestamp=0.0
        )
    
    def _rotation_matrix_to_euler_angles(self, R: np.ndarray) -> Tuple[float, float, float]:
        """
        Convert rotation matrix to Euler angles (pitch, yaw, roll).
        
        Args:
            R: 3x3 rotation matrix
            
        Returns:
            Tuple of (pitch, yaw, roll) in radians
        """
        sy = np.sqrt(R[0, 0] * R[0, 0] + R[1, 0] * R[1, 0])
        
        singular = sy < 1e-6
        
        if not singular:
            x = np.arctan2(R[2, 1], R[2, 2])
            y = np.arctan2(-R[2, 0], sy)
            z = np.arctan2(R[1, 0], R[0, 0])
        else:
            x = np.arctan2(-R[1, 2], R[1, 1])
            y = np.arctan2(-R[2, 0], sy)
            z = 0
        
        return (x, y, z)
    
    def _calculate_engagement_from_pose(
        self,
        pitch: float,
        yaw: float,
        roll: float
    ) -> float:
        """
        Calculate engagement score from head pose.
        
        Optimal engagement: head facing forward (low yaw, moderate pitch, low roll)
        
        Args:
            pitch: Pitch angle in degrees
            yaw: Yaw angle in degrees
            roll: Roll angle in degrees
            
        Returns:
            Engagement score (0.0 to 1.0)
        """
        # Normalize angles to [-180, 180] range
        yaw = ((yaw + 180) % 360) - 180
        pitch = ((pitch + 180) % 360) - 180
        roll = ((roll + 180) % 360) - 180
        
        # Optimal ranges for engagement
        # Looking forward: yaw close to 0, pitch around -10 to +10, roll close to 0
        yaw_score = max(0.0, 1.0 - abs(yaw) / 45.0)  # Penalize turning away
        pitch_score = max(0.0, 1.0 - abs(pitch - (-5)) / 30.0)  # Slight downward is natural
        roll_score = max(0.0, 1.0 - abs(roll) / 20.0)  # Penalize tilting
        
        # Weighted combination
        engagement = (yaw_score * 0.4 + pitch_score * 0.4 + roll_score * 0.2)
        engagement = max(0.0, min(1.0, engagement))
        
        return engagement
    
    def _default_pose_result(self, face_id: int) -> PoseResult:
        """Return default pose result when detection fails."""
        return PoseResult(
            face_id=face_id,
            pitch=0.0,
            yaw=0.0,
            roll=0.0,
            engagement_score=0.5,
            timestamp=0.0
        )
    
    def calculate_average_engagement(self, pose_results: List[PoseResult]) -> float:
        """
        Calculate average engagement score across multiple pose results.
        
        Args:
            pose_results: List of PoseResult objects
            
        Returns:
            Average engagement score (0.0 to 1.0)
        """
        if not pose_results:
            return 0.0
        
        return np.mean([result.engagement_score for result in pose_results])
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        if hasattr(self, 'face_mesh'):
            self.face_mesh.close()
