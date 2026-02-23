"""Sliding window analysis (5-minute windows) with alert generation."""

import numpy as np
from typing import List, Dict, Optional, Callable
import logging
from dataclasses import dataclass
from collections import deque
from datetime import datetime, timedelta

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class WindowAnalysis:
    """Analysis result for a time window."""
    window_start: float
    window_end: float
    duration: float
    avg_engagement: float
    sentiment_score: float
    speaking_distribution: Dict[str, float]
    topics: List[str]
    alerts: List[str]


class LiveMonitor:
    """Sliding window analysis (5-minute windows) with alert generation."""
    
    def __init__(
        self,
        window_size: float = 300.0,  # 5 minutes
        step_size: float = 60.0  # 1 minute
    ):
        """
        Initialize live monitor.
        
        Args:
            window_size: Window size in seconds (default: 300s = 5 minutes)
            step_size: Step size in seconds (default: 60s = 1 minute)
        """
        self.window_size = window_size
        self.step_size = step_size
        self.windows = deque(maxlen=100)  # Keep last 100 windows
        logger.info(f"LiveMonitor initialized (window_size={window_size}s, step_size={step_size}s)")
    
    def analyze_window(
        self,
        window_start: float,
        window_end: float,
        engagement_scores: List[float],
        sentiment_scores: List[float],
        speaker_statistics: Dict[str, float],
        topics: List[str],
        alert_generator: Optional[Callable] = None
    ) -> WindowAnalysis:
        """
        Analyze a time window.
        
        Args:
            window_start: Window start time in seconds
            window_end: Window end time in seconds
            engagement_scores: Engagement scores in this window
            sentiment_scores: Sentiment scores in this window
            speaker_statistics: Speaker statistics for this window
            topics: Topics discussed in this window
            alert_generator: Optional alert generation function
            
        Returns:
            WindowAnalysis object
        """
        duration = window_end - window_start
        
        # Calculate average engagement
        avg_engagement = np.mean(engagement_scores) if engagement_scores else 0.5
        
        # Calculate average sentiment
        avg_sentiment = np.mean(sentiment_scores) if sentiment_scores else 0.5
        
        # Normalize speaker distribution
        total_speaking_time = sum(speaker_statistics.values())
        speaking_distribution = {
            speaker: (time / total_speaking_time if total_speaking_time > 0 else 0.0)
            for speaker, time in speaker_statistics.items()
        }
        
        # Generate alerts
        alerts = []
        if alert_generator:
            alerts = alert_generator(
                avg_engagement,
                engagement_scores,
                sentiment_scores,
                speaking_distribution,
                topics,
                duration
            )
        
        analysis = WindowAnalysis(
            window_start=window_start,
            window_end=window_end,
            duration=duration,
            avg_engagement=avg_engagement,
            sentiment_score=avg_sentiment,
            speaking_distribution=speaking_distribution,
            topics=topics,
            alerts=alerts
        )
        
        self.windows.append(analysis)
        
        return analysis
    
    def get_recent_trends(self, num_windows: int = 5) -> Dict:
        """Get trends from recent windows."""
        if len(self.windows) < 2:
            return {}
        
        recent_windows = list(self.windows)[-num_windows:]
        
        engagements = [w.avg_engagement for w in recent_windows]
        sentiments = [w.sentiment_score for w in recent_windows]
        
        # Calculate trends
        engagement_trend = np.mean(np.diff(engagements)) if len(engagements) > 1 else 0.0
        sentiment_trend = np.mean(np.diff(sentiments)) if len(sentiments) > 1 else 0.0
        
        return {
            "engagement_trend": engagement_trend,
            "sentiment_trend": sentiment_trend,
            "recent_avg_engagement": np.mean(engagements),
            "recent_avg_sentiment": np.mean(sentiments),
            "num_windows": len(recent_windows)
        }
