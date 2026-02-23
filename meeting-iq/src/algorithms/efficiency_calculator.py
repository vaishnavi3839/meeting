"""Calculate meeting efficiency score."""

import numpy as np
from typing import List, Dict, Optional
import logging
from dataclasses import dataclass

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class EfficiencyScore:
    """Meeting efficiency score result."""
    overall_score: float  # 0-100
    avg_engagement: float
    speaking_equity: float
    decision_velocity: float
    topic_focus: float
    action_item_clarity: float
    time_overrun_ratio: float
    components: Dict[str, float]


class EfficiencyCalculator:
    """Calculate meeting efficiency score."""
    
    # Component weights
    ENGAGEMENT_WEIGHT = 0.25
    SPEAKING_EQUITY_WEIGHT = 0.20
    DECISION_VELOCITY_WEIGHT = 0.20
    TOPIC_FOCUS_WEIGHT = 0.15
    ACTION_CLARITY_WEIGHT = 0.10
    TIME_MANAGEMENT_WEIGHT = 0.10
    
    def calculate_efficiency(
        self,
        avg_engagement: float,
        speaking_equity: float,
        decision_velocity: float,
        topic_focus: float,
        action_item_clarity: float,
        time_overrun_ratio: float = 0.0
    ) -> EfficiencyScore:
        """
        Calculate efficiency score.
        
        Formula:
        efficiency = (
            0.25 * avg_engagement +
            0.20 * speaking_equity +
            0.20 * decision_velocity +
            0.15 * topic_focus +
            0.10 * action_item_clarity +
            0.10 * (1 - time_overrun_ratio)
        ) * 100
        
        Args:
            avg_engagement: Average engagement score (0.0 to 1.0)
            speaking_equity: Speaking equity score (0.0 to 1.0)
            decision_velocity: Decision velocity score (0.0 to 1.0)
            topic_focus: Topic focus score (0.0 to 1.0)
            action_item_clarity: Action item clarity score (0.0 to 1.0)
            time_overrun_ratio: Time overrun ratio (0.0 to 1.0)
            
        Returns:
            EfficiencyScore object
        """
        # Normalize inputs to [0, 1]
        avg_engagement = max(0.0, min(1.0, avg_engagement))
        speaking_equity = max(0.0, min(1.0, speaking_equity))
        decision_velocity = max(0.0, min(1.0, decision_velocity))
        topic_focus = max(0.0, min(1.0, topic_focus))
        action_item_clarity = max(0.0, min(1.0, action_item_clarity))
        time_overrun_ratio = max(0.0, min(1.0, time_overrun_ratio))
        
        # Calculate time management score (inverse of overrun)
        time_management = 1.0 - time_overrun_ratio
        
        # Calculate weighted components
        components = {
            "engagement": self.ENGAGEMENT_WEIGHT * avg_engagement,
            "speaking_equity": self.SPEAKING_EQUITY_WEIGHT * speaking_equity,
            "decision_velocity": self.DECISION_VELOCITY_WEIGHT * decision_velocity,
            "topic_focus": self.TOPIC_FOCUS_WEIGHT * topic_focus,
            "action_clarity": self.ACTION_CLARITY_WEIGHT * action_item_clarity,
            "time_management": self.TIME_MANAGEMENT_WEIGHT * time_management
        }
        
        # Calculate overall score
        overall_score = (
            components["engagement"] +
            components["speaking_equity"] +
            components["decision_velocity"] +
            components["topic_focus"] +
            components["action_clarity"] +
            components["time_management"]
        ) * 100
        
        # Ensure score is in [0, 100]
        overall_score = max(0.0, min(100.0, overall_score))
        
        return EfficiencyScore(
            overall_score=overall_score,
            avg_engagement=avg_engagement,
            speaking_equity=speaking_equity,
            decision_velocity=decision_velocity,
            topic_focus=topic_focus,
            action_item_clarity=action_item_clarity,
            time_overrun_ratio=time_overrun_ratio,
            components=components
        )
    
    def calculate_from_meeting_data(
        self,
        engagement_scores: List[float],
        speaker_statistics: Dict,
        decisions_count: int,
        meeting_duration: float,
        scheduled_duration: Optional[float] = None,
        topics_count: int = 1,
        action_items_count: int = 0
    ) -> EfficiencyScore:
        """
        Calculate efficiency from meeting data.
        
        Args:
            engagement_scores: List of engagement scores over time
            speaker_statistics: Dictionary with speaker statistics
            decisions_count: Number of decisions made
            meeting_duration: Actual meeting duration in seconds
            scheduled_duration: Scheduled meeting duration in seconds
            topics_count: Number of topics discussed
            action_items_count: Number of action items extracted
            
        Returns:
            EfficiencyScore object
        """
        # Calculate average engagement
        avg_engagement = np.mean(engagement_scores) if engagement_scores else 0.5
        
        # Calculate speaking equity
        speaking_equity = self._calculate_speaking_equity(speaker_statistics)
        
        # Calculate decision velocity (decisions per hour)
        decision_velocity = (decisions_count / (meeting_duration / 3600)) if meeting_duration > 0 else 0.0
        decision_velocity = min(1.0, decision_velocity / 10.0)  # Normalize (10 decisions/hour = 1.0)
        
        # Calculate topic focus (fewer topics = better focus)
        topic_focus = max(0.0, 1.0 - (topics_count - 1) / 10.0)  # 1 topic = 1.0, 11+ topics = 0.0
        
        # Calculate action item clarity (more action items = better clarity)
        action_item_clarity = min(1.0, action_items_count / 5.0)  # 5+ action items = 1.0
        
        # Calculate time overrun ratio
        if scheduled_duration and scheduled_duration > 0:
            time_overrun_ratio = max(0.0, (meeting_duration - scheduled_duration) / scheduled_duration)
            time_overrun_ratio = min(1.0, time_overrun_ratio)  # Cap at 100% overrun
        else:
            time_overrun_ratio = 0.0  # No schedule provided
        
        return self.calculate_efficiency(
            avg_engagement=avg_engagement,
            speaking_equity=speaking_equity,
            decision_velocity=decision_velocity,
            topic_focus=topic_focus,
            action_item_clarity=action_item_clarity,
            time_overrun_ratio=time_overrun_ratio
        )
    
    def _calculate_speaking_equity(self, speaker_statistics: Dict) -> float:
        """Calculate speaking equity (fairness of distribution)."""
        if not speaker_statistics:
            return 0.0
        
        # Get speaking percentages
        total_time = sum(speaker_statistics.values())
        if total_time == 0:
            return 0.0
        
        percentages = [time / total_time for time in speaker_statistics.values()]
        
        # Calculate Gini coefficient (inequality measure)
        sorted_percentages = sorted(percentages)
        n = len(sorted_percentages)
        
        if n <= 1:
            return 1.0
        
        # Calculate Gini coefficient
        cumsum = np.cumsum(sorted_percentages)
        gini = (2 * np.sum((np.arange(1, n + 1)) * sorted_percentages)) / (n * np.sum(sorted_percentages)) - (n + 1) / n
        
        # Equity score (1 - gini)
        equity = max(0.0, min(1.0, 1.0 - abs(gini)))
        
        return equity
