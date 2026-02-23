"""Emotion analysis using DeepFace."""

import cv2
import numpy as np
from typing import List, Dict, Tuple, Optional
import logging
from dataclasses import dataclass
from deepface import DeepFace
import warnings

warnings.filterwarnings('ignore')
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class EmotionResult:
    """Emotion analysis result."""
    face_id: int
    emotions: Dict[str, float]  # 7 emotions: angry, disgust, fear, happy, sad, surprise, neutral
    dominant_emotion: str
    emotion_score: float
    timestamp: float


class EmotionAnalyzer:
    """Analyze emotions using DeepFace (7 emotions)."""
    
    # 7 emotions as specified
    EMOTIONS = ['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral']
    
    def __init__(self, backend: str = 'opencv', enforce_detection: bool = False):
        """
        Initialize emotion analyzer.
        
        Args:
            backend: DeepFace backend ('opencv', 'ssd', 'mtcnn', etc.)
            enforce_detection: Whether to raise error if no face detected
        """
        self.backend = backend
        self.enforce_detection = enforce_detection
        logger.info(f"EmotionAnalyzer initialized with backend={backend}")
    
    def analyze_frame(self, frame: np.ndarray, face_regions: Optional[List[Tuple[int, int, int, int]]] = None) -> List[EmotionResult]:
        """
        Analyze emotions in a frame.
        
        Args:
            frame: Input image frame (BGR format)
            face_regions: Optional list of (x, y, w, h) bounding boxes for faces
            
        Returns:
            List of EmotionResult objects
        """
        if frame is None:
            logger.warning("Empty frame provided")
            return []
        
        results = []
        
        if face_regions is None:
            # Detect faces automatically
            try:
                analysis = DeepFace.analyze(
                    img=frame,
                    actions=['emotion'],
                    enforce_detection=self.enforce_detection,
                    detector_backend=self.backend,
                    silent=True
                )
                
                # Handle both single and multiple face results
                if isinstance(analysis, dict):
                    analysis = [analysis]
                
                for idx, result in enumerate(analysis):
                    emotions = result.get('emotion', {})
                    dominant_emotion = result.get('dominant_emotion', 'neutral')
                    
                    emotion_result = EmotionResult(
                        face_id=idx,
                        emotions=emotions,
                        dominant_emotion=dominant_emotion,
                        emotion_score=emotions.get(dominant_emotion, 0.0),
                        timestamp=0.0  # Will be set by caller
                    )
                    results.append(emotion_result)
                    
            except Exception as e:
                logger.warning(f"Emotion analysis failed: {str(e)}")
                return []
        
        else:
            # Analyze specific face regions
            for idx, (x, y, w, h) in enumerate(face_regions):
                try:
                    face_crop = frame[y:y+h, x:x+w]
                    if face_crop.size == 0:
                        continue
                    
                    analysis = DeepFace.analyze(
                        img=face_crop,
                        actions=['emotion'],
                        enforce_detection=self.enforce_detection,
                        detector_backend=self.backend,
                        silent=True
                    )
                    
                    if isinstance(analysis, dict):
                        emotions = analysis.get('emotion', {})
                        dominant_emotion = analysis.get('dominant_emotion', 'neutral')
                        
                        emotion_result = EmotionResult(
                            face_id=idx,
                            emotions=emotions,
                            dominant_emotion=dominant_emotion,
                            emotion_score=emotions.get(dominant_emotion, 0.0),
                            timestamp=0.0
                        )
                        results.append(emotion_result)
                        
                except Exception as e:
                    logger.warning(f"Emotion analysis failed for face {idx}: {str(e)}")
                    continue
        
        logger.debug(f"Analyzed emotions for {len(results)} faces")
        return results
    
    def calculate_engagement_score(self, emotion_result: EmotionResult) -> float:
        """
        Calculate engagement score based on emotions.
        
        Positive emotions (happy, surprise) increase engagement.
        Negative emotions (angry, disgust, fear, sad) decrease engagement.
        Neutral has moderate engagement.
        
        Args:
            emotion_result: EmotionResult object
            
        Returns:
            Engagement score (0.0 to 1.0)
        """
        emotions = emotion_result.emotions
        
        # Positive emotions weights
        positive_weight = (
            emotions.get('happy', 0.0) * 1.0 +
            emotions.get('surprise', 0.0) * 0.8
        )
        
        # Negative emotions weights
        negative_weight = (
            emotions.get('angry', 0.0) * 0.9 +
            emotions.get('disgust', 0.0) * 0.8 +
            emotions.get('fear', 0.0) * 0.7 +
            emotions.get('sad', 0.0) * 0.6
        )
        
        # Neutral weight
        neutral_weight = emotions.get('neutral', 0.0) * 0.5
        
        # Normalize to 0-1 range
        total = positive_weight + negative_weight + neutral_weight
        if total == 0:
            return 0.5
        
        # Engagement = (positive - negative + neutral) / total
        engagement = (positive_weight - negative_weight * 0.5 + neutral_weight) / total
        engagement = max(0.0, min(1.0, engagement))
        
        return engagement
    
    def get_average_emotions(self, emotion_results: List[EmotionResult]) -> Dict[str, float]:
        """
        Calculate average emotions across multiple results.
        
        Args:
            emotion_results: List of EmotionResult objects
            
        Returns:
            Dictionary with average emotion scores
        """
        if not emotion_results:
            return {emotion: 0.0 for emotion in self.EMOTIONS}
        
        avg_emotions = {emotion: 0.0 for emotion in self.EMOTIONS}
        
        for result in emotion_results:
            for emotion in self.EMOTIONS:
                avg_emotions[emotion] += result.emotions.get(emotion, 0.0)
        
        # Average
        num_results = len(emotion_results)
        avg_emotions = {k: v / num_results for k, v in avg_emotions.items()}
        
        return avg_emotions
