"""Speaker diarization using pyannote.audio."""

import numpy as np
from typing import List, Dict, Optional, Tuple
import logging
from dataclasses import dataclass
from pathlib import Path
import json
from pyannote.audio import Pipeline

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class SpeakerSegment:
    """Speaker segment with timing information."""
    speaker: str  # Speaker label (e.g., "SPEAKER_00")
    start: float  # Start time in seconds
    end: float    # End time in seconds
    confidence: float  # Confidence score


@dataclass
class DiarizationResult:
    """Diarization result."""
    segments: List[SpeakerSegment]
    speakers: List[str]  # Unique speaker labels
    duration: float
    speaker_count: int


@dataclass
class TranscriptWithSpeakers:
    """Transcript merged with speaker diarization."""
    segments: List[Dict]  # List of {speaker, text, start, end, words}
    speakers: List[str]
    duration: float


class SpeakerDiarizer:
    """Use pyannote.audio for speaker separation."""
    
    def __init__(
        self,
        pipeline_name: str = "pyannote/speaker-diarization-3.1",
        use_auth_token: Optional[str] = None
    ):
        """
        Initialize speaker diarizer.
        
        Args:
            pipeline_name: HuggingFace model name
            use_auth_token: HuggingFace authentication token (required for some models)
        """
        self.pipeline_name = pipeline_name
        self.use_auth_token = use_auth_token
        
        logger.info(f"Loading pyannote.audio pipeline: {pipeline_name}")
        
        try:
            self.pipeline = Pipeline.from_pretrained(
                pipeline_name,
                use_auth_token=use_auth_token
            )
            
            # Move to GPU if available
            import torch
            if torch.cuda.is_available():
                self.pipeline = self.pipeline.to(torch.device("cuda"))
                logger.info("Pipeline loaded on GPU")
            else:
                logger.info("Pipeline loaded on CPU")
                
        except Exception as e:
            logger.error(f"Failed to load pyannote.audio pipeline: {str(e)}")
            logger.warning("Speaker diarization may not work. Make sure to:")
            logger.warning("1. Install pyannote.audio: pip install pyannote.audio")
            logger.warning("2. Accept terms on HuggingFace: https://huggingface.co/pyannote/speaker-diarization-3.1")
            logger.warning("3. Provide use_auth_token parameter")
            raise
    
    def diarize(
        self,
        audio_path: str,
        num_speakers: Optional[int] = None,
        min_speakers: Optional[int] = None,
        max_speakers: Optional[int] = None
    ) -> DiarizationResult:
        """
        Perform speaker diarization on audio file.
        
        Args:
            audio_path: Path to audio/video file
            num_speakers: Exact number of speakers (if known)
            min_speakers: Minimum number of speakers
            max_speakers: Maximum number of speakers
            
        Returns:
            DiarizationResult object
        """
        audio_path = Path(audio_path)
        if not audio_path.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        
        logger.info(f"Diarizing audio: {audio_path}")
        
        try:
            # Prepare diarization parameters
            diarization_params = {}
            if num_speakers is not None:
                diarization_params["num_speakers"] = num_speakers
            if min_speakers is not None:
                diarization_params["min_speakers"] = min_speakers
            if max_speakers is not None:
                diarization_params["max_speakers"] = max_speakers
            
            # Run diarization
            diarization = self.pipeline(str(audio_path), **diarization_params)
            
            # Extract segments
            segments = []
            speakers = set()
            duration = 0.0
            
            for turn, _, speaker in diarization.itertracks(yield_label=True):
                segment = SpeakerSegment(
                    speaker=str(speaker),
                    start=float(turn.start),
                    end=float(turn.end),
                    confidence=1.0  # pyannote doesn't provide confidence by default
                )
                segments.append(segment)
                speakers.add(str(speaker))
                
                if segment.end > duration:
                    duration = segment.end
            
            speakers_list = sorted(list(speakers))
            
            result = DiarizationResult(
                segments=segments,
                speakers=speakers_list,
                duration=duration,
                speaker_count=len(speakers_list)
            )
            
            logger.info(f"Diarization complete. Found {result.speaker_count} speakers: {speakers_list}")
            logger.info(f"Duration: {duration:.2f}s, Segments: {len(segments)}")
            
            return result
            
        except Exception as e:
            logger.error(f"Diarization failed: {str(e)}")
            raise
    
    def merge_transcription_diarization(
        self,
        transcript_words: List[Dict],  # List of {word, start, end}
        diarization_result: DiarizationResult
    ) -> TranscriptWithSpeakers:
        """
        Merge transcription with speaker diarization.
        
        Args:
            transcript_words: List of word dictionaries from transcript
            diarization_result: DiarizationResult object
            
        Returns:
            TranscriptWithSpeakers object
        """
        if not transcript_words or not diarization_result.segments:
            logger.warning("Empty transcript or diarization result")
            return TranscriptWithSpeakers(
                segments=[],
                speakers=[],
                duration=0.0
            )
        
        # Create mapping: timestamp -> speaker
        speaker_map = {}
        for segment in diarization_result.segments:
            for t in np.arange(segment.start, segment.end, 0.1):  # 100ms resolution
                speaker_map[t] = segment.speaker
        
        # Group words by speaker segments
        merged_segments = []
        current_speaker = None
        current_segment = None
        
        for word_data in transcript_words:
            word = word_data.get("word", "").strip()
            start = word_data.get("start", 0.0)
            end = word_data.get("end", 0.0)
            
            if not word:
                continue
            
            # Determine speaker for this word (use start time)
            speaker = self._get_speaker_for_time(start, diarization_result.segments)
            
            # Start new segment if speaker changed
            if speaker != current_speaker:
                # Save previous segment
                if current_segment is not None:
                    merged_segments.append(current_segment)
                
                # Start new segment
                current_speaker = speaker
                current_segment = {
                    "speaker": speaker,
                    "text": word,
                    "start": start,
                    "end": end,
                    "words": [{"word": word, "start": start, "end": end}]
                }
            else:
                # Add to current segment
                if current_segment is not None:
                    current_segment["text"] += " " + word
                    current_segment["end"] = end
                    current_segment["words"].append({"word": word, "start": start, "end": end})
        
        # Add final segment
        if current_segment is not None:
            merged_segments.append(current_segment)
        
        # Calculate duration
        duration = max(seg.get("end", 0.0) for seg in merged_segments) if merged_segments else 0.0
        
        result = TranscriptWithSpeakers(
            segments=merged_segments,
            speakers=diarization_result.speakers,
            duration=duration
        )
        
        logger.info(f"Merged transcription with diarization. "
                   f"Segments: {len(merged_segments)}, Speakers: {result.speakers}")
        
        return result
    
    def _get_speaker_for_time(
        self,
        timestamp: float,
        segments: List[SpeakerSegment]
    ) -> Optional[str]:
        """
        Get speaker for a given timestamp.
        
        Args:
            timestamp: Time in seconds
            segments: List of speaker segments
            
        Returns:
            Speaker label or None
        """
        for segment in segments:
            if segment.start <= timestamp <= segment.end:
                return segment.speaker
        
        # If no exact match, find closest segment
        closest_segment = None
        min_distance = float('inf')
        
        for segment in segments:
            # Calculate distance to segment
            if timestamp < segment.start:
                distance = segment.start - timestamp
            elif timestamp > segment.end:
                distance = timestamp - segment.end
            else:
                return segment.speaker
            
            if distance < min_distance:
                min_distance = distance
                closest_segment = segment
        
        return closest_segment.speaker if closest_segment else None
    
    def get_speaker_statistics(
        self,
        diarization_result: DiarizationResult
    ) -> Dict[str, Dict]:
        """
        Get statistics for each speaker.
        
        Args:
            diarization_result: DiarizationResult object
            
        Returns:
            Dictionary mapping speaker -> {total_time, num_segments, percentage}
        """
        stats = {}
        total_time = sum(
            seg.end - seg.start for seg in diarization_result.segments
        )
        
        for speaker in diarization_result.speakers:
            speaker_segments = [
                seg for seg in diarization_result.segments
                if seg.speaker == speaker
            ]
            
            speaker_time = sum(
                seg.end - seg.start for seg in speaker_segments
            )
            
            percentage = (speaker_time / total_time * 100) if total_time > 0 else 0.0
            
            stats[speaker] = {
                "total_time": speaker_time,
                "num_segments": len(speaker_segments),
                "percentage": percentage
            }
        
        return stats
