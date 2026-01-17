from datetime import datetime
from dataclasses import dataclass
from typing import List
from pybit.unified_trading import HTTP


@dataclass
class GainerWithFunding:
    """Top gainer with funding rate data."""
    rank: int
    symbol: str
    price: float
    change_24h: float  # Percentage
    funding_rate: float  # Percentage
    next_funding_time: datetime
    volume_24h: float


class BybitService:
    """Service for interacting with Bybit API."""
    
    def __init__(self):
        # Using public endpoints only - no API keys needed
        self.client = HTTP(testnet=False)
    
    def get_top_gainers_with_funding(self, top_n: int = 15) -> List[GainerWithFunding]:
        """
        Fetch top N gainers by 24h price change with their funding rates.
        
        Args:
            top_n: Number of top gainers to return (default 15)
            
        Returns:
            List of GainerWithFunding objects sorted by 24h change
        """
        try:
            # Fetch all linear tickers
            response = self.client.get_tickers(category="linear")
            
            if response["retCode"] != 0:
                print(f"Error fetching tickers: {response['retMsg']}")
                return []
            
            tickers = response.get("result", {}).get("list", [])
            
            # Sort by 24h percentage change (descending)
            sorted_tickers = sorted(
                tickers,
                key=lambda x: float(x.get("price24hPcnt", 0)),
                reverse=True
            )
            
            top_gainers = sorted_tickers[:top_n]
            
            # Process into GainerWithFunding objects
            result = []
            now_ms = datetime.now().timestamp() * 1000
            
            for rank, ticker in enumerate(top_gainers, 1):
                symbol = ticker.get("symbol", "")
                price = float(ticker.get("lastPrice", 0))
                change_24h = float(ticker.get("price24hPcnt", 0)) * 100
                funding_rate = float(ticker.get("fundingRate", 0)) * 100
                volume_24h = float(ticker.get("volume24h", 0))
                
                # Parse next funding time
                next_funding_ms = int(ticker.get("nextFundingTime", 0))
                next_funding_time = datetime.fromtimestamp(next_funding_ms / 1000) if next_funding_ms else datetime.now()
                
                result.append(GainerWithFunding(
                    rank=rank,
                    symbol=symbol,
                    price=price,
                    change_24h=change_24h,
                    funding_rate=funding_rate,
                    next_funding_time=next_funding_time,
                    volume_24h=volume_24h
                ))
            
            return result
            
        except Exception as e:
            print(f"Error fetching top gainers: {e}")
            return []
    
    def get_next_funding_time_str(self, gainers: List[GainerWithFunding]) -> str:
        """
        Get formatted string for time until next funding.
        
        Args:
            gainers: List of GainerWithFunding objects
            
        Returns:
            Formatted string like "2h 45m"
        """
        if not gainers:
            return "Unknown"
        
        # Get the earliest next funding time
        next_time = min(g.next_funding_time for g in gainers)
        now = datetime.now()
        
        if next_time <= now:
            return "Now"
        
        delta = next_time - now
        total_seconds = int(delta.total_seconds())
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        
        if hours > 0:
            return f"{hours}h {minutes}m"
        return f"{minutes}m"
    
    def format_volume(self, volume: float) -> str:
        """Format volume with K/M/B suffix."""
        if volume >= 1_000_000_000:
            return f"{volume / 1_000_000_000:.2f}B"
        elif volume >= 1_000_000:
            return f"{volume / 1_000_000:.2f}M"
        elif volume >= 1_000:
            return f"{volume / 1_000:.2f}K"
        return f"{volume:.2f}"


# Singleton instance
bybit_service = BybitService()
