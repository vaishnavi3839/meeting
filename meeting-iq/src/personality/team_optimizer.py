"""Recommend optimal meeting configurations based on personality profiles."""

from typing import List, Dict, Optional, Tuple
import logging
from dataclasses import dataclass
from itertools import combinations

from .personality_profiler import PersonalityProfile

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class TeamConfiguration:
    """Recommended team configuration."""
    team_size: int
    archetypes: List[str]
    rationale: str
    compatibility_score: float  # 0.0 to 1.0
    expected_outcomes: List[str]


class TeamOptimizer:
    """Recommend optimal meeting configurations based on personality profiles."""
    
    # Archetype compatibility matrix
    COMPATIBILITY_MATRIX = {
        ('Analytical', 'Analytical'): 0.6,
        ('Analytical', 'Creative'): 0.8,
        ('Analytical', 'Facilitator'): 0.9,
        ('Analytical', 'Executor'): 0.7,
        ('Analytical', 'Observer'): 0.7,
        ('Creative', 'Creative'): 0.5,
        ('Creative', 'Facilitator'): 0.9,
        ('Creative', 'Executor'): 0.8,
        ('Creative', 'Observer'): 0.6,
        ('Facilitator', 'Facilitator'): 0.7,
        ('Facilitator', 'Executor'): 0.8,
        ('Facilitator', 'Observer'): 0.8,
        ('Executor', 'Executor'): 0.6,
        ('Executor', 'Observer'): 0.7,
        ('Observer', 'Observer'): 0.5,
    }
    
    # Meeting type recommendations
    MEETING_TYPES = {
        "brainstorming": ['Creative', 'Facilitator'],
        "decision_making": ['Analytical', 'Executor', 'Facilitator'],
        "planning": ['Analytical', 'Executor', 'Facilitator'],
        "review": ['Observer', 'Analytical'],
        "problem_solving": ['Analytical', 'Creative', 'Facilitator']
    }
    
    def __init__(self):
        """Initialize team optimizer."""
        logger.info("TeamOptimizer initialized")
    
    def recommend_configuration(
        self,
        available_profiles: List[PersonalityProfile],
        meeting_type: str = "general",
        team_size: Optional[int] = None
    ) -> TeamConfiguration:
        """
        Recommend optimal team configuration.
        
        Args:
            available_profiles: List of available personality profiles
            meeting_type: Type of meeting ('brainstorming', 'decision_making', etc.)
            team_size: Desired team size (None for auto)
            
        Returns:
            TeamConfiguration object
        """
        if not available_profiles:
            raise ValueError("No profiles provided")
        
        archetypes = [profile.archetype for profile in available_profiles]
        
        # Determine optimal team size
        if team_size is None:
            optimal_size = self._determine_optimal_size(archetypes, meeting_type)
        else:
            optimal_size = min(team_size, len(available_profiles))
        
        # Select best combination
        if len(available_profiles) <= optimal_size:
            # Use all available
            selected_archetypes = archetypes
            selected_indices = list(range(len(available_profiles)))
        else:
            # Find best combination
            selected_indices, selected_archetypes = self._find_best_combination(
                available_profiles,
                optimal_size,
                meeting_type
            )
        
        # Calculate compatibility
        compatibility_score = self._calculate_team_compatibility(selected_archetypes)
        
        # Generate rationale
        rationale = self._generate_rationale(selected_archetypes, meeting_type, compatibility_score)
        
        # Expected outcomes
        expected_outcomes = self._predict_outcomes(selected_archetypes, meeting_type)
        
        return TeamConfiguration(
            team_size=len(selected_archetypes),
            archetypes=selected_archetypes,
            rationale=rationale,
            compatibility_score=compatibility_score,
            expected_outcomes=expected_outcomes
        )
    
    def _determine_optimal_size(self, archetypes: List[str], meeting_type: str) -> int:
        """Determine optimal team size based on meeting type."""
        base_size = {
            "brainstorming": 5,
            "decision_making": 3,
            "planning": 4,
            "review": 3,
            "problem_solving": 4,
            "general": 4
        }
        
        return base_size.get(meeting_type, 4)
    
    def _find_best_combination(
        self,
        profiles: List[PersonalityProfile],
        size: int,
        meeting_type: str
    ) -> Tuple[List[int], List[str]]:
        """Find best combination of profiles."""
        if size >= len(profiles):
            return list(range(len(profiles))), [p.archetype for p in profiles]
        
        best_combo = None
        best_score = -1
        
        # Try all combinations
        for combo_indices in combinations(range(len(profiles)), size):
            combo_archetypes = [profiles[i].archetype for i in combo_indices]
            
            # Calculate score
            compatibility = self._calculate_team_compatibility(combo_archetypes)
            
            # Check meeting type fit
            meeting_fit = self._calculate_meeting_type_fit(combo_archetypes, meeting_type)
            
            # Combined score
            score = 0.6 * compatibility + 0.4 * meeting_fit
            
            if score > best_score:
                best_score = score
                best_combo = combo_indices
        
        if best_combo is None:
            # Fallback: first N profiles
            best_combo = list(range(size))
        
        return list(best_combo), [profiles[i].archetype for i in best_combo]
    
    def _calculate_team_compatibility(self, archetypes: List[str]) -> float:
        """Calculate team compatibility score."""
        if len(archetypes) < 2:
            return 1.0
        
        total_compatibility = 0.0
        pair_count = 0
        
        for i in range(len(archetypes)):
            for j in range(i + 1, len(archetypes)):
                arch1, arch2 = archetypes[i], archetypes[j]
                
                # Get compatibility (order doesn't matter)
                key = (arch1, arch2) if arch1 <= arch2 else (arch2, arch1)
                compatibility = self.COMPATIBILITY_MATRIX.get(key, 0.5)
                
                total_compatibility += compatibility
                pair_count += 1
        
        return total_compatibility / pair_count if pair_count > 0 else 0.5
    
    def _calculate_meeting_type_fit(self, archetypes: List[str], meeting_type: str) -> float:
        """Calculate how well archetypes fit the meeting type."""
        if meeting_type not in self.MEETING_TYPES:
            return 0.5  # Neutral fit
        
        ideal_archetypes = set(self.MEETING_TYPES[meeting_type])
        actual_archetypes = set(archetypes)
        
        # Calculate overlap
        overlap = len(ideal_archetypes.intersection(actual_archetypes))
        ideal_size = len(ideal_archetypes)
        
        if ideal_size == 0:
            return 0.5
        
        fit = overlap / ideal_size
        return min(1.0, fit)
    
    def _generate_rationale(
        self,
        archetypes: List[str],
        meeting_type: str,
        compatibility: float
    ) -> str:
        """Generate rationale for team configuration."""
        archetype_counts = {}
        for arch in archetypes:
            archetype_counts[arch] = archetype_counts.get(arch, 0) + 1
        
        rationale_parts = [
            f"Team configuration with {len(archetypes)} members:"
        ]
        
        for arch, count in archetype_counts.items():
            rationale_parts.append(f"- {count}x {arch}")
        
        rationale_parts.append(f"\nCompatibility Score: {compatibility:.2f}")
        
        if compatibility >= 0.8:
            rationale_parts.append("High team compatibility expected.")
        elif compatibility >= 0.6:
            rationale_parts.append("Moderate team compatibility.")
        else:
            rationale_parts.append("Lower compatibility - consider adjustments.")
        
        return " ".join(rationale_parts)
    
    def _predict_outcomes(self, archetypes: List[str], meeting_type: str) -> List[str]:
        """Predict expected outcomes based on team composition."""
        outcomes = []
        
        archetype_set = set(archetypes)
        
        # General outcomes
        if "Facilitator" in archetype_set:
            outcomes.append("Improved consensus building")
        
        if "Analytical" in archetype_set:
            outcomes.append("Data-driven decision making")
        
        if "Creative" in archetype_set:
            outcomes.append("Innovative solutions")
        
        if "Executor" in archetype_set:
            outcomes.append("Clear action items")
        
        if "Observer" in archetype_set:
            outcomes.append("Thorough consideration of perspectives")
        
        # Meeting-specific outcomes
        if meeting_type == "brainstorming" and "Creative" in archetype_set:
            outcomes.append("High idea generation")
        
        if meeting_type == "decision_making" and "Analytical" in archetype_set:
            outcomes.append("Informed decisions")
        
        if not outcomes:
            outcomes.append("Balanced discussion expected")
        
        return outcomes
