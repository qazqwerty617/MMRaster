"""AsterDEX Futures API Client"""
import aiohttp
import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class AsterDEXClient:
    """Client for AsterDEX Futures API"""
    
    def __init__(self, base_url: str = "https://fapi.asterdex.com"):
        self.base_url = base_url
        self.session: Optional[aiohttp.ClientSession] = None
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def get_contracts(self) -> List[Dict]:
        """Get all available futures contracts"""
        try:
            url = f"{self.base_url}/fapi/v1/contracts"
            async with self.session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                if response.status == 200:
                    data = await response.json()
                    logger.debug(f"AsterDEX contracts: {len(data)} found")
                    return data
                else:
                    logger.error(f"AsterDEX contracts error: {response.status}")
                    return []
        except Exception as e:
            logger.error(f"AsterDEX get_contracts error: {e}")
            return []
    
    async def get_ticker(self, symbol: Optional[str] = None) -> Dict:
        """
        Get ticker price data
        
        Args:
            symbol: Optional symbol filter (e.g., 'BTCUSDT')
            
        Returns:
            Dict with price data
        """
        try:
            url = f"{self.base_url}/fapi/v1/ticker/price"
            params = {}
            if symbol:
                params['symbol'] = symbol
                
            async with self.session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=10)) as response:
                if response.status == 200:
                    data = await response.json()
                    return data
                else:
                    logger.error(f"AsterDEX ticker error: {response.status}")
                    return {}
        except Exception as e:
            logger.error(f"AsterDEX get_ticker error: {e}")
            return {}
    
    async def get_all_tickers(self) -> Dict[str, Dict]:
        """
        Get all ticker prices using 24hr ticker endpoint
        
        Returns:
            Dict mapping symbol to price data
        """
        try:
            import time
            current_time_ms = int(time.time() * 1000)
            
            url = f"{self.base_url}/fapi/v1/ticker/24hr"
            async with self.session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                if response.status == 200:
                    data = await response.json()
                    # Convert list to dict keyed by symbol
                    if isinstance(data, list):
                        result = {}
                        skipped_stale = 0
                        for item in data:
                            symbol = item.get('symbol', '')
                            if not symbol:
                                continue
                            
                            # Check if data is fresh (within last 10 minutes)
                            close_time = item.get('closeTime', 0)
                            age_minutes = (current_time_ms - close_time) / 1000 / 60
                            
                            if age_minutes > 10:
                                skipped_stale += 1
                                logger.debug(f"Skipping {symbol}: data is {age_minutes:.1f} minutes old")
                                continue
                            
                            last_price = float(item.get('lastPrice', 0))
                            if last_price > 0:
                                result[symbol] = {
                                    'price': last_price,
                                    'symbol': symbol,
                                    'close_time': close_time
                                }
                        
                        logger.debug(f"AsterDEX: Retrieved {len(result)} fresh tickers, skipped {skipped_stale} stale")
                        return result
                    else:
                        logger.error(f"Unexpected AsterDEX ticker format: {type(data)}")
                        return {}
                else:
                    logger.error(f"AsterDEX all tickers error: {response.status}")
                    return {}
        except Exception as e:
            logger.error(f"AsterDEX get_all_tickers error: {e}")
            return {}
    
    def normalize_symbol(self, symbol: str) -> str:
        """
        Normalize symbol format to standard format
        
        Args:
            symbol: Raw symbol from exchange (e.g., 'BTCUSDT')
            
        Returns:
            Normalized symbol (e.g., 'BTC/USDT')
        """
        # AsterDEX uses format like BTCUSDT, convert to BTC/USDT
        if 'USDT' in symbol:
            base = symbol.replace('USDT', '')
            return f"{base}/USDT"
        return symbol
