"""Track cross-meeting context and commitment history."""

from typing import List, Dict, Optional, Set
import logging
from dataclasses import dataclass
from datetime import datetime
from collections import defaultdict
import json

from .meeting_database import MeetingDatabase

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class Context:
    """Cross-meeting context."""
    participant: str
    previous_topics: List[str]
    pending_action_items: List[Dict]
    commitments: List[Dict]
    meeting_history: List[str]  # Meeting IDs


class ContextTracker:
    """Track cross-meeting context and commitment history."""
    
    def __init__(self, database: MeetingDatabase):
        """
        Initialize context tracker.
        
        Args:
            database: MeetingDatabase instance
        """
        self.database = database
        logger.info("ContextTracker initialized")
    
    def get_participant_context(self, participant: str) -> Context:
        """
        Get context for a participant across meetings.
        
        Args:
            participant: Participant identifier
            
        Returns:
            Context object
        """
        # Get all meetings where participant was present
        all_meetings = self.database.get_all_meetings()
        
        participant_meetings = []
        all_topics = []
        pending_actions = []
        commitments = []
        
        for meeting in all_meetings:
            participants = json.loads(meeting.get("participants", "[]"))
            if participant in participants:
                participant_meetings.append(meeting["meeting_id"])
                
                # Extract topics from metadata
                metadata = json.loads(meeting.get("metadata", "{}"))
                topics = metadata.get("topics", [])
                all_topics.extend(topics)
                
                # Get action items
                meeting_actions = self.database.get_action_items(meeting_id=meeting["meeting_id"], status="pending")
                pending_actions.extend(meeting_actions)
        
        # Get unique topics
        unique_topics = list(set(all_topics))
        
        return Context(
            participant=participant,
            previous_topics=unique_topics,
            pending_action_items=pending_actions,
            commitments=commitments,  # Would need commitments table
            meeting_history=participant_meetings
        )
    
    def track_commitment_history(self, participant: str) -> List[Dict]:
        """Track commitment history for a participant."""
        # This would query commitments table
        # Placeholder implementation
        return []
    
    def get_cross_meeting_topics(self, participant: str, limit: int = 10) -> List[str]:
        """Get recurring topics for a participant."""
        context = self.get_participant_context(participant)
        return context.previous_topics[:limit]
    
    def get_pending_actions(self, participant: str) -> List[Dict]:
        """Get pending action items for a participant."""
        context = self.get_participant_context(participant)
        
        # Filter actions by assignee
        participant_actions = [
            action for action in context.pending_action_items
            if action.get("assignee") == participant
        ]
        
        return participant_actions
