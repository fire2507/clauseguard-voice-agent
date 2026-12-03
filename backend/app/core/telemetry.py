import time
from dataclasses import dataclass, field


@dataclass
class TurnTrace:
    turn_id: int
    speech_end_ts: float
    first_llm_token_ts: float | None = None
    first_audio_byte_ts: float | None = None
    tools_called: list[str] = field(default_factory=list)

    def mark_first_llm_token(self) -> None:
        if self.first_llm_token_ts is None:
            self.first_llm_token_ts = time.perf_counter()

    def mark_first_audio_byte(self) -> None:
        if self.first_audio_byte_ts is None:
            self.first_audio_byte_ts = time.perf_counter()

    @property
    def ttfa_ms(self) -> float | None:
        if self.first_audio_byte_ts is None:
            return None
        return round((self.first_audio_byte_ts - self.speech_end_ts) * 1000, 1)
