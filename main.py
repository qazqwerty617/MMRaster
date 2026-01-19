"""
Multi-Exchange Futures Arbitrage Bot

Monitors price differences between MEXC/Gate.io and AsterDEX futures markets.
Sends Telegram alerts when spread >= 8%.
"""
import asyncio
import logging
import yaml
import sys
from typing import Dict, Set
from pathlib import Path

from exchanges.asterdex_client import AsterDEXClient
from exchanges.mexc_client import MEXCClient
from exchanges.gateio_client import GateIOClient
from spread_detector import SpreadDetector
from telegram_notifier import TelegramNotifier


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('arbitrage_bot.log', encoding='utf-8')
    ]
)

# Fix Windows console encoding
import io
for handler in logging.root.handlers:
    if isinstance(handler, logging.StreamHandler) and handler.stream == sys.stdout:
        handler.stream = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

logger = logging.getLogger(__name__)


class ArbitrageBot:
    """Main arbitrage monitoring bot"""
    
    def __init__(self, config_path: str = 'config.yaml'):
        """Initialize bot with configuration"""
        self.config = self.load_config(config_path)
        self.running = False
        
        # Initialize components
        self.asterdex = None
        self.mexc = None
        self.gateio = None
        self.detector = None
        self.notifier = None
        
    def load_config(self, config_path: str) -> Dict:
        """Load configuration from YAML file"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            logger.info(f"Configuration loaded from {config_path}")
            return config
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            sys.exit(1)
    
    async def initialize(self):
        """Initialize all components"""
        logger.info("Initializing bot components...")
        
        # Initialize exchange clients
        self.asterdex = AsterDEXClient(
            base_url=self.config['exchanges']['asterdex']['base_url']
        )
        await self.asterdex.__aenter__()
        
        self.mexc = MEXCClient(
            base_url=self.config['exchanges']['mexc']['base_url']
        )
        await self.mexc.__aenter__()
        
        self.gateio = GateIOClient(
            base_url=self.config['exchanges']['gateio']['base_url']
        )
        await self.gateio.__aenter__()
        
        # Initialize spread detector
        self.detector = SpreadDetector(
            min_threshold_percent=self.config['spread']['min_threshold_percent'],
            cooldown_seconds=self.config['spread']['alert_cooldown_seconds']
        )
        
        # Initialize Telegram notifier
        self.notifier = TelegramNotifier(
            bot_token=self.config['telegram']['bot_token'],
            chat_id=self.config['telegram']['chat_id'],
            topic_id=self.config['telegram'].get('topic_id')
        )
        
        # Send startup message
        await self.notifier.send_startup_message()
        logger.info("✅ Bot initialized successfully")
    
    async def cleanup(self):
        """Cleanup resources"""
        logger.info("Cleaning up resources...")
        
        if self.asterdex:
            await self.asterdex.__aexit__(None, None, None)
        if self.mexc:
            await self.mexc.__aexit__(None, None, None)
        if self.gateio:
            await self.gateio.__aexit__(None, None, None)
    
    def find_common_symbols(
        self, 
        asterdex_symbols: Set[str],
        exchange_symbols: Set[str]
    ) -> Set[str]:
        """
        Find symbols common to both exchanges
        
        Args:
            asterdex_symbols: Normalized symbols from AsterDEX
            exchange_symbols: Normalized symbols from another exchange
            
        Returns:
            Set of common symbols
        """
        common = asterdex_symbols.intersection(exchange_symbols)
        logger.info(f"Found {len(common)} common symbols")
        return common
    
    async def check_spreads_with_cache(self, asterdex_normalized: Dict, exchange_name: str, exchange_tickers: Dict):
        """Check spreads using cached AsterDEX data"""
        if not exchange_tickers:
            return
        
        # Normalize exchange symbols
        if exchange_name == 'MEXC':
            exchange_normalized = {
                self.mexc.normalize_symbol(s): v 
                for s, v in exchange_tickers.items()
            }
        else:  # Gate.io
            exchange_normalized = {
                self.gateio.normalize_symbol(s): v 
                for s, v in exchange_tickers.items()
            }
        
        # Find common symbols
        common_symbols = self.find_common_symbols(
            set(asterdex_normalized.keys()),
            set(exchange_normalized.keys())
        )
        
        if len(common_symbols) == 0:
            return
        
        # Check spreads
        for symbol in common_symbols:
            asterdex_price = asterdex_normalized[symbol]['price']
            exchange_price = exchange_normalized[symbol]['price']
            
            if asterdex_price == 0 or exchange_price == 0:
                continue
            
            # Calculate spread
            spread_calc = abs((exchange_price - asterdex_price) / asterdex_price) * 100
            
            # SANITY CHECK: Skip if spread > 30% (likely wrong data/different pairs)
            if spread_calc > 30:
                continue
            
            opportunity = self.detector.check_spread(
                symbol=symbol,
                exchange_a=exchange_name,
                exchange_b='AsterDEX',
                price_a=exchange_price,
                price_b=asterdex_price
            )
            
            if opportunity:
                logger.info(f"OPPORTUNITY: {symbol} {spread_calc:.2f}% ({exchange_name} ${exchange_price:.4f} vs AsterDEX ${asterdex_price:.4f})")
                await self.notifier.send_opportunity_alert(opportunity)
                # Small delay to avoid sending messages in batches
                await asyncio.sleep(0.5)
    
    async def check_mexc_asterdex(self, asterdex_normalized: Dict):
        """Check MEXC vs AsterDEX spreads using cached AsterDEX data"""
        try:
            mexc_tickers = await self.mexc.get_all_tickers()
            if not mexc_tickers:
                logger.debug("Failed to fetch tickers from MEXC")
                return
            
            await self.check_spreads_with_cache(asterdex_normalized, 'MEXC', mexc_tickers)
                    
        except Exception as e:
            logger.error(f"Error checking MEXC-AsterDEX: {e}")
    
    async def check_gateio_asterdex(self, asterdex_normalized: Dict):
        """Check Gate.io vs AsterDEX spreads using cached AsterDEX data"""
        try:
            gateio_tickers = await self.gateio.get_all_tickers()
            if not gateio_tickers:
                logger.debug("Failed to fetch tickers from Gate.io")
                return
            
            await self.check_spreads_with_cache(asterdex_normalized, 'Gate.io', gateio_tickers)
                    
        except Exception as e:
            logger.error(f"Error checking Gate.io-AsterDEX: {e}")
    
    async def monitor_loop(self):
        """Main monitoring loop"""
        logger.info("Starting price monitoring...")
        poll_interval = self.config['polling']['interval_seconds']
        
        iteration = 0
        while self.running:
            try:
                iteration += 1
                
                # Fetch AsterDEX data ONCE per iteration
                asterdex_tickers = await self.asterdex.get_all_tickers()
                
                if not asterdex_tickers:
                    logger.warning("Failed to fetch AsterDEX tickers, waiting...")
                    await asyncio.sleep(poll_interval)
                    continue
                
                # Normalize AsterDEX symbols once
                asterdex_normalized = {
                    self.asterdex.normalize_symbol(s): v 
                    for s, v in asterdex_tickers.items()
                }
                
                logger.info(f"Iteration {iteration}: AsterDEX {len(asterdex_normalized)} pairs")
                
                # Check both exchange pairs concurrently, reusing AsterDEX data
                await asyncio.gather(
                    self.check_mexc_asterdex(asterdex_normalized),
                    self.check_gateio_asterdex(asterdex_normalized),
                    return_exceptions=True
                )
                
                # Cleanup old alert records every 100 iterations
                if iteration % 100 == 0:
                    self.detector.cleanup_old_alerts()
                
                # Wait before next iteration
                await asyncio.sleep(poll_interval)
                
            except Exception as e:
                logger.error(f"Error in monitor loop: {e}")
                await asyncio.sleep(poll_interval)
    
    async def run(self):
        """Run the bot"""
        try:
            await self.initialize()
            self.running = True
            await self.monitor_loop()
        except KeyboardInterrupt:
            logger.info("Bot stopped by user")
        except Exception as e:
            logger.error(f"Fatal error: {e}")
            if self.notifier:
                await self.notifier.send_error_alert(f"Fatal error: {str(e)}")
        finally:
            self.running = False
            await self.cleanup()
            logger.info("Bot shutdown complete")


async def main():
    """Main entry point"""
    bot = ArbitrageBot()
    await bot.run()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Shutdown complete")
