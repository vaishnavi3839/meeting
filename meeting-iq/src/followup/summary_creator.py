"""Create executive summaries."""

from typing import List, Dict, Optional
import logging
from dataclasses import dataclass
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class ExecutiveSummary:
    """Executive summary structure."""
    meeting_title: str
    date: str
    duration: float
    participants: List[str]
    efficiency_score: float
    key_points: List[str]
    decisions: List[str]
    action_items: List[Dict]
    next_meeting: Optional[str]
    summary_text: str


class SummaryCreator:
    """Create executive summaries."""
    
    def __init__(self):
        """Initialize summary creator."""
        logger.info("SummaryCreator initialized")
    
    def create_summary(
        self,
        meeting_title: str,
        date: str,
        duration: float,
        participants: List[str],
        efficiency_score: float,
        key_points: List[str],
        decisions: List[str],
        action_items: List[Dict],
        next_meeting: Optional[str] = None
    ) -> ExecutiveSummary:
        """
        Create executive summary.
        
        Args:
            meeting_title: Meeting title
            date: Meeting date
            duration: Meeting duration in seconds
            participants: List of participants
            efficiency_score: Meeting efficiency score (0-100)
            key_points: List of key points discussed
            decisions: List of decisions made
            action_items: List of action items
            next_meeting: Optional next meeting date
            
        Returns:
            ExecutiveSummary object
        """
        # Generate summary text
        summary_parts = [
            f"EXECUTIVE SUMMARY: {meeting_title}",
            "=" * 60,
            f"Date: {date} | Duration: {duration/60:.1f} minutes | Efficiency Score: {efficiency_score:.1f}/100",
            f"Participants: {', '.join(participants)}",
            "",
            "KEY POINTS:",
            "-" * 60,
        ]
        
        for i, point in enumerate(key_points, 1):
            summary_parts.append(f"{i}. {point}")
        
        summary_parts.extend([
            "",
            "DECISIONS MADE:",
            "-" * 60,
        ])
        
        for i, decision in enumerate(decisions, 1):
            summary_parts.append(f"{i}. {decision}")
        
        summary_parts.extend([
            "",
            "ACTION ITEMS:",
            "-" * 60,
        ])
        
        for i, action in enumerate(action_items, 1):
            assignee = action.get("assignee", "TBD")
            priority = action.get("priority", "MEDIUM")
            deadline = action.get("deadline", "TBD")
            text = action.get("text", "")
            summary_parts.append(f"{i}. {text} (Assignee: {assignee}, Priority: {priority}, Deadline: {deadline})")
        
        if next_meeting:
            summary_parts.extend([
                "",
                f"NEXT MEETING: {next_meeting}",
            ])
        
        summary_text = "\n".join(summary_parts)
        
        summary = ExecutiveSummary(
            meeting_title=meeting_title,
            date=date,
            duration=duration,
            participants=participants,
            efficiency_score=efficiency_score,
            key_points=key_points,
            decisions=decisions,
            action_items=action_items,
            next_meeting=next_meeting,
            summary_text=summary_text
        )
        
        logger.info(f"Created executive summary for meeting: {meeting_title}")
        return summary
