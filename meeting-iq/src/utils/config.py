"""Configuration management."""

import os
from typing import Optional
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Config:
    """Application configuration."""
    # Data paths
    data_dir: Path = Path("data")
    models_dir: Path = Path("models")
    output_dir: Path = Path("output")
    
    # Whisper settings
    whisper_model: str = "base"
    
    # Pyannote settings
    pyannote_model: str = "pyannote/speaker-diarization-3.1"
    pyannote_token: Optional[str] = None
    
    # Processing settings
    cv_sample_rate: int = 5  # Sample every N seconds for CV
    nlp_batch_size: int = 32
    
    # Real-time settings
    realtime_window_size: int = 300  # 5 minutes in seconds
    realtime_step_size: int = 60  # 1 minute
    
    # Alert thresholds
    engagement_drop_threshold: float = 0.3  # 30% drop
    circular_discussion_time: int = 480  # 8 minutes
    speaker_dominance_threshold: float = 0.5  # 50%
    topic_stagnation_time: int = 900  # 15 minutes
    
    # Database
    database_path: str = "data/meetings.db"
    
    @classmethod
    def from_env(cls) -> "Config":
        """Create config from environment variables."""
        return cls(
            data_dir=Path(os.getenv("DATA_DIR", "data")),
            models_dir=Path(os.getenv("MODELS_DIR", "models")),
            output_dir=Path(os.getenv("OUTPUT_DIR", "output")),
            whisper_model=os.getenv("WHISPER_MODEL", "base"),
            pyannote_model=os.getenv("PYANNOTE_MODEL", "pyannote/speaker-diarization-3.1"),
            pyannote_token=os.getenv("PYANNOTE_TOKEN"),
            cv_sample_rate=int(os.getenv("CV_SAMPLE_RATE", "5")),
            nlp_batch_size=int(os.getenv("NLP_BATCH_SIZE", "32")),
            realtime_window_size=int(os.getenv("REALTIME_WINDOW_SIZE", "300")),
            realtime_step_size=int(os.getenv("REALTIME_STEP_SIZE", "60")),
            engagement_drop_threshold=float(os.getenv("ENGAGEMENT_DROP_THRESHOLD", "0.3")),
            circular_discussion_time=int(os.getenv("CIRCULAR_DISCUSSION_TIME", "480")),
            speaker_dominance_threshold=float(os.getenv("SPEAKER_DOMINANCE_THRESHOLD", "0.5")),
            topic_stagnation_time=int(os.getenv("TOPIC_STAGNATION_TIME", "900")),
            database_path=os.getenv("DATABASE_PATH", "data/meetings.db")
        )
    
    def ensure_dirs(self):
        """Ensure required directories exist."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.models_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)


def get_config() -> Config:
    """Get application configuration."""
    return Config.from_env()
