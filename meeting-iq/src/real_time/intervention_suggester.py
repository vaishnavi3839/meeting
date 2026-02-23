"""Generate actionable intervention suggestions."""

from typing import List, Dict, Optional
import logging
from dataclasses import dataclass

from .alert_generator import Alert

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class Intervention:
    """Intervention suggestion."""
    alert_type: str
    suggestion: str
    priority: str  # 'HIGH', 'MEDIUM', 'LOW'
    rationale: str
    actionable_steps: List[str]


class InterventionSuggester:
    """Generate actionable intervention suggestions."""
    
    INTERVENTIONS = {
        "ENGAGEMENT_DROP": [
            "Suggest a quick break or change of topic",
            "Ask a direct question to re-engage participants",
            "Introduce an interactive activity or poll",
            "Check if technical issues are affecting engagement"
        ],
        "CIRCULAR_DISCUSSION": [
            "Suggest moving to decision-making mode",
            "Assign someone to summarize current discussion",
            "Set a time limit for the current topic",
            "Propose taking the topic offline for deeper dive"
        ],
        "SPEAKER_DOMINANCE": [
            "Actively invite quieter participants to share",
            "Use structured turn-taking (round-robin)",
            "Set speaking time limits per person",
            "Redirect dominant speaker with 'let's hear from others'"
        ],
        "TOPIC_STAGNATION": [
            "Set a timebox for current topic and move on",
            "Create an action item and schedule follow-up",
            "Suggest breaking into smaller groups",
            "Propose deferring to next meeting if not critical"
        ]
    }
    
    def __init__(self):
        """Initialize intervention suggester."""
        logger.info("InterventionSuggester initialized")
    
    def suggest_interventions(self, alerts: List[Alert]) -> List[Intervention]:
        """
        Generate intervention suggestions based on alerts.
        
        Args:
            alerts: List of Alert objects
            
        Returns:
            List of Intervention objects
        """
        interventions = []
        
        for alert in alerts:
            intervention = self._generate_intervention(alert)
            if intervention:
                interventions.append(intervention)
        
        logger.info(f"Generated {len(interventions)} intervention suggestions")
        return interventions
    
    def _generate_intervention(self, alert: Alert) -> Optional[Intervention]:
        """Generate intervention for a specific alert."""
        alert_type = alert.alert_type
        
        if alert_type not in self.INTERVENTIONS:
            logger.warning(f"No intervention templates for alert type: {alert_type}")
            return None
        
        suggestions = self.INTERVENTIONS[alert_type]
        actionable_steps = suggestions.copy()
        
        # Generate rationale
        rationale = self._generate_rationale(alert)
        
        # Determine priority (same as alert severity)
        priority = alert.severity
        
        intervention = Intervention(
            alert_type=alert_type,
            suggestion=suggestions[0],  # Primary suggestion
            priority=priority,
            rationale=rationale,
            actionable_steps=actionable_steps
        )
        
        return intervention
    
    def _generate_rationale(self, alert: Alert) -> str:
        """Generate rationale for intervention."""
        alert_type = alert.alert_type
        data = alert.data
        
        if alert_type == "ENGAGEMENT_DROP":
            drop_ratio = data.get("drop_ratio", 0.0)
            return f"Engagement has dropped significantly ({drop_ratio*100:.1f}%), indicating participants may be losing focus or interest."
        
        elif alert_type == "CIRCULAR_DISCUSSION":
            unique_topics = data.get("unique_topics", [])
            return f"Discussion has been circling around {len(unique_topics)} topic(s) without progress, potentially indicating lack of direction."
        
        elif alert_type == "SPEAKER_DOMINANCE":
            speaker = data.get("speaker", "Unknown")
            share = data.get("share", 0.0)
            return f"{speaker} is dominating the conversation ({share*100:.1f}%), which may limit participation and diverse perspectives."
        
        elif alert_type == "TOPIC_STAGNATION":
            duration = data.get("duration", 0.0)
            return f"Single topic has been discussed for {duration/60:.1f} minutes without resolution, potentially impacting meeting efficiency."
        
        return "Intervention needed to improve meeting effectiveness."
    
    def get_top_interventions(
        self,
        interventions: List[Intervention],
        top_n: int = 3
    ) -> List[Intervention]:
        """
        Get top N interventions by priority.
        
        Args:
            interventions: List of Intervention objects
            top_n: Number of top interventions to return
            
        Returns:
            List of top Intervention objects
        """
        # Priority order: HIGH > MEDIUM > LOW
        priority_order = {"HIGH": 3, "MEDIUM": 2, "LOW": 1}
        
        sorted_interventions = sorted(
            interventions,
            key=lambda x: priority_order.get(x.priority, 0),
            reverse=True
        )
        
        return sorted_interventions[:top_n]
