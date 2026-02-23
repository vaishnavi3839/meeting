"""Detect engagement drops, circular discussions, speaker dominance, topic stagnation."""

from typing import List, Dict, Optional
import logging
from dataclasses import dataclass
from collections import Counter
import numpy as np

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class Alert:
    """Alert event."""
    alert_type: str  # 'ENGAGEMENT_DROP', 'CIRCULAR_DISCUSSION', 'SPEAKER_DOMINANCE', 'TOPIC_STAGNATION'
    severity: str  # 'LOW', 'MEDIUM', 'HIGH'
    message: str
    timestamp: float
    data: Dict  # Additional alert data


class AlertGenerator:
    """Detect engagement drops, circular discussions, speaker dominance, topic stagnation."""
    
    # Alert thresholds (as specified)
    ENGAGEMENT_DROP_THRESHOLD = 0.3  # 30% decrease
    CIRCULAR_DISCUSSION_TIME = 480.0  # 8 minutes
    SPEAKER_DOMINANCE_THRESHOLD = 0.5  # 50%
    TOPIC_STAGNATION_TIME = 900.0  # 15 minutes
    
    def __init__(
        self,
        engagement_drop_threshold: float = 0.3,
        circular_discussion_time: float = 480.0,
        speaker_dominance_threshold: float = 0.5,
        topic_stagnation_time: float = 900.0
    ):
        """
        Initialize alert generator.
        
        Args:
            engagement_drop_threshold: Engagement drop threshold (default: 0.3 = 30%)
            circular_discussion_time: Circular discussion time threshold (seconds)
            speaker_dominance_threshold: Speaker dominance threshold (default: 0.5 = 50%)
            topic_stagnation_time: Topic stagnation time threshold (seconds)
        """
        self.engagement_drop_threshold = engagement_drop_threshold
        self.circular_discussion_time = circular_discussion_time
        self.speaker_dominance_threshold = speaker_dominance_threshold
        self.topic_stagnation_time = topic_stagnation_time
        logger.info("AlertGenerator initialized")
    
    def generate_alerts(
        self,
        avg_engagement: float,
        engagement_scores: List[float],
        sentiment_scores: List[float],
        speaking_distribution: Dict[str, float],
        topics: List[str],
        duration: float,
        previous_engagement: Optional[float] = None
    ) -> List[str]:
        """
        Generate alerts based on meeting metrics.
        
        Args:
            avg_engagement: Average engagement in current window
            engagement_scores: List of engagement scores
            sentiment_scores: List of sentiment scores
            speaking_distribution: Speaker distribution dictionary
            topics: List of topics discussed
            duration: Window duration in seconds
            previous_engagement: Previous window's average engagement
            
        Returns:
            List of alert messages
        """
        alerts = []
        
        # Check engagement drop (>30% decrease in last minute)
        if previous_engagement is not None and len(engagement_scores) > 0:
            recent_engagement = np.mean(engagement_scores[-6:]) if len(engagement_scores) >= 6 else avg_engagement
            engagement_change = (previous_engagement - recent_engagement) / previous_engagement if previous_engagement > 0 else 0
            
            if engagement_change > self.engagement_drop_threshold:
                alerts.append(f"ENGAGEMENT_DROP: Engagement decreased by {engagement_change*100:.1f}%")
                logger.warning(f"Engagement drop detected: {engagement_change*100:.1f}% decrease")
        
        # Check circular discussion (same 1-2 topics for 8+ minutes)
        if duration >= self.circular_discussion_time and len(topics) <= 2:
            alerts.append(f"CIRCULAR_DISCUSSION: Same {len(topics)} topic(s) for {duration/60:.1f} minutes")
            logger.warning(f"Circular discussion detected: {len(topics)} topics for {duration/60:.1f} minutes")
        
        # Check speaker dominance (one speaker >50% of last 20 turns)
        if speaking_distribution:
            max_speaker_share = max(speaking_distribution.values())
            if max_speaker_share > self.speaker_dominance_threshold:
                dominant_speaker = max(speaking_distribution.items(), key=lambda x: x[1])[0]
                alerts.append(f"SPEAKER_DOMINANCE: {dominant_speaker} dominates with {max_speaker_share*100:.1f}% of speaking time")
                logger.warning(f"Speaker dominance detected: {dominant_speaker} at {max_speaker_share*100:.1f}%")
        
        # Check topic stagnation (same topic for 15+ minutes)
        if duration >= self.topic_stagnation_time and len(topics) == 1:
            alerts.append(f"TOPIC_STAGNATION: Same topic discussed for {duration/60:.1f} minutes")
            logger.warning(f"Topic stagnation detected: {duration/60:.1f} minutes on single topic")
        
        return alerts
    
    def detect_engagement_drop(
        self,
        engagement_scores: List[float],
        window_size: int = 60  # Last N scores
    ) -> Optional[Alert]:
        """Detect engagement drop in recent scores."""
        if len(engagement_scores) < window_size * 2:
            return None
        
        recent_scores = engagement_scores[-window_size:]
        previous_scores = engagement_scores[-window_size*2:-window_size]
        
        recent_avg = np.mean(recent_scores)
        previous_avg = np.mean(previous_scores)
        
        if previous_avg > 0:
            drop_ratio = (previous_avg - recent_avg) / previous_avg
            
            if drop_ratio > self.engagement_drop_threshold:
                severity = "HIGH" if drop_ratio > 0.5 else "MEDIUM"
                return Alert(
                    alert_type="ENGAGEMENT_DROP",
                    severity=severity,
                    message=f"Engagement dropped by {drop_ratio*100:.1f}%",
                    timestamp=0.0,  # Will be set by caller
                    data={"drop_ratio": drop_ratio, "previous_avg": previous_avg, "recent_avg": recent_avg}
                )
        
        return None
    
    def detect_circular_discussion(
        self,
        topics_history: List[List[str]],
        time_window: float = 480.0
    ) -> Optional[Alert]:
        """Detect circular discussion patterns."""
        if len(topics_history) < 2:
            return None
        
        # Count unique topics in recent history
        recent_topics = []
        for topics in topics_history[-int(time_window / 60):]:  # Last N windows (assuming 1-minute windows)
            recent_topics.extend(topics)
        
        unique_topics = set(recent_topics)
        
        if len(unique_topics) <= 2 and len(recent_topics) >= 8:  # Same 1-2 topics for 8+ minutes
            return Alert(
                alert_type="CIRCULAR_DISCUSSION",
                severity="MEDIUM",
                message=f"Circular discussion: Same {len(unique_topics)} topic(s) for extended period",
                timestamp=0.0,
                data={"unique_topics": list(unique_topics), "topic_count": len(recent_topics)}
            )
        
        return None
    
    def detect_speaker_dominance(
        self,
        speaking_distribution: Dict[str, float],
        turn_count: int = 20
    ) -> Optional[Alert]:
        """Detect speaker dominance."""
        if not speaking_distribution:
            return None
        
        max_share = max(speaking_distribution.values())
        
        if max_share > self.speaker_dominance_threshold:
            dominant_speaker = max(speaking_distribution.items(), key=lambda x: x[1])[0]
            severity = "HIGH" if max_share > 0.7 else "MEDIUM"
            
            return Alert(
                alert_type="SPEAKER_DOMINANCE",
                severity=severity,
                message=f"{dominant_speaker} dominates with {max_share*100:.1f}% of speaking time",
                timestamp=0.0,
                data={"speaker": dominant_speaker, "share": max_share, "distribution": speaking_distribution}
            )
        
        return None
    
    def detect_topic_stagnation(
        self,
        topics: List[str],
        duration: float
    ) -> Optional[Alert]:
        """Detect topic stagnation."""
        if len(topics) == 1 and duration >= self.topic_stagnation_time:
            return Alert(
                alert_type="TOPIC_STAGNATION",
                severity="MEDIUM",
                message=f"Topic stagnation: Same topic for {duration/60:.1f} minutes",
                timestamp=0.0,
                data={"topic": topics[0], "duration": duration}
            )
        
        return None
