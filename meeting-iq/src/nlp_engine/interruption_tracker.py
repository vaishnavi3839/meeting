"""Detect speaker interruptions and turn-taking patterns."""

import numpy as np
from typing import List, Dict, Optional, Tuple
import logging
from dataclasses import dataclass
from collections import defaultdict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class Interruption:
    """Interruption event."""
    timestamp: float
    interrupter: str  # Speaker who interrupted
    interrupted: str  # Speaker who was interrupted
    overlap_duration: float  # Overlap time in seconds
    interruption_type: str  # 'OVERLAP', 'ABRUPT', 'COMPLETE_TAKEOVER'


@dataclass
class TurnTakingPattern:
    """Turn-taking pattern statistics."""
    speaker_turns: Dict[str, int]  # Speaker -> number of turns
    average_turn_duration: Dict[str, float]  # Speaker -> average duration
    total_speaking_time: Dict[str, float]  # Speaker -> total time
    turn_transitions: Dict[Tuple[str, str], int]  # (from, to) -> count
    interruption_count: Dict[str, int]  # Speaker -> interruptions made
    interruption_received: Dict[str, int]  # Speaker -> interruptions received


class InterruptionTracker:
    """Detect speaker interruptions and turn-taking patterns."""
    
    # Interruption detection parameters
    MIN_OVERLAP_DURATION = 0.5  # Minimum overlap to count as interruption (seconds)
    MAX_TURN_GAP = 0.3  # Maximum gap between turns for same speaker (seconds)
    
    def __init__(
        self,
        min_overlap: float = 0.5,
        max_gap: float = 0.3
    ):
        """
        Initialize interruption tracker.
        
        Args:
            min_overlap: Minimum overlap duration to count as interruption (seconds)
            max_gap: Maximum gap between turns for same speaker (seconds)
        """
        self.min_overlap = min_overlap
        self.max_gap = max_gap
        logger.info(f"InterruptionTracker initialized (min_overlap={min_overlap}s, max_gap={max_gap}s)")
    
    def detect_interruptions(
        self,
        transcript_with_speakers: Dict  # TranscriptWithSpeakers-like dict
    ) -> List[Interruption]:
        """
        Detect interruptions in meeting transcript.
        
        Args:
            transcript_with_speakers: Transcript with speaker information
            
        Returns:
            List of Interruption objects
        """
        segments = transcript_with_speakers.get("segments", [])
        
        if len(segments) < 2:
            logger.debug("Not enough segments to detect interruptions")
            return []
        
        interruptions = []
        
        # Sort segments by start time
        sorted_segments = sorted(segments, key=lambda x: x.get("start", 0.0))
        
        # Check for overlaps between consecutive segments
        for i in range(len(sorted_segments) - 1):
            current_seg = sorted_segments[i]
            next_seg = sorted_segments[i + 1]
            
            current_speaker = current_seg.get("speaker")
            next_speaker = next_seg.get("speaker")
            
            # Skip if same speaker (might be continuation)
            if current_speaker == next_speaker:
                continue
            
            current_start = current_seg.get("start", 0.0)
            current_end = current_seg.get("end", 0.0)
            next_start = next_seg.get("start", 0.0)
            next_end = next_seg.get("end", 0.0)
            
            # Check for overlap
            if current_end > next_start:
                overlap_duration = current_end - next_start
                
                if overlap_duration >= self.min_overlap:
                    # Determine interruption type
                    interruption_type = self._classify_interruption(
                        current_start,
                        current_end,
                        next_start,
                        next_end,
                        overlap_duration
                    )
                    
                    interruption = Interruption(
                        timestamp=next_start,
                        interrupter=next_speaker,
                        interrupted=current_speaker,
                        overlap_duration=overlap_duration,
                        interruption_type=interruption_type
                    )
                    
                    interruptions.append(interruption)
                    
                    logger.debug(
                        f"Interruption detected: {next_speaker} interrupted {current_speaker} "
                        f"at {next_start:.2f}s (overlap: {overlap_duration:.2f}s, type: {interruption_type})"
                    )
        
        logger.info(f"Detected {len(interruptions)} interruptions")
        return interruptions
    
    def _classify_interruption(
        self,
        current_start: float,
        current_end: float,
        next_start: float,
        next_end: float,
        overlap_duration: float
    ) -> str:
        """
        Classify interruption type.
        
        Args:
            current_start: Start time of interrupted segment
            current_end: End time of interrupted segment
            next_start: Start time of interrupting segment
            next_end: End time of interrupting segment
            overlap_duration: Overlap duration
            
        Returns:
            Interruption type string
        """
        current_duration = current_end - current_start
        overlap_ratio = overlap_duration / current_duration if current_duration > 0 else 1.0
        
        # Complete takeover: interruption starts early and takes over completely
        if next_end > current_end and overlap_ratio > 0.7:
            return "COMPLETE_TAKEOVER"
        
        # Abrupt: interruption happens early in the turn
        elif (next_start - current_start) / current_duration < 0.3 if current_duration > 0 else False:
            return "ABRUPT"
        
        # Overlap: simultaneous speaking
        else:
            return "OVERLAP"
    
    def analyze_turn_taking(
        self,
        transcript_with_speakers: Dict,  # TranscriptWithSpeakers-like dict
        interruptions: Optional[List[Interruption]] = None
    ) -> TurnTakingPattern:
        """
        Analyze turn-taking patterns.
        
        Args:
            transcript_with_speakers: Transcript with speaker information
            interruptions: Optional pre-computed interruptions list
            
        Returns:
            TurnTakingPattern object
        """
        segments = transcript_with_speakers.get("segments", [])
        speakers = transcript_with_speakers.get("speakers", [])
        
        if not segments:
            return TurnTakingPattern(
                speaker_turns={},
                average_turn_duration={},
                total_speaking_time={},
                turn_transitions={},
                interruption_count={},
                interruption_received={}
            )
        
        # Detect interruptions if not provided
        if interruptions is None:
            interruptions = self.detect_interruptions(transcript_with_speakers)
        
        # Initialize statistics
        speaker_turns = defaultdict(int)
        total_speaking_time = defaultdict(float)
        turn_durations = defaultdict(list)
        turn_transitions = defaultdict(int)
        interruption_count = defaultdict(int)
        interruption_received = defaultdict(int)
        
        # Sort segments by start time
        sorted_segments = sorted(segments, key=lambda x: x.get("start", 0.0))
        
        # Analyze each segment
        for i, segment in enumerate(sorted_segments):
            speaker = segment.get("speaker")
            start = segment.get("start", 0.0)
            end = segment.get("end", 0.0)
            duration = end - start
            
            speaker_turns[speaker] += 1
            total_speaking_time[speaker] += duration
            turn_durations[speaker].append(duration)
            
            # Track transitions
            if i > 0:
                prev_speaker = sorted_segments[i - 1].get("speaker")
                if prev_speaker != speaker:
                    turn_transitions[(prev_speaker, speaker)] += 1
        
        # Count interruptions
        for interruption in interruptions:
            interruption_count[interruption.interrupter] += 1
            interruption_received[interruption.interrupted] += 1
        
        # Calculate average turn durations
        average_turn_duration = {
            speaker: np.mean(turn_durations[speaker]) if turn_durations[speaker] else 0.0
            for speaker in speakers
        }
        
        # Convert defaultdicts to regular dicts for serialization
        result = TurnTakingPattern(
            speaker_turns=dict(speaker_turns),
            average_turn_duration=average_turn_duration,
            total_speaking_time=dict(total_speaking_time),
            turn_transitions={str(k): v for k, v in turn_transitions.items()},  # Convert tuple keys to strings
            interruption_count=dict(interruption_count),
            interruption_received=dict(interruption_received)
        )
        
        logger.info(f"Turn-taking analysis complete. "
                   f"Speakers: {len(speakers)}, "
                   f"Total turns: {sum(speaker_turns.values())}, "
                   f"Interruptions: {len(interruptions)}")
        
        return result
    
    def calculate_speaking_equity(
        self,
        turn_taking_pattern: TurnTakingPattern
    ) -> Dict[str, float]:
        """
        Calculate speaking equity (fairness of speaking time distribution).
        
        Args:
            turn_taking_pattern: TurnTakingPattern object
            
        Returns:
            Dictionary with equity metrics
        """
        total_speaking_time = turn_taking_pattern.total_speaking_time
        
        if not total_speaking_time:
            return {"equity_score": 0.0, "gini_coefficient": 1.0}
        
        total_time = sum(total_speaking_time.values())
        if total_time == 0:
            return {"equity_score": 0.0, "gini_coefficient": 1.0}
        
        # Calculate speaking percentages
        percentages = [time / total_time for time in total_speaking_time.values()]
        
        # Calculate Gini coefficient (inequality measure)
        sorted_percentages = sorted(percentages)
        n = len(sorted_percentages)
        
        if n == 0:
            gini = 1.0
        elif n == 1:
            gini = 0.0
        else:
            cumsum = np.cumsum(sorted_percentages)
            gini = (2 * np.sum((np.arange(1, n + 1)) * sorted_percentages)) / (n * np.sum(sorted_percentages)) - (n + 1) / n
        
        # Equity score (1 - gini), normalized to 0-1
        equity_score = max(0.0, min(1.0, 1.0 - abs(gini)))
        
        # Ideal distribution (equal for all)
        ideal_percentage = 1.0 / len(total_speaking_time) if total_speaking_time else 0.0
        
        # Calculate deviation from ideal
        deviations = [abs(p - ideal_percentage) for p in percentages]
        avg_deviation = np.mean(deviations) if deviations else 1.0
        
        return {
            "equity_score": equity_score,
            "gini_coefficient": gini,
            "average_deviation": avg_deviation,
            "ideal_distribution": ideal_percentage,
            "speaker_percentages": {speaker: p * 100 for speaker, p in zip(total_speaking_time.keys(), percentages)}
        }
    
    def identify_dominant_speaker(
        self,
        turn_taking_pattern: TurnTakingPattern,
        threshold: float = 0.5
    ) -> Optional[str]:
        """
        Identify if there's a dominant speaker (>threshold% of speaking time).
        
        Args:
            turn_taking_pattern: TurnTakingPattern object
            threshold: Percentage threshold (default: 0.5 = 50%)
            
        Returns:
            Dominant speaker label or None
        """
        total_speaking_time = turn_taking_pattern.total_speaking_time
        
        if not total_speaking_time:
            return None
        
        total_time = sum(total_speaking_time.values())
        if total_time == 0:
            return None
        
        # Find speaker with highest percentage
        max_percentage = 0.0
        dominant_speaker = None
        
        for speaker, time in total_speaking_time.items():
            percentage = time / total_time
            if percentage > max_percentage:
                max_percentage = percentage
                dominant_speaker = speaker
        
        if max_percentage > threshold:
            logger.info(f"Dominant speaker identified: {dominant_speaker} ({max_percentage*100:.1f}% of speaking time)")
            return dominant_speaker
        
        return None
