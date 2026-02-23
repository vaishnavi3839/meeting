"""Speech-to-text using Whisper with word timestamps."""

import whisper
import numpy as np
from typing import List, Dict, Optional, Tuple
import logging
from dataclasses import dataclass
from pathlib import Path
import torch

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class WordSegment:
    """Word segment with timestamp."""
    word: str
    start: float  # Start time in seconds
    end: float    # End time in seconds
    probability: float  # Confidence score


@dataclass
class Transcript:
    """Transcript with word-level timestamps."""
    text: str
    words: List[WordSegment]
    language: str
    duration: float
    segments: List[Dict]  # Original Whisper segments


class Transcriber:
    """Use Whisper for speech-to-text with word timestamps."""
    
    def __init__(self, model_size: str = "base", device: Optional[str] = None):
        """
        Initialize transcriber.
        
        Args:
            model_size: Whisper model size ('tiny', 'base', 'small', 'medium', 'large')
            device: Device to use ('cuda', 'cpu', or None for auto)
        """
        self.model_size = model_size
        
        # Determine device
        if device is None:
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device
        
        logger.info(f"Loading Whisper model '{model_size}' on device '{self.device}'")
        
        try:
            self.model = whisper.load_model(model_size, device=self.device)
            logger.info(f"Whisper model '{model_size}' loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {str(e)}")
            raise
    
    def transcribe(
        self,
        audio_path: str,
        language: Optional[str] = None,
        task: str = "transcribe",
        word_timestamps: bool = True,
        **kwargs
    ) -> Transcript:
        """
        Transcribe audio file.
        
        Args:
            audio_path: Path to audio/video file
            language: Language code (e.g., 'en'). None for auto-detect
            task: 'transcribe' or 'translate'
            word_timestamps: Whether to include word-level timestamps
            **kwargs: Additional Whisper parameters
            
        Returns:
            Transcript object
        """
        audio_path = Path(audio_path)
        if not audio_path.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        
        logger.info(f"Transcribing audio: {audio_path}")
        
        try:
            # Transcribe with word timestamps
            result = self.model.transcribe(
                str(audio_path),
                language=language,
                task=task,
                word_timestamps=word_timestamps,
                **kwargs
            )
            
            # Extract text
            text = result.get("text", "").strip()
            language_detected = result.get("language", "unknown")
            segments = result.get("segments", [])
            
            # Extract word-level timestamps
            words = []
            if word_timestamps and segments:
                for segment in segments:
                    segment_words = segment.get("words", [])
                    for word_data in segment_words:
                        word_segment = WordSegment(
                            word=word_data.get("word", "").strip(),
                            start=word_data.get("start", 0.0),
                            end=word_data.get("end", 0.0),
                            probability=word_data.get("probability", 0.0)
                        )
                        if word_segment.word:  # Skip empty words
                            words.append(word_segment)
            
            # Calculate duration
            duration = 0.0
            if words:
                duration = max(word.end for word in words)
            elif segments:
                duration = max(seg.get("end", 0.0) for seg in segments)
            
            transcript = Transcript(
                text=text,
                words=words,
                language=language_detected,
                duration=duration,
                segments=segments
            )
            
            logger.info(f"Transcription complete. Duration: {duration:.2f}s, "
                       f"Words: {len(words)}, Language: {language_detected}")
            
            return transcript
            
        except Exception as e:
            logger.error(f"Transcription failed: {str(e)}")
            raise
    
    def get_text_at_timestamp(
        self,
        transcript: Transcript,
        timestamp: float,
        window: float = 5.0
    ) -> str:
        """
        Get text within a time window around a timestamp.
        
        Args:
            transcript: Transcript object
            timestamp: Target timestamp in seconds
            window: Time window in seconds (default: 5.0)
            
        Returns:
            Text within the window
        """
        start_time = max(0.0, timestamp - window / 2)
        end_time = timestamp + window / 2
        
        words_in_window = [
            word.word for word in transcript.words
            if start_time <= word.start <= end_time
        ]
        
        return ' '.join(words_in_window)
    
    def get_segment_text(self, transcript: Transcript, start: float, end: float) -> str:
        """
        Get text for a specific time segment.
        
        Args:
            transcript: Transcript object
            start: Start time in seconds
            end: End time in seconds
            
        Returns:
            Text in the segment
        """
        words_in_segment = [
            word.word for word in transcript.words
            if start <= word.start <= end
        ]
        
        return ' '.join(words_in_segment)
    
    def format_transcript_with_timestamps(
        self,
        transcript: Transcript,
        format: str = "srt"
    ) -> str:
        """
        Format transcript with timestamps (SRT or VTT format).
        
        Args:
            transcript: Transcript object
            format: Format type ('srt' or 'vtt')
            
        Returns:
            Formatted transcript string
        """
        if format.lower() == "srt":
            return self._format_srt(transcript)
        elif format.lower() == "vtt":
            return self._format_vtt(transcript)
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    def _format_srt(self, transcript: Transcript) -> str:
        """Format as SRT subtitle file."""
        lines = []
        segment_idx = 1
        
        for segment in transcript.segments:
            start = segment.get("start", 0.0)
            end = segment.get("end", 0.0)
            text = segment.get("text", "").strip()
            
            if not text:
                continue
            
            # Format timestamps
            start_time = self._seconds_to_srt_time(start)
            end_time = self._seconds_to_srt_time(end)
            
            lines.append(f"{segment_idx}")
            lines.append(f"{start_time} --> {end_time}")
            lines.append(text)
            lines.append("")
            
            segment_idx += 1
        
        return "\n".join(lines)
    
    def _format_vtt(self, transcript: Transcript) -> str:
        """Format as WebVTT subtitle file."""
        lines = ["WEBVTT", ""]
        
        for segment in transcript.segments:
            start = segment.get("start", 0.0)
            end = segment.get("end", 0.0)
            text = segment.get("text", "").strip()
            
            if not text:
                continue
            
            # Format timestamps
            start_time = self._seconds_to_vtt_time(start)
            end_time = self._seconds_to_vtt_time(end)
            
            lines.append(f"{start_time} --> {end_time}")
            lines.append(text)
            lines.append("")
        
        return "\n".join(lines)
    
    def _seconds_to_srt_time(self, seconds: float) -> str:
        """Convert seconds to SRT timestamp format."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
    
    def _seconds_to_vtt_time(self, seconds: float) -> str:
        """Convert seconds to WebVTT timestamp format."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millis:03d}"
