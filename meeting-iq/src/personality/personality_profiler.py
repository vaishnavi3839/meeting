"""Classify speakers into archetypes."""

import numpy as np
from typing import List, Dict, Optional
import logging
from dataclasses import dataclass
from collections import defaultdict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class PersonalityProfile:
    """Personality profile for a speaker."""
    speaker: str
    archetype: str  # 'Analytical', 'Creative', 'Facilitator', 'Executor', 'Observer'
    confidence: float  # 0.0 to 1.0
    traits: Dict[str, float]  # Trait scores
    characteristics: List[str]  # Key characteristics


class PersonalityProfiler:
    """
    Classify speakers into archetypes.
    
    Archetypes:
    - Analytical: Data-driven, methodical, detail-oriented
    - Creative: Innovative, idea-generating, brainstorming
    - Facilitator: Mediating, consensus-building, communication
    - Executor: Action-oriented, decisive, implementation-focused
    - Observer: Listening, synthesizing, reflective
    """
    
    ARCHETYPES = ['Analytical', 'Creative', 'Facilitator', 'Executor', 'Observer']
    
    def __init__(self):
        """Initialize personality profiler."""
        logger.info("PersonalityProfiler initialized")
    
    def profile_speaker(
        self,
        speaker: str,
        transcript_segments: List[Dict],
        sentiment_scores: List[float],
        speaking_time: float,
        interruption_stats: Dict,
        influence_metrics: Optional[Dict] = None
    ) -> PersonalityProfile:
        """
        Profile a speaker's personality.
        
        Args:
            speaker: Speaker identifier
            transcript_segments: List of segments from this speaker
            sentiment_scores: Sentiment scores for speaker's segments
            speaking_time: Total speaking time
            interruption_stats: Interruption statistics {'made': int, 'received': int}
            influence_metrics: Optional influence metrics
            
        Returns:
            PersonalityProfile object
        """
        # Extract features
        features = self._extract_features(
            transcript_segments,
            sentiment_scores,
            speaking_time,
            interruption_stats,
            influence_metrics
        )
        
        # Calculate trait scores
        traits = self._calculate_traits(features)
        
        # Classify archetype
        archetype, confidence = self._classify_archetype(traits)
        
        # Generate characteristics
        characteristics = self._generate_characteristics(traits, archetype)
        
        return PersonalityProfile(
            speaker=speaker,
            archetype=archetype,
            confidence=confidence,
            traits=traits,
            characteristics=characteristics
        )
    
    def _extract_features(
        self,
        segments: List[Dict],
        sentiment_scores: List[float],
        speaking_time: float,
        interruption_stats: Dict,
        influence_metrics: Optional[Dict]
    ) -> Dict:
        """Extract features for personality analysis."""
        # Speaking patterns
        num_segments = len(segments)
        avg_segment_length = np.mean([len(seg.get("text", "").split()) for seg in segments]) if segments else 0
        
        # Sentiment patterns
        avg_sentiment = np.mean(sentiment_scores) if sentiment_scores else 0.5
        sentiment_variance = np.var(sentiment_scores) if len(sentiment_scores) > 1 else 0.0
        
        # Interruption patterns
        interruptions_made = interruption_stats.get("made", 0)
        interruptions_received = interruption_stats.get("received", 0)
        
        # Influence patterns
        pagerank = influence_metrics.get("pagerank", 0.0) if influence_metrics else 0.0
        in_degree = influence_metrics.get("in_degree", 0) if influence_metrics else 0
        out_degree = influence_metrics.get("out_degree", 0) if influence_metrics else 0
        
        # Question patterns (simple heuristic: segments ending with "?")
        questions_count = sum(1 for seg in segments if "?" in seg.get("text", ""))
        question_ratio = questions_count / num_segments if num_segments > 0 else 0.0
        
        # Action words (simple heuristic)
        action_words = ['do', 'make', 'create', 'build', 'implement', 'execute', 'complete']
        action_word_count = sum(
            sum(1 for word in seg.get("text", "").lower().split() if word in action_words)
            for seg in segments
        )
        action_word_ratio = action_word_count / (sum(len(seg.get("text", "").split()) for seg in segments) + 1)
        
        return {
            "num_segments": num_segments,
            "avg_segment_length": avg_segment_length,
            "avg_sentiment": avg_sentiment,
            "sentiment_variance": sentiment_variance,
            "interruptions_made": interruptions_made,
            "interruptions_received": interruptions_received,
            "pagerank": pagerank,
            "in_degree": in_degree,
            "out_degree": out_degree,
            "question_ratio": question_ratio,
            "action_word_ratio": action_word_ratio
        }
    
    def _calculate_traits(self, features: Dict) -> Dict[str, float]:
        """Calculate personality trait scores."""
        traits = {}
        
        # Analytical: high detail, low interruption rate, methodical
        analytical_score = (
            0.3 * min(1.0, features["avg_segment_length"] / 20) +  # Longer segments
            0.3 * (1.0 - min(1.0, features["interruptions_made"] / 5)) +  # Few interruptions
            0.2 * min(1.0, features["in_degree"] / 5) +  # Receives many turns
            0.2 * features["pagerank"]  # Moderate influence
        )
        traits["analytical"] = max(0.0, min(1.0, analytical_score))
        
        # Creative: high variance, questions, high sentiment
        creative_score = (
            0.3 * min(1.0, features["sentiment_variance"] * 5) +  # Variable sentiment
            0.3 * features["question_ratio"] +  # Asks questions
            0.2 * features["avg_sentiment"] +  # Positive sentiment
            0.2 * min(1.0, features["out_degree"] / 5)  # Initiates conversations
        )
        traits["creative"] = max(0.0, min(1.0, creative_score))
        
        # Facilitator: balanced, mediates, high pagerank
        facilitator_score = (
            0.4 * features["pagerank"] +  # High influence
            0.3 * min(1.0, (features["in_degree"] + features["out_degree"]) / 10) +  # Balanced interactions
            0.2 * features["question_ratio"] +  # Asks questions
            0.1 * (1.0 - abs(features["avg_sentiment"] - 0.5) * 2)  # Neutral sentiment
        )
        traits["facilitator"] = max(0.0, min(1.0, facilitator_score))
        
        # Executor: action words, high interruption rate, decisive
        executor_score = (
            0.4 * features["action_word_ratio"] * 10 +  # Action-oriented language
            0.3 * min(1.0, features["interruptions_made"] / 3) +  # Interrupts to act
            0.2 * features["avg_sentiment"] +  # Positive/confident
            0.1 * min(1.0, features["out_degree"] / 5)  # Initiates actions
        )
        traits["executor"] = max(0.0, min(1.0, executor_score))
        
        # Observer: low speaking time, high in_degree, low interruptions
        observer_score = (
            0.4 * (1.0 - min(1.0, features["num_segments"] / 20)) +  # Fewer segments
            0.3 * min(1.0, features["in_degree"] / 5) +  # Receives turns
            0.2 * (1.0 - min(1.0, features["interruptions_made"] / 2)) +  # Rarely interrupts
            0.1 * min(1.0, features["avg_segment_length"] / 15)  # Shorter segments
        )
        traits["observer"] = max(0.0, min(1.0, observer_score))
        
        return traits
    
    def _classify_archetype(self, traits: Dict[str, float]) -> Tuple[str, float]:
        """Classify archetype based on trait scores."""
        # Find maximum trait score
        max_trait = max(traits.items(), key=lambda x: x[1])
        
        archetype = max_trait[0].capitalize()
        confidence = max_trait[1]
        
        # Map to archetype names
        archetype_map = {
            "analytical": "Analytical",
            "creative": "Creative",
            "facilitator": "Facilitator",
            "executor": "Executor",
            "observer": "Observer"
        }
        
        archetype = archetype_map.get(archetype.lower(), "Observer")
        
        return archetype, confidence
    
    def _generate_characteristics(self, traits: Dict[str, float], archetype: str) -> List[str]:
        """Generate key characteristics based on traits and archetype."""
        characteristics = []
        
        if archetype == "Analytical":
            characteristics = [
                "Detail-oriented and methodical",
                "Data-driven decision making",
                "Prefers structured discussions"
            ]
        elif archetype == "Creative":
            characteristics = [
                "Idea generator and innovator",
                "Asks exploratory questions",
                "Variable engagement patterns"
            ]
        elif archetype == "Facilitator":
            characteristics = [
                "Mediates and builds consensus",
                "High influence in conversations",
                "Balanced speaking patterns"
            ]
        elif archetype == "Executor":
            characteristics = [
                "Action-oriented and decisive",
                "Focuses on implementation",
                "Takes initiative in discussions"
            ]
        elif archetype == "Observer":
            characteristics = [
                "Listens and synthesizes",
                "Reflective and thoughtful",
                "Lower speaking frequency"
            ]
        
        return characteristics
