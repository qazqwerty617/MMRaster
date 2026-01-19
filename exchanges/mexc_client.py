"""MEXC Futures API Client"""
import aiohttp
import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class MEXCClient:
    """Client for MEXC Futures API"""
    
    def __init__(self, base_url: str = "https://contract.mexc.com"):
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
            url = f"{self.base_url}/api/v1/contract/detail"
            async with self.session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                if response.status == 200:
                    data = await response.json()
                    if data.get('success'):
                        contracts = data.get('data', [])
                        logger.debug(f"MEXC contracts: {len(contracts)} found")
                        return contracts
                    else:
                        logger.error(f"MEXC contracts API returned success=false")
                        return []
                else:
                    logger.error(f"MEXC contracts error: {response.status}")
                    return []
        except Exception as e:
            logger.error(f"MEXC get_contracts error: {e}")
            return []
    
    async def get_all_tickers(self) -> Dict[str, Dict]:
        """
        Get all ticker prices
        
        Returns:
            Dict mapping symbol to price data
        """
        try:
            url = f"{self.base_url}/api/v1/contract/ticker"
            async with self.session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                if response.status == 200:
                    data = await response.json()
                    if data.get('success'):
                        tickers = data.get('data', [])
                        result = {}
                        for ticker in tickers:
                            symbol = ticker.get('symbol', '')
                            if symbol:
                                # MEXC uses format like BTC_USDT
                                result[symbol] = {
                                    'price': float(ticker.get('lastPrice', 0)),
                                    'mark_price': float(ticker.get('fairPrice', 0)),
                                    'symbol': symbol
                                }
                        logger.debug(f"MEXC: Retrieved {len(result)} tickers")
                        return result
                    else:
                        logger.error(f"MEXC tickers API returned success=false")
                        return {}
                else:
                    logger.error(f"MEXC all tickers error: {response.status}")
                    return {}
        except Exception as e:
            logger.error(f"MEXC get_all_tickers error: {e}")
            return {}
    
    def normalize_symbol(self, symbol: str) -> str:
        """
        Normalize symbol format to standard format
        
        Args:
            symbol: Raw symbol from exchange (e.g., 'BTC_USDT')
            
        Returns:
            Normalized symbol (e.g., 'BTC/USDT')
        """
        # MEXC uses format like BTC_USDT, convert to BTC/USDT
        return symbol.replace('_', '/')
