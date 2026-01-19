"""Gate.io Futures API Client"""
import aiohttp
import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class GateIOClient:
    """Client for Gate.io Futures API"""
    
    def __init__(self, base_url: str = "https://api.gateio.ws/api/v4"):
        self.base_url = base_url
        self.session: Optional[aiohttp.ClientSession] = None
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def get_contracts(self, settle: str = "usdt") -> List[Dict]:
        """
        Get all available futures contracts
        
        Args:
            settle: Settlement currency (usdt, btc)
        """
        try:
            url = f"{self.base_url}/futures/{settle}/contracts"
            async with self.session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                if response.status == 200:
                    data = await response.json()
                    logger.debug(f"Gate.io contracts: {len(data)} found")
                    return data
                else:
                    logger.error(f"Gate.io contracts error: {response.status}")
                    return []
        except Exception as e:
            logger.error(f"Gate.io get_contracts error: {e}")
            return []
    
    async def get_all_tickers(self, settle: str = "usdt") -> Dict[str, Dict]:
        """
        Get all ticker prices
        
        Args:
            settle: Settlement currency (usdt, btc)
            
        Returns:
            Dict mapping symbol to price data
        """
        try:
            url = f"{self.base_url}/futures/{settle}/tickers"
            async with self.session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                if response.status == 200:
                    data = await response.json()
                    result = {}
                    for ticker in data:
                        contract = ticker.get('contract', '')
                        if contract:
                            result[contract] = {
                                'price': float(ticker.get('last', 0)),
                                'mark_price': float(ticker.get('mark_price', 0)),
                                'symbol': contract
                            }
                    logger.debug(f"Gate.io: Retrieved {len(result)} tickers")
                    return result
                else:
                    logger.error(f"Gate.io all tickers error: {response.status}")
                    return {}
        except Exception as e:
            logger.error(f"Gate.io get_all_tickers error: {e}")
            return {}
    
    def normalize_symbol(self, symbol: str) -> str:
        """
        Normalize symbol format to standard format
        
        Args:
            symbol: Raw symbol from exchange (e.g., 'BTC_USDT')
            
        Returns:
            Normalized symbol (e.g., 'BTC/USDT')
        """
        # Gate.io uses format like BTC_USDT, convert to BTC/USDT
        return symbol.replace('_', '/')
