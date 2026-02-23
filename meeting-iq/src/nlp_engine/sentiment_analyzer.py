"""Sentiment analysis using BERT."""

from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
import numpy as np
from typing import List, Dict, Optional, Tuple
import logging
from dataclasses import dataclass
import torch

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class SentimentResult:
    """Sentiment analysis result."""
    text: str
    label: str  # 'POSITIVE' or 'NEGATIVE'
    score: float  # Confidence score (0.0 to 1.0)
    timestamp: float  # Timestamp in seconds
    speaker: Optional[str] = None


@dataclass
class MeetingSentiment:
    """Aggregate meeting sentiment analysis."""
    overall_sentiment: str  # 'POSITIVE', 'NEGATIVE', or 'NEUTRAL'
    average_score: float  # Average sentiment score
    sentiment_timeline: List[SentimentResult]
    speaker_sentiments: Dict[str, Dict]  # Speaker -> {label, score, count}
    sentiment_distribution: Dict[str, float]  # Label -> percentage


class SentimentAnalyzer:
    """Use BERT (distilbert-base-uncased-finetuned-sst-2-english) for sentiment."""
    
    MODEL_NAME = "distilbert-base-uncased-finetuned-sst-2-english"
    
    def __init__(self, device: Optional[str] = None):
        """
        Initialize sentiment analyzer.
        
        Args:
            device: Device to use ('cuda', 'cpu', or None for auto)
        """
        # Determine device
        if device is None:
            self.device = 0 if torch.cuda.is_available() else -1
        else:
            self.device = 0 if device == "cuda" else -1
        
        logger.info(f"Loading sentiment model '{self.MODEL_NAME}' on device {self.device}")
        
        try:
            self.classifier = pipeline(
                "sentiment-analysis",
                model=self.MODEL_NAME,
                device=self.device
            )
            logger.info("Sentiment model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load sentiment model: {str(e)}")
            raise
    
    def analyze_text(
        self,
        text: str,
        timestamp: float = 0.0,
        speaker: Optional[str] = None
    ) -> SentimentResult:
        """
        Analyze sentiment of a single text.
        
        Args:
            text: Text to analyze
            timestamp: Timestamp in seconds
            speaker: Optional speaker identifier
            
        Returns:
            SentimentResult object
        """
        if not text or not text.strip():
            logger.warning("Empty text provided for sentiment analysis")
            return SentimentResult(
                text=text,
                label="NEUTRAL",
                score=0.5,
                timestamp=timestamp,
                speaker=speaker
            )
        
        try:
            # BERT model expects max 512 tokens, truncate if necessary
            max_length = 512
            if len(text) > max_length * 4:  # Rough estimate (4 chars per token)
                text = text[:max_length * 4]
                logger.debug(f"Text truncated for sentiment analysis")
            
            result = self.classifier(text)[0]
            
            label = result.get("label", "NEGATIVE")
            score = result.get("score", 0.0)
            
            # Convert label to uppercase for consistency
            label = label.upper() if label else "NEUTRAL"
            
            return SentimentResult(
                text=text,
                label=label,
                score=score,
                timestamp=timestamp,
                speaker=speaker
            )
            
        except Exception as e:
            logger.error(f"Sentiment analysis failed: {str(e)}")
            return SentimentResult(
                text=text,
                label="NEUTRAL",
                score=0.5,
                timestamp=timestamp,
                speaker=speaker
            )
    
    def analyze_segments(
        self,
        segments: List[Dict],
        batch_size: int = 32
    ) -> List[SentimentResult]:
        """
        Analyze sentiment for multiple text segments.
        
        Args:
            segments: List of segment dictionaries with 'text', 'start', 'speaker'
            batch_size: Batch size for processing
            
        Returns:
            List of SentimentResult objects
        """
        if not segments:
            return []
        
        results = []
        
        # Process in batches
        for i in range(0, len(segments), batch_size):
            batch = segments[i:i + batch_size]
            
            texts = [seg.get("text", "") for seg in batch]
            timestamps = [seg.get("start", 0.0) for seg in batch]
            speakers = [seg.get("speaker") for seg in batch]
            
            try:
                # Batch processing for efficiency
                batch_results = self.classifier(texts)
                
                for j, result_data in enumerate(batch_results):
                    label = result_data.get("label", "NEGATIVE").upper()
                    score = result_data.get("score", 0.0)
                    
                    sentiment_result = SentimentResult(
                        text=texts[j],
                        label=label,
                        score=score,
                        timestamp=timestamps[j],
                        speaker=speakers[j] if j < len(speakers) else None
                    )
                    results.append(sentiment_result)
                    
            except Exception as e:
                logger.warning(f"Batch sentiment analysis failed: {str(e)}")
                # Fallback to individual analysis
                for seg in batch:
                    result = self.analyze_text(
                        seg.get("text", ""),
                        seg.get("start", 0.0),
                        seg.get("speaker")
                    )
                    results.append(result)
        
        logger.info(f"Analyzed sentiment for {len(results)} segments")
        return results
    
    def analyze_meeting(
        self,
        transcript_with_speakers: Dict,  # TranscriptWithSpeakers-like dict
        window_size: float = 30.0
    ) -> MeetingSentiment:
        """
        Analyze meeting sentiment with timeline and speaker breakdown.
        
        Args:
            transcript_with_speakers: Transcript with speaker information
            window_size: Time window for sliding analysis (seconds)
            
        Returns:
            MeetingSentiment object
        """
        segments = transcript_with_speakers.get("segments", [])
        speakers = transcript_with_speakers.get("speakers", [])
        duration = transcript_with_speakers.get("duration", 0.0)
        
        # Analyze sentiment for each segment
        sentiment_results = self.analyze_segments(segments)
        
        # Calculate overall sentiment
        if sentiment_results:
            positive_scores = [r.score for r in sentiment_results if r.label == "POSITIVE"]
            negative_scores = [r.score for r in sentiment_results if r.label == "NEGATIVE"]
            
            avg_positive = np.mean(positive_scores) if positive_scores else 0.0
            avg_negative = np.mean(negative_scores) if negative_scores else 0.0
            
            # Determine overall sentiment
            if avg_positive > avg_negative and len(positive_scores) > len(negative_scores):
                overall_sentiment = "POSITIVE"
                average_score = avg_positive
            elif avg_negative > avg_positive and len(negative_scores) > len(positive_scores):
                overall_sentiment = "NEGATIVE"
                average_score = avg_negative
            else:
                overall_sentiment = "NEUTRAL"
                average_score = (avg_positive + (1 - avg_negative)) / 2
            
            # Normalize average score
            if overall_sentiment == "NEGATIVE":
                average_score = 1 - average_score
        else:
            overall_sentiment = "NEUTRAL"
            average_score = 0.5
        
        # Speaker-level sentiment
        speaker_sentiments = {}
        for speaker in speakers:
            speaker_results = [r for r in sentiment_results if r.speaker == speaker]
            if speaker_results:
                positive_count = sum(1 for r in speaker_results if r.label == "POSITIVE")
                negative_count = sum(1 for r in speaker_results if r.label == "NEGATIVE")
                
                avg_score = np.mean([r.score for r in speaker_results])
                dominant_label = "POSITIVE" if positive_count > negative_count else "NEGATIVE"
                
                speaker_sentiments[speaker] = {
                    "label": dominant_label,
                    "score": avg_score,
                    "count": len(speaker_results),
                    "positive_count": positive_count,
                    "negative_count": negative_count
                }
        
        # Sentiment distribution
        total = len(sentiment_results)
        sentiment_distribution = {
            "POSITIVE": sum(1 for r in sentiment_results if r.label == "POSITIVE") / total if total > 0 else 0.0,
            "NEGATIVE": sum(1 for r in sentiment_results if r.label == "NEGATIVE") / total if total > 0 else 0.0,
            "NEUTRAL": 1.0 - (sum(1 for r in sentiment_results if r.label in ["POSITIVE", "NEGATIVE"]) / total if total > 0 else 0.0)
        }
        
        return MeetingSentiment(
            overall_sentiment=overall_sentiment,
            average_score=average_score,
            sentiment_timeline=sentiment_results,
            speaker_sentiments=speaker_sentiments,
            sentiment_distribution=sentiment_distribution
        )
    
    def get_sentiment_timeline(
        self,
        sentiment_results: List[SentimentResult],
        window_size: float = 60.0,
        step_size: float = 10.0
    ) -> List[Dict]:
        """
        Generate sentiment timeline with sliding window.
        
        Args:
            sentiment_results: List of SentimentResult objects
            window_size: Window size in seconds
            step_size: Step size in seconds
            
        Returns:
            List of timeline points with {timestamp, positive_score, negative_score, sentiment}
        """
        if not sentiment_results:
            return []
        
        duration = max(r.timestamp for r in sentiment_results)
        timeline = []
        
        current_time = 0.0
        while current_time <= duration:
            window_start = current_time
            window_end = current_time + window_size
            
            # Get results in window
            window_results = [
                r for r in sentiment_results
                if window_start <= r.timestamp < window_end
            ]
            
            if window_results:
                positive_scores = [r.score for r in window_results if r.label == "POSITIVE"]
                negative_scores = [r.score for r in window_results if r.label == "NEGATIVE"]
                
                avg_positive = np.mean(positive_scores) if positive_scores else 0.0
                avg_negative = np.mean(negative_scores) if negative_scores else 0.0
                
                # Determine dominant sentiment
                if avg_positive > avg_negative:
                    sentiment = "POSITIVE"
                    score = avg_positive
                else:
                    sentiment = "NEGATIVE"
                    score = avg_negative
                
                timeline.append({
                    "timestamp": current_time,
                    "positive_score": avg_positive,
                    "negative_score": avg_negative,
                    "sentiment": sentiment,
                    "score": score,
                    "count": len(window_results)
                })
            
            current_time += step_size
        
        return timeline
