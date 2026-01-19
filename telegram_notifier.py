"""Telegram Notification System"""
import logging
from telegram import Bot
from telegram.error import TelegramError
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class TelegramNotifier:
    """Sends Telegram notifications for arbitrage opportunities"""
    
    def __init__(self, bot_token: str, chat_id: int, topic_id: Optional[int] = None):
        """
        Initialize Telegram notifier
        
        Args:
            bot_token: Telegram bot token
            chat_id: Chat ID to send messages to
            topic_id: Optional topic/thread ID for group topics
        """
        self.bot = Bot(token=bot_token)
        self.chat_id = chat_id
        self.topic_id = topic_id
        
    async def send_startup_message(self):
        """Send bot startup notification"""
        message = (
            "🚀 <b>Arbitrage Bot Started</b>\n\n"
            "Monitoring futures price spreads:\n"
            "• MEXC ↔ AsterDEX\n"
            "• Gate.io ↔ AsterDEX\n\n"
            "Alert threshold: <b>1%</b>\n"
            "Status: <b>Active ✅</b>"
        )
        
        await self.send_message(message)
    
    async def send_opportunity_alert(self, opportunity: Dict):
        """
        Send arbitrage opportunity alert in compact format
        
        Args:
            opportunity: Dict with opportunity details from SpreadDetector
        """
        symbol = opportunity['symbol']
        exchange_a = opportunity['exchange_a']
        exchange_b = opportunity['exchange_b']
        price_a = opportunity['price_a']
        price_b = opportunity['price_b']
        spread = opportunity['spread_percent']
        direction = opportunity['direction']
        
        # Remove slash from symbol for compact display (BTC/USDT -> BTCUSDT)
        symbol_clean = symbol.replace('/', '')
        
        # Determine which exchange to short and which to long based on prices
        if price_a > price_b:
            # Exchange A is higher -> SHORT A, LONG B
            short_exchange = exchange_a
            short_price = price_a
            long_exchange = exchange_b
            long_price = price_b
        else:
            # Exchange B is higher -> SHORT B, LONG A
            short_exchange = exchange_b
            short_price = price_b
            long_exchange = exchange_a
            long_price = price_a
        
        # Compact format message
        message = (
            f"<b>{symbol_clean}</b>\n"
            f" {spread:.1f}%\n"
            f"{short_exchange} Short <code>${short_price:.4f}</code>🔴\n"
            f"{long_exchange} Long <code>${long_price:.4f}</code>🟢"
        )
        
        await self.send_message(message)
        logger.info(f"Alert sent: {symbol_clean} {spread:.1f}% ({short_exchange} ${short_price:.4f} -> {long_exchange} ${long_price:.4f})")
    
    async def send_message(self, text: str):
        """
        Send message to Telegram
        
        Args:
            text: Message text (supports HTML formatting)
        """
        try:
            kwargs = {
                'chat_id': self.chat_id,
                'text': text,
                'parse_mode': 'HTML'
            }
            
            # Add topic ID if specified
            if self.topic_id is not None:
                kwargs['message_thread_id'] = self.topic_id
            
            await self.bot.send_message(**kwargs)
            
        except TelegramError as e:
            logger.error(f"Telegram error: {e}")
        except Exception as e:
            logger.error(f"Error sending Telegram message: {e}")
    
    async def send_error_alert(self, error_message: str):
        """Send error notification"""
        message = f"⚠️ <b>Bot Error</b>\n\n{error_message}"
        await self.send_message(message)
