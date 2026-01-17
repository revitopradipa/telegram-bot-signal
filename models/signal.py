from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional
from enum import Enum


class SignalType(Enum):
    LONG = "LONG"
    SHORT = "SHORT"


@dataclass
class TradingSignal:
    """Trading signal data model."""
    symbol: str
    signal_type: SignalType
    entry_price: float
    stop_loss: float
    take_profit: List[float] = field(default_factory=list)
    leverage: Optional[int] = None
    notes: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)

    def __post_init__(self):
        # Normalize symbol to uppercase
        self.symbol = self.symbol.upper().replace("/", "")
        
        # Convert string signal type to enum if necessary
        if isinstance(self.signal_type, str):
            self.signal_type = SignalType(self.signal_type.upper())


@dataclass
class FundingRate:
    """Funding rate data model."""
    symbol: str
    funding_rate: float
    next_funding_time: datetime
    
    @property
    def rate_percentage(self) -> float:
        """Return funding rate as percentage."""
        return self.funding_rate * 100
    
    @property
    def is_positive(self) -> bool:
        """Return True if funding rate is positive (longs pay shorts)."""
        return self.funding_rate > 0
