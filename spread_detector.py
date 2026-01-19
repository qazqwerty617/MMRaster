"""Spread Detection Logic"""
import logging
from typing import Dict, Optional, Tuple
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class SpreadDetector:
    """Detects arbitrage opportunities between exchanges"""
    
    def __init__(self, min_threshold_percent: float = 8.0, cooldown_seconds: int = 60):
        """
        Initialize spread detector
        
        Args:
            min_threshold_percent: Minimum spread percentage to trigger alert
            cooldown_seconds: Cooldown period between alerts for same symbol
        """
        self.min_threshold = min_threshold_percent
        self.cooldown_seconds = cooldown_seconds
        self.last_alerts: Dict[str, datetime] = {}  # symbol -> last alert time
        
    def calculate_spread(self, price_a: float, price_b: float) -> float:
        """
        Calculate percentage spread between two prices
        
        Args:
            price_a: Price from exchange A
            price_b: Price from exchange B
            
        Returns:
            Spread percentage (positive if A > B, negative if B > A)
        """
        if price_b == 0:
            return 0.0
        
        spread = ((price_a - price_b) / price_b) * 100
        return spread
    
    def check_spread(
        self, 
        symbol: str,
        exchange_a: str,
        exchange_b: str,
        price_a: float,
        price_b: float
    ) -> Optional[Dict]:
        """
        Check if spread meets threshold and cooldown has passed
        
        Args:
            symbol: Trading symbol (normalized format like 'BTC/USDT')
            exchange_a: Name of first exchange
            exchange_b: Name of second exchange
            price_a: Price from exchange A
            price_b: Price from exchange B
            
        Returns:
            Dict with opportunity details if spread >= threshold, None otherwise
        """
        spread = self.calculate_spread(price_a, price_b)
        abs_spread = abs(spread)
        
        # Check if meets threshold
        if abs_spread < self.min_threshold:
            return None
        
        # Check cooldown
        alert_key = f"{exchange_a}_{exchange_b}_{symbol}"
        now = datetime.now()
        
        if alert_key in self.last_alerts:
            last_alert = self.last_alerts[alert_key]
            if (now - last_alert).total_seconds() < self.cooldown_seconds:
                logger.debug(f"Cooldown active for {alert_key}")
                return None
        
        # Update last alert time
        self.last_alerts[alert_key] = now
        
        # Determine direction
        if spread > 0:
            # Exchange A price higher than B
            direction = "SHORT"
            opportunity_type = "🔴 SHORT"
            description = f"Sell {exchange_a} @ {price_a:.4f}, Buy {exchange_b} @ {price_b:.4f}"
        else:
            # Exchange B price higher than A
            direction = "LONG"
            opportunity_type = "🟢 LONG"
            description = f"Buy {exchange_a} @ {price_a:.4f}, Sell {exchange_b} @ {price_b:.4f}"
        
        return {
            'symbol': symbol,
            'exchange_a': exchange_a,
            'exchange_b': exchange_b,
            'price_a': price_a,
            'price_b': price_b,
            'spread_percent': abs_spread,
            'direction': direction,
            'opportunity_type': opportunity_type,
            'description': description,
            'timestamp': now
        }
    
    def cleanup_old_alerts(self, max_age_minutes: int = 10):
        """
        Remove old alert records to prevent memory buildup
        
        Args:
            max_age_minutes: Maximum age of alert records to keep
        """
        now = datetime.now()
        cutoff = now - timedelta(minutes=max_age_minutes)
        
        # Remove old entries
        self.last_alerts = {
            k: v for k, v in self.last_alerts.items()
            if v > cutoff
        }
