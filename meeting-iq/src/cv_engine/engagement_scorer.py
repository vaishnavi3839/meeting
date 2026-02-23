"""Combine CV signals with weighted scoring for engagement."""

import cv2
import numpy as np
from typing import List, Dict, Optional
import logging
from dataclasses import dataclass
from pathlib import Path

from .face_detector import FaceDetector, FaceDetection
from .emotion_analyzer import EmotionAnalyzer, EmotionResult
from .gaze_tracker import GazeTracker, GazeResult
from .pose_estimator import PoseEstimator, PoseResult

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class EngagementScore:
    """Engagement score result."""
    timestamp: float
    frame_number: int
    overall_score: float  # 0.0 to 1.0
    emotion_score: float
    gaze_score: float
    pose_score: float
    num_faces: int
    per_face_scores: Dict[int, float]


class EngagementScorer:
    """
    Combine all CV signals with weighted scoring.
    
    Weights: emotion: 0.3, gaze: 0.4, pose: 0.3
    """
    
    # Weight configuration
    EMOTION_WEIGHT = 0.3
    GAZE_WEIGHT = 0.4
    POSE_WEIGHT = 0.3
    
    def __init__(
        self,
        emotion_weight: float = 0.3,
        gaze_weight: float = 0.4,
        pose_weight: float = 0.3
    ):
        """
        Initialize engagement scorer.
        
        Args:
            emotion_weight: Weight for emotion component (default: 0.3)
            gaze_weight: Weight for gaze component (default: 0.4)
            pose_weight: Weight for pose component (default: 0.3)
        """
        # Normalize weights
        total_weight = emotion_weight + gaze_weight + pose_weight
        if total_weight > 0:
            self.emotion_weight = emotion_weight / total_weight
            self.gaze_weight = gaze_weight / total_weight
            self.pose_weight = pose_weight / total_weight
        else:
            self.emotion_weight = 0.33
            self.gaze_weight = 0.34
            self.pose_weight = 0.33
        
        # Initialize component analyzers
        self.face_detector = FaceDetector(max_faces=10)
        self.emotion_analyzer = EmotionAnalyzer()
        self.gaze_tracker = GazeTracker()
        self.pose_estimator = PoseEstimator()
        
        logger.info(
            f"EngagementScorer initialized with weights: "
            f"emotion={self.emotion_weight:.2f}, "
            f"gaze={self.gaze_weight:.2f}, "
            f"pose={self.pose_weight:.2f}"
        )
    
    def score_frame(
        self,
        frame: np.ndarray,
        timestamp: float = 0.0,
        frame_number: int = 0
    ) -> EngagementScore:
        """
        Score engagement for a single frame.
        
        Args:
            frame: Input image frame (BGR format)
            timestamp: Frame timestamp in seconds
            frame_number: Frame number
            
        Returns:
            EngagementScore object
        """
        if frame is None:
            logger.warning("Empty frame provided")
            return EngagementScore(
                timestamp=timestamp,
                frame_number=frame_number,
                overall_score=0.0,
                emotion_score=0.0,
                gaze_score=0.0,
                pose_score=0.0,
                num_faces=0,
                per_face_scores={}
            )
        
        # Step 1: Detect faces
        face_detections = self.face_detector.detect_faces(frame)
        
        if not face_detections:
            logger.debug(f"No faces detected in frame {frame_number}")
            return EngagementScore(
                timestamp=timestamp,
                frame_number=frame_number,
                overall_score=0.0,
                emotion_score=0.0,
                gaze_score=0.0,
                pose_score=0.0,
                num_faces=0,
                per_face_scores={}
            )
        
        # Step 2: Analyze each face
        emotion_results = []
        gaze_results = []
        pose_results = []
        per_face_scores = {}
        
        h, w = frame.shape[:2]
        
        for detection in face_detections:
            face_id = detection.face_id
            x, y, bbox_w, bbox_h = detection.bbox
            
            # Prepare face region
            x = max(0, x)
            y = max(0, y)
            bbox_w = min(bbox_w, w - x)
            bbox_h = min(bbox_h, h - y)
            face_region = (x, y, bbox_w, bbox_h)
            
            # Emotion analysis
            try:
                emotion_analysis = self.emotion_analyzer.analyze_frame(
                    frame,
                    face_regions=[face_region]
                )
                if emotion_analysis:
                    emotion_result = emotion_analysis[0]
                    emotion_result.timestamp = timestamp
                    emotion_results.append(emotion_result)
                    emotion_engagement = self.emotion_analyzer.calculate_engagement_score(emotion_result)
                else:
                    emotion_engagement = 0.5
            except Exception as e:
                logger.warning(f"Emotion analysis failed for face {face_id}: {str(e)}")
                emotion_engagement = 0.5
            
            # Gaze tracking
            try:
                gaze_result = self.gaze_tracker.estimate_gaze(
                    frame,
                    detection.landmarks,
                    face_id
                )
                gaze_result.timestamp = timestamp
                gaze_results.append(gaze_result)
                gaze_attention = gaze_result.attention_score
            except Exception as e:
                logger.warning(f"Gaze tracking failed for face {face_id}: {str(e)}")
                gaze_attention = 0.5
            
            # Pose estimation
            try:
                pose_result = self.pose_estimator.estimate_pose(
                    frame,
                    detection.landmarks,
                    face_id
                )
                pose_result.timestamp = timestamp
                pose_results.append(pose_result)
                pose_engagement = pose_result.engagement_score
            except Exception as e:
                logger.warning(f"Pose estimation failed for face {face_id}: {str(e)}")
                pose_engagement = 0.5
            
            # Calculate per-face engagement score
            face_score = (
                self.emotion_weight * emotion_engagement +
                self.gaze_weight * gaze_attention +
                self.pose_weight * pose_engagement
            )
            per_face_scores[face_id] = face_score
        
        # Step 3: Aggregate scores across all faces
        if emotion_results:
            avg_emotion_score = np.mean([
                self.emotion_analyzer.calculate_engagement_score(er)
                for er in emotion_results
            ])
        else:
            avg_emotion_score = 0.0
        
        avg_gaze_score = self.gaze_tracker.calculate_average_attention(gaze_results) if gaze_results else 0.0
        avg_pose_score = self.pose_estimator.calculate_average_engagement(pose_results) if pose_results else 0.0
        
        # Step 4: Calculate overall engagement score
        overall_score = (
            self.emotion_weight * avg_emotion_score +
            self.gaze_weight * avg_gaze_score +
            self.pose_weight * avg_pose_score
        )
        
        # Normalize to [0, 1]
        overall_score = max(0.0, min(1.0, overall_score))
        
        return EngagementScore(
            timestamp=timestamp,
            frame_number=frame_number,
            overall_score=overall_score,
            emotion_score=avg_emotion_score,
            gaze_score=avg_gaze_score,
            pose_score=avg_pose_score,
            num_faces=len(face_detections),
            per_face_scores=per_face_scores
        )
    
    def score_video(
        self,
        video_path: str,
        sample_rate: int = 5,
        start_time: float = 0.0,
        end_time: Optional[float] = None
    ) -> List[EngagementScore]:
        """
        Score engagement for entire video.
        
        Args:
            video_path: Path to video file
            sample_rate: Sample every N seconds (default: 5)
            start_time: Start time in seconds (default: 0.0)
            end_time: End time in seconds (None = end of video)
            
        Returns:
            List of EngagementScore objects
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
        
        engagement_scores = []
        frame_number = 0
        processed_count = 0
        
        logger.info(f"Processing video: {video_path}")
        logger.info(f"Duration: {duration:.2f}s, Sampling every {sample_rate}s ({frame_interval} frames)")
        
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
                    
                    logger.debug(f"Processing frame {frame_number} at {timestamp:.2f}s")
                    score = self.score_frame(frame, timestamp, frame_number)
                    engagement_scores.append(score)
                    processed_count += 1
                
                frame_number += 1
                
                # Progress logging
                if processed_count % 10 == 0:
                    logger.info(f"Processed {processed_count} frames ({frame_number}/{total_frames})")
        
        finally:
            cap.release()
        
        logger.info(f"Video processing complete. Analyzed {processed_count} frames, "
                   f"generated {len(engagement_scores)} engagement scores")
        
        return engagement_scores
    
    def get_timeline(self, engagement_scores: List[EngagementScore]) -> Dict:
        """
        Generate engagement timeline data.
        
        Args:
            engagement_scores: List of EngagementScore objects
            
        Returns:
            Dictionary with timeline data
        """
        if not engagement_scores:
            return {
                'timestamps': [],
                'scores': [],
                'emotion_scores': [],
                'gaze_scores': [],
                'pose_scores': [],
                'num_faces': []
            }
        
        return {
            'timestamps': [score.timestamp for score in engagement_scores],
            'scores': [score.overall_score for score in engagement_scores],
            'emotion_scores': [score.emotion_score for score in engagement_scores],
            'gaze_scores': [score.gaze_score for score in engagement_scores],
            'pose_scores': [score.pose_score for score in engagement_scores],
            'num_faces': [score.num_faces for score in engagement_scores]
        }
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        if hasattr(self, 'face_detector'):
            self.face_detector.face_mesh.close()
        if hasattr(self, 'gaze_tracker'):
            self.gaze_tracker.face_mesh.close()
        if hasattr(self, 'pose_estimator'):
            self.pose_estimator.face_mesh.close()
