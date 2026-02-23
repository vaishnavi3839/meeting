"""Extract action items using spaCy (action verbs, assignees, deadlines)."""

import spacy
from typing import List, Dict, Optional, Tuple
import logging
from dataclasses import dataclass
from datetime import datetime, timedelta
import re
from dateutil import parser as date_parser
import warnings

warnings.filterwarnings('ignore')
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class ActionItem:
    """Action item extracted from meeting."""
    text: str
    action_verb: str
    assignee: Optional[str]  # Speaker or extracted name
    deadline: Optional[datetime]
    priority: str  # 'HIGH', 'MEDIUM', 'LOW'
    context: str  # Surrounding text for context
    timestamp: float  # When it was mentioned
    speaker: Optional[str] = None


class ActionItemExtractor:
    """Extract action items using spaCy (detect action verbs, assignees, deadlines)."""
    
    # Common action verbs
    ACTION_VERBS = {
        'do', 'make', 'create', 'build', 'develop', 'implement', 'write', 'send', 'complete',
        'finish', 'submit', 'prepare', 'review', 'update', 'fix', 'resolve', 'check', 'verify',
        'follow', 'follow up', 'schedule', 'arrange', 'organize', 'coordinate', 'meet', 'discuss',
        'present', 'share', 'provide', 'get', 'obtain', 'deliver', 'test', 'deploy', 'install',
        'analyze', 'evaluate', 'assess', 'research', 'investigate', 'approve', 'decide', 'decide on'
    }
    
    # Priority keywords
    PRIORITY_KEYWORDS = {
        'HIGH': {'urgent', 'asap', 'as soon as possible', 'immediately', 'critical', 'important', 'priority'},
        'MEDIUM': {'soon', 'next week', 'this week', 'moderate'},
        'LOW': {'eventually', 'when possible', 'low priority'}
    }
    
    # Deadline indicators
    DEADLINE_PATTERNS = [
        r'by (\w+day|\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{1,2} \w+ \d{4})',
        r'before (\w+day|\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{1,2} \w+ \d{4})',
        r'until (\w+day|\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{1,2} \w+ \d{4})',
        r'on (\w+day|\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{1,2} \w+ \d{4})',
        r'(\w+day)',
        r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
        r'(\d{1,2} \w+ \d{4})',
        r'next (week|month|monday|tuesday|wednesday|thursday|friday)',
        r'this (week|month|monday|tuesday|wednesday|thursday|friday)',
        r'in (\d+) (days?|weeks?|months?)'
    ]
    
    def __init__(self, model_name: str = "en_core_web_sm"):
        """
        Initialize action item extractor.
        
        Args:
            model_name: spaCy model name
        """
        self.model_name = model_name
        logger.info(f"Loading spaCy model: {model_name}")
        
        try:
            self.nlp = spacy.load(model_name)
            logger.info(f"spaCy model '{model_name}' loaded successfully")
        except OSError:
            logger.error(f"spaCy model '{model_name}' not found. Install with: python -m spacy download {model_name}")
            logger.warning("Falling back to basic extraction without NLP model")
            self.nlp = None
    
    def extract_actions(
        self,
        transcript_with_speakers: Dict,  # TranscriptWithSpeakers-like dict
        context_window: int = 2  # Number of sentences before/after to include as context
    ) -> List[ActionItem]:
        """
        Extract action items from meeting transcript.
        
        Args:
            transcript_with_speakers: Transcript with speaker information
            context_window: Number of sentences to include as context
            
        Returns:
            List of ActionItem objects
        """
        segments = transcript_with_speakers.get("segments", [])
        
        if not segments:
            logger.warning("Empty transcript provided")
            return []
        
        action_items = []
        
        for segment in segments:
            text = segment.get("text", "")
            speaker = segment.get("speaker")
            timestamp = segment.get("start", 0.0)
            
            if not text or not text.strip():
                continue
            
            # Extract actions from segment
            segment_actions = self._extract_actions_from_text(
                text,
                speaker=speaker,
                timestamp=timestamp,
                context_window=context_window,
                all_segments=segments
            )
            
            action_items.extend(segment_actions)
        
        logger.info(f"Extracted {len(action_items)} action items from meeting")
        return action_items
    
    def _extract_actions_from_text(
        self,
        text: str,
        speaker: Optional[str] = None,
        timestamp: float = 0.0,
        context_window: int = 2,
        all_segments: Optional[List[Dict]] = None
    ) -> List[ActionItem]:
        """Extract action items from a single text segment."""
        if not self.nlp:
            # Basic extraction without spaCy
            return self._basic_extraction(text, speaker, timestamp)
        
        doc = self.nlp(text)
        actions = []
        
        # Find sentences with action verbs
        for sent in doc.sents:
            action_verb = None
            root_verb = None
            
            # Check for action verbs
            for token in sent:
                if token.pos_ == "VERB":
                    lemma = token.lemma_.lower()
                    if lemma in self.ACTION_VERBS or any(lemma.startswith(verb) for verb in self.ACTION_VERBS):
                        action_verb = token.text
                        root_verb = lemma
                        break
            
            if not action_verb:
                continue
            
            # Extract assignee (look for proper nouns or "I/we will")
            assignee = self._extract_assignee(sent, speaker, doc)
            
            # Extract deadline
            deadline = self._extract_deadline(sent.text, timestamp)
            
            # Determine priority
            priority = self._determine_priority(sent.text)
            
            # Get context
            context = self._get_context(sent.text, all_segments, timestamp, context_window)
            
            action_item = ActionItem(
                text=sent.text.strip(),
                action_verb=action_verb,
                assignee=assignee,
                deadline=deadline,
                priority=priority,
                context=context,
                timestamp=timestamp,
                speaker=speaker
            )
            
            actions.append(action_item)
        
        return actions
    
    def _basic_extraction(
        self,
        text: str,
        speaker: Optional[str],
        timestamp: float
    ) -> List[ActionItem]:
        """Basic extraction without spaCy model."""
        actions = []
        
        # Simple pattern matching for action verbs
        sentences = re.split(r'[.!?]+', text)
        
        for sent in sentences:
            sent = sent.strip()
            if not sent:
                continue
            
            # Check for action verbs
            words = sent.lower().split()
            action_verb = None
            
            for word in words:
                if word in self.ACTION_VERBS or any(word.startswith(verb) for verb in self.ACTION_VERBS):
                    action_verb = word
                    break
            
            if action_verb:
                deadline = self._extract_deadline(sent, timestamp)
                priority = self._determine_priority(sent)
                
                action_item = ActionItem(
                    text=sent,
                    action_verb=action_verb,
                    assignee=speaker,  # Use speaker as default assignee
                    deadline=deadline,
                    priority=priority,
                    context=sent,
                    timestamp=timestamp,
                    speaker=speaker
                )
                
                actions.append(action_item)
        
        return actions
    
    def _extract_assignee(
        self,
        sentence,
        default_speaker: Optional[str],
        doc
    ) -> Optional[str]:
        """Extract assignee from sentence."""
        # Check for "I will" or "we will"
        sent_lower = sentence.text.lower()
        if "i will" in sent_lower or "i'll" in sent_lower:
            return default_speaker  # Speaker is taking the action
        
        # Check for "you should" or "[name] will"
        for token in sentence:
            if token.pos_ == "PRON" and token.text.lower() in ["you", "they", "he", "she"]:
                # Look for next proper noun or return default
                for next_token in token.doc[token.i+1:token.i+5]:
                    if next_token.pos_ == "PROPN":
                        return next_token.text
                return None  # Unknown assignee
        
        # Look for proper nouns (potential names)
        proper_nouns = [token.text for token in sentence if token.pos_ == "PROPN"]
        if proper_nouns:
            return proper_nouns[0]
        
        # Look for "by [name]" pattern
        for token in sentence:
            if token.text.lower() == "by" and token.i + 1 < len(doc):
                next_token = doc[token.i + 1]
                if next_token.pos_ == "PROPN":
                    return next_token.text
        
        return default_speaker
    
    def _extract_deadline(self, text: str, reference_time: float) -> Optional[datetime]:
        """Extract deadline from text."""
        text_lower = text.lower()
        
        # Try each deadline pattern
        for pattern in self.DEADLINE_PATTERNS:
            match = re.search(pattern, text_lower, re.IGNORECASE)
            if match:
                deadline_str = match.group(1) if match.groups() else match.group(0)
                
                try:
                    # Parse relative dates
                    if deadline_str in ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']:
                        # This would need more sophisticated logic to convert day name to date
                        return None  # Placeholder
                    
                    if 'next' in deadline_str or 'this' in deadline_str:
                        # Would need to parse relative dates
                        return None  # Placeholder
                    
                    if re.match(r'in (\d+)', deadline_str):
                        # Relative date like "in 5 days"
                        days_match = re.search(r'(\d+)', deadline_str)
                        if days_match:
                            days = int(days_match.group(1))
                            # Approximate: reference_time + days
                            return datetime.now() + timedelta(days=days)
                    
                    # Try to parse absolute date
                    deadline_date = date_parser.parse(deadline_str, fuzzy=True)
                    return deadline_date
                    
                except (ValueError, date_parser.ParserError):
                    continue
        
        return None
    
    def _determine_priority(self, text: str) -> str:
        """Determine priority from text."""
        text_lower = text.lower()
        
        for priority, keywords in self.PRIORITY_KEYWORDS.items():
            if any(keyword in text_lower for keyword in keywords):
                return priority
        
        return "MEDIUM"  # Default priority
    
    def _get_context(
        self,
        sentence_text: str,
        all_segments: Optional[List[Dict]],
        timestamp: float,
        context_window: int
    ) -> str:
        """Get context around the sentence."""
        if not all_segments:
            return sentence_text
        
        # Find current segment index
        current_idx = None
        for i, seg in enumerate(all_segments):
            if abs(seg.get("start", 0.0) - timestamp) < 1.0:  # Within 1 second
                current_idx = i
                break
        
        if current_idx is None:
            return sentence_text
        
        # Collect context from nearby segments
        start_idx = max(0, current_idx - context_window)
        end_idx = min(len(all_segments), current_idx + context_window + 1)
        
        context_segments = all_segments[start_idx:end_idx]
        context_texts = [seg.get("text", "") for seg in context_segments]
        
        return " ".join(context_texts)
    
    def format_action_items(self, action_items: List[ActionItem]) -> str:
        """
        Format action items as readable text.
        
        Args:
            action_items: List of ActionItem objects
            
        Returns:
            Formatted text string
        """
        if not action_items:
            return "No action items found."
        
        lines = ["## Action Items\n"]
        
        for i, item in enumerate(action_items, 1):
            lines.append(f"### {i}. {item.text}")
            lines.append(f"   - **Assignee:** {item.assignee or 'TBD'}")
            lines.append(f"   - **Priority:** {item.priority}")
            if item.deadline:
                lines.append(f"   - **Deadline:** {item.deadline.strftime('%Y-%m-%d')}")
            lines.append(f"   - **Mentioned by:** {item.speaker or 'Unknown'}")
            lines.append(f"   - **Time:** {item.timestamp:.1f}s")
            lines.append("")
        
        return "\n".join(lines)
