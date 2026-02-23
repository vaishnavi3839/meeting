"""Detect complex terms and calculate readability using textstat."""

import textstat
from typing import List, Dict, Optional, Tuple, Set
import logging
from dataclasses import dataclass
import re
from collections import Counter
import spacy

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class ReadabilityMetrics:
    """Readability metrics for text."""
    flesch_reading_ease: float
    flesch_kincaid_grade: float
    smog_index: float
    coleman_liau_index: float
    automated_readability_index: float
    average_grade_level: float


@dataclass
class JargonTerm:
    """Detected jargon term."""
    term: str
    frequency: int
    sentences: List[str]  # Sentences containing the term
    complexity_score: float  # 0.0 to 1.0 (higher = more complex)


@dataclass
class JargonAnalysis:
    """Jargon analysis result."""
    readability: ReadabilityMetrics
    jargon_terms: List[JargonTerm]
    jargon_density: float  # Percentage of complex terms
    complexity_level: str  # 'LOW', 'MEDIUM', 'HIGH'


class JargonDetector:
    """Detect complex terms and calculate readability using textstat."""
    
    # Common business/technical jargon patterns
    JARGON_PATTERNS = [
        r'\b[A-Z]{2,}\b',  # Acronyms (e.g., API, ROI, KPI)
        r'\b\w+-\w+\b',    # Hyphenated terms (e.g., end-to-end, state-of-the-art)
        r'\b\w+tion\b',    # Technical nouns ending in -tion
        r'\b\w+ization\b', # Terms ending in -ization
        r'\b\w+ify\b',     # Terms ending in -ify
        r'\b\w+ism\b',     # Terms ending in -ism
    ]
    
    # Common stopwords (basic English)
    STOPWORDS = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'been',
        'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
        'should', 'could', 'may', 'might', 'must', 'can', 'this', 'that',
        'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they'
    }
    
    def __init__(self, nlp_model: Optional[str] = None):
        """
        Initialize jargon detector.
        
        Args:
            nlp_model: Optional spaCy model for advanced analysis
        """
        self.nlp = None
        if nlp_model:
            try:
                import spacy
                self.nlp = spacy.load(nlp_model)
                logger.info(f"Loaded spaCy model: {nlp_model}")
            except OSError:
                logger.warning(f"Could not load spaCy model: {nlp_model}")
        
        logger.info("JargonDetector initialized")
    
    def analyze_readability(self, text: str) -> ReadabilityMetrics:
        """
        Calculate readability metrics using textstat.
        
        Args:
            text: Text to analyze
            
        Returns:
            ReadabilityMetrics object
        """
        if not text or not text.strip():
            return ReadabilityMetrics(
                flesch_reading_ease=0.0,
                flesch_kincaid_grade=0.0,
                smog_index=0.0,
                coleman_liau_index=0.0,
                automated_readability_index=0.0,
                average_grade_level=0.0
            )
        
        try:
            metrics = ReadabilityMetrics(
                flesch_reading_ease=textstat.flesch_reading_ease(text),
                flesch_kincaid_grade=textstat.flesch_kincaid_grade(text),
                smog_index=textstat.smog_index(text),
                coleman_liau_index=textstat.coleman_liau_index(text),
                automated_readability_index=textstat.automated_readability_index(text),
                average_grade_level=0.0
            )
            
            # Calculate average grade level
            grades = [
                metrics.flesch_kincaid_grade,
                metrics.smog_index,
                metrics.coleman_liau_index,
                metrics.automated_readability_index
            ]
            metrics.average_grade_level = sum(grades) / len(grades)
            
            return metrics
            
        except Exception as e:
            logger.error(f"Readability analysis failed: {str(e)}")
            return ReadabilityMetrics(
                flesch_reading_ease=50.0,
                flesch_kincaid_grade=10.0,
                smog_index=10.0,
                coleman_liau_index=10.0,
                automated_readability_index=10.0,
                average_grade_level=10.0
            )
    
    def detect_jargon(
        self,
        text: str,
        min_length: int = 4,
        min_frequency: int = 1
    ) -> List[JargonTerm]:
        """
        Detect jargon terms in text.
        
        Args:
            text: Text to analyze
            min_length: Minimum term length
            min_frequency: Minimum frequency for inclusion
            
        Returns:
            List of JargonTerm objects
        """
        if not text or not text.strip():
            return []
        
        # Split into sentences
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        # Extract potential jargon terms
        jargon_candidates = []
        
        for sentence in sentences:
            # Find acronyms
            acronyms = re.findall(r'\b[A-Z]{2,}\b', sentence)
            jargon_candidates.extend(acronyms)
            
            # Find long technical words (5+ characters, not stopwords)
            words = re.findall(r'\b\w{5,}\b', sentence.lower())
            jargon_candidates.extend([w for w in words if w not in self.STOPWORDS])
            
            # Find hyphenated terms
            hyphenated = re.findall(r'\b\w+-\w+\b', sentence)
            jargon_candidates.extend(hyphenated)
            
            # Find technical endings
            tech_words = re.findall(r'\b\w+(?:tion|ization|ify|ism)\b', sentence.lower())
            jargon_candidates.extend(tech_words)
        
        # Count frequencies
        term_counts = Counter(jargon_candidates)
        
        # Filter and create JargonTerm objects
        jargon_terms = []
        
        for term, frequency in term_counts.items():
            if len(term) >= min_length and frequency >= min_frequency:
                # Find sentences containing this term
                containing_sentences = [
                    s for s in sentences
                    if term.lower() in s.lower()
                ]
                
                # Calculate complexity score
                complexity_score = self._calculate_complexity(term)
                
                jargon_term = JargonTerm(
                    term=term,
                    frequency=frequency,
                    sentences=containing_sentences[:5],  # Limit to 5 examples
                    complexity_score=complexity_score
                )
                
                jargon_terms.append(jargon_term)
        
        # Sort by frequency and complexity
        jargon_terms.sort(key=lambda x: (x.frequency, x.complexity_score), reverse=True)
        
        logger.debug(f"Detected {len(jargon_terms)} jargon terms")
        return jargon_terms
    
    def _calculate_complexity(self, term: str) -> float:
        """
        Calculate complexity score for a term (0.0 to 1.0).
        
        Args:
            term: Term to analyze
            
        Returns:
            Complexity score
        """
        score = 0.0
        
        # Length factor
        if len(term) >= 10:
            score += 0.3
        elif len(term) >= 7:
            score += 0.2
        elif len(term) >= 5:
            score += 0.1
        
        # Acronym factor
        if re.match(r'^[A-Z]{2,}$', term):
            score += 0.3
        
        # Hyphenated factor
        if '-' in term:
            score += 0.2
        
        # Technical ending factor
        if re.search(r'(?:tion|ization|ify|ism)$', term.lower()):
            score += 0.2
        
        # Syllable count factor (rough estimate)
        syllables = textstat.syllable_count(term) if hasattr(textstat, 'syllable_count') else len(term) // 2
        if syllables >= 4:
            score += 0.2
        elif syllables >= 3:
            score += 0.1
        
        return min(1.0, score)
    
    def analyze_meeting(
        self,
        transcript_with_speakers: Dict,  # TranscriptWithSpeakers-like dict
        min_jargon_frequency: int = 2
    ) -> JargonAnalysis:
        """
        Analyze jargon and readability for entire meeting.
        
        Args:
            transcript_with_speakers: Transcript with speaker information
            min_jargon_frequency: Minimum frequency for jargon inclusion
            
        Returns:
            JargonAnalysis object
        """
        segments = transcript_with_speakers.get("segments", [])
        
        # Combine all text
        full_text = " ".join([
            seg.get("text", "") for seg in segments
        ])
        
        # Calculate readability
        readability = self.analyze_readability(full_text)
        
        # Detect jargon
        jargon_terms = self.detect_jargon(full_text, min_frequency=min_jargon_frequency)
        
        # Calculate jargon density
        total_words = len(full_text.split())
        jargon_word_count = sum(term.frequency * len(term.term.split()) for term in jargon_terms)
        jargon_density = (jargon_word_count / total_words * 100) if total_words > 0 else 0.0
        
        # Determine complexity level
        avg_grade = readability.average_grade_level
        if avg_grade >= 15 or jargon_density > 20:
            complexity_level = "HIGH"
        elif avg_grade >= 12 or jargon_density > 10:
            complexity_level = "MEDIUM"
        else:
            complexity_level = "LOW"
        
        return JargonAnalysis(
            readability=readability,
            jargon_terms=jargon_terms,
            jargon_density=jargon_density,
            complexity_level=complexity_level
        )
    
    def get_readability_level(self, metrics: ReadabilityMetrics) -> str:
        """
        Interpret readability metrics as a level.
        
        Args:
            metrics: ReadabilityMetrics object
            
        Returns:
            Readability level string
        """
        avg_grade = metrics.average_grade_level
        
        if avg_grade <= 8:
            return "EASY"
        elif avg_grade <= 12:
            return "MODERATE"
        elif avg_grade <= 16:
            return "DIFFICULT"
        else:
            return "VERY_DIFFICULT"
