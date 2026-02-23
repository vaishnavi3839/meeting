"""Multi-modal fusion combining CV and NLP signals."""

import numpy as np
from typing import List, Dict, Optional, Tuple
import logging
from dataclasses import dataclass

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class FusedAnalysis:
    """Fused multi-modal analysis result."""
    timestamp: float
    engagement_score: float  # Combined CV + NLP engagement
    sentiment_score: float
    speaker_engagement: Dict[str, float]  # Per-speaker engagement
    topic_engagement: Dict[str, float]  # Per-topic engagement
    fused_features: np.ndarray


class FusionEngine:
    """Multi-modal fusion combining CV and NLP signals."""
    
    def __init__(
        self,
        cv_weight: float = 0.5,
        nlp_weight: float = 0.5
    ):
        """
        Initialize fusion engine.
        
        Args:
            cv_weight: Weight for CV signals (default: 0.5)
            nlp_weight: Weight for NLP signals (default: 0.5)
        """
        # Normalize weights
        total_weight = cv_weight + nlp_weight
        if total_weight > 0:
            self.cv_weight = cv_weight / total_weight
            self.nlp_weight = nlp_weight / total_weight
        else:
            self.cv_weight = 0.5
            self.nlp_weight = 0.5
        
        logger.info(f"FusionEngine initialized (CV weight: {self.cv_weight}, NLP weight: {self.nlp_weight})")
    
    def fuse_signals(
        self,
        cv_engagement: List[float],
        nlp_sentiment: List[float],
        timestamps: List[float],
        speaker_labels: Optional[List[str]] = None,
        topic_labels: Optional[List[str]] = None
    ) -> List[FusedAnalysis]:
        """
        Fuse CV and NLP signals.
        
        Args:
            cv_engagement: List of CV engagement scores
            nlp_sentiment: List of NLP sentiment scores
            timestamps: List of timestamps
            speaker_labels: Optional speaker labels for each timestamp
            topic_labels: Optional topic labels for each timestamp
            
        Returns:
            List of FusedAnalysis objects
        """
        if len(cv_engagement) != len(nlp_sentiment) or len(cv_engagement) != len(timestamps):
            raise ValueError("All input lists must have same length")
        
        fused_results = []
        
        for i in range(len(cv_engagement)):
            # Normalize sentiment to [0, 1] (from [-1, 1] or [0, 1])
            nlp_engagement = (nlp_sentiment[i] + 1) / 2 if nlp_sentiment[i] < 0 else nlp_sentiment[i]
            nlp_engagement = max(0.0, min(1.0, nlp_engagement))
            
            # Fuse engagement scores
            fused_engagement = (
                self.cv_weight * cv_engagement[i] +
                self.nlp_weight * nlp_engagement
            )
            
            # Speaker engagement (if available)
            speaker_engagement = {}
            if speaker_labels and i < len(speaker_labels):
                speaker_engagement = {speaker_labels[i]: fused_engagement}
            
            # Topic engagement (if available)
            topic_engagement = {}
            if topic_labels and i < len(topic_labels):
                topic_engagement = {topic_labels[i]: fused_engagement}
            
            # Fused features vector
            fused_features = np.array([
                cv_engagement[i],
                nlp_engagement,
                fused_engagement
            ])
            
            fused_result = FusedAnalysis(
                timestamp=timestamps[i],
                engagement_score=fused_engagement,
                sentiment_score=nlp_sentiment[i],
                speaker_engagement=speaker_engagement,
                topic_engagement=topic_engagement,
                fused_features=fused_features
            )
            
            fused_results.append(fused_result)
        
        logger.info(f"Fused {len(fused_results)} multi-modal signals")
        return fused_results
    
    def align_timestamps(
        self,
        cv_data: Dict,  # {timestamps: List, values: List}
        nlp_data: Dict,  # {timestamps: List, values: List}
        tolerance: float = 2.0  # Seconds
    ) -> Tuple[List[float], List[float], List[float]]:
        """
        Align CV and NLP data by timestamps.
        
        Args:
            cv_data: CV data with timestamps and values
            nlp_data: NLP data with timestamps and values
            tolerance: Time tolerance for alignment (seconds)
            
        Returns:
            Tuple of (aligned_timestamps, cv_values, nlp_values)
        """
        cv_timestamps = cv_data.get("timestamps", [])
        cv_values = cv_data.get("values", [])
        nlp_timestamps = nlp_data.get("timestamps", [])
        nlp_values = nlp_data.get("values", [])
        
        if not cv_timestamps or not nlp_timestamps:
            return [], [], []
        
        # Find common timestamps
        aligned_timestamps = []
        aligned_cv_values = []
        aligned_nlp_values = []
        
        # Interpolate missing values
        for cv_idx, cv_ts in enumerate(cv_timestamps):
            # Find closest NLP timestamp
            closest_nlp_idx = min(
                range(len(nlp_timestamps)),
                key=lambda i: abs(nlp_timestamps[i] - cv_ts)
            )
            
            time_diff = abs(nlp_timestamps[closest_nlp_idx] - cv_ts)
            
            if time_diff <= tolerance:
                aligned_timestamps.append(cv_ts)
                aligned_cv_values.append(cv_values[cv_idx] if cv_idx < len(cv_values) else 0.0)
                aligned_nlp_values.append(nlp_values[closest_nlp_idx] if closest_nlp_idx < len(nlp_values) else 0.0)
        
        logger.info(f"Aligned {len(aligned_timestamps)} timestamps (tolerance: {tolerance}s)")
        return aligned_timestamps, aligned_cv_values, aligned_nlp_values
