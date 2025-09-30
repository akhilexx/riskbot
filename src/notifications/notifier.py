"""
Notifier - Sends alerts via Telegram and SMS
"""
import asyncio
from typing import List, Optional
from datetime import datetime, time as dt_time
from telegram import Bot
from telegram.error import TelegramError
from twilio.rest import Client
from src.utils.config_loader import config
from src.utils.logger import get_logger

logger = get_logger(__name__)


class Notifier:
    """Manages notifications via multiple channels"""
    
    def __init__(self):
        self.config = config
        self.enabled_channels = self.config.get('notifications.enabled_channels', ['telegram'])
        
        # Initialize Telegram
        if 'telegram' in self.enabled_channels:
            self._init_telegram()
        
        # Initialize Twilio (SMS)
        if 'sms' in self.enabled_channels:
            self._init_twilio()
    
    def _init_telegram(self):
        """Initialize Telegram bot"""
        token = self.config.get('api_keys.telegram_bot_token')
        self.chat_id = self.config.get('api_keys.telegram_chat_id')
        
        if not token or token.startswith('$'):
            logger.warning("Telegram bot token not configured")
            self.telegram_bot = None
            return
        
        if not self.chat_id or str(self.chat_id).startswith('$'):
            logger.warning("Telegram chat ID not configured")
            self.telegram_bot = None
            return
        
        try:
            self.telegram_bot = Bot(token=token)
            logger.info("Telegram bot initialized")
        except Exception as e:
            logger.error(f"Failed to initialize Telegram bot: {e}")
            self.telegram_bot = None
    
    def _init_twilio(self):
        """Initialize Twilio client"""
        account_sid = self.config.get('api_keys.twilio_account_sid')
        auth_token = self.config.get('api_keys.twilio_auth_token')
        
        if not account_sid or account_sid.startswith('$'):
            logger.warning("Twilio credentials not configured")
            self.twilio_client = None
            return
        
        try:
            self.twilio_client = Client(account_sid, auth_token)
            self.twilio_from = self.config.get('api_keys.twilio_phone_number')
            self.twilio_to = self.config.get('api_keys.your_phone_number')
            logger.info("Twilio client initialized")
        except Exception as e:
            logger.error(f"Failed to initialize Twilio: {e}")
            self.twilio_client = None
    
    def send_message(self, message: str, image_path: Optional[str] = None, urgent: bool = False):
        """
        Send a message through enabled channels
        
        Args:
            message: Text message to send
            image_path: Optional path to image attachment
            urgent: If True, bypass quiet hours
        """
        # Check quiet hours
        if not urgent and self._is_quiet_hours():
            logger.debug("Skipping notification due to quiet hours")
            return
        
        # Send via Telegram
        if 'telegram' in self.enabled_channels and self.telegram_bot:
            self._send_telegram(message, image_path)
        
        # Send via SMS (without image)
        if 'sms' in self.enabled_channels and self.twilio_client and urgent:
            self._send_sms(message)
    
    def _send_telegram(self, message: str, image_path: Optional[str] = None):
        """Send message via Telegram"""
        try:
            # Create event loop for async operation
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            if image_path:
                # Send photo with caption
                with open(image_path, 'rb') as photo:
                    loop.run_until_complete(
                        self.telegram_bot.send_photo(
                            chat_id=self.chat_id,
                            photo=photo,
                            caption=message,
                            parse_mode='Markdown'
                        )
                    )
            else:
                # Send text message
                loop.run_until_complete(
                    self.telegram_bot.send_message(
                        chat_id=self.chat_id,
                        text=message,
                        parse_mode='Markdown'
                    )
                )
            
            loop.close()
            logger.info("Telegram message sent successfully")
            
        except TelegramError as e:
            logger.error(f"Telegram error: {e}")
        except Exception as e:
            logger.error(f"Failed to send Telegram message: {e}")
    
    def _send_sms(self, message: str):
        """Send SMS via Twilio"""
        try:
            # Truncate message for SMS (160 char limit)
            sms_message = message[:160]
            
            self.twilio_client.messages.create(
                body=sms_message,
                from_=self.twilio_from,
                to=self.twilio_to
            )
            
            logger.info("SMS sent successfully")
            
        except Exception as e:
            logger.error(f"Failed to send SMS: {e}")
    
    def send_analysis(self, analysis: str, screenshots: dict):
        """Send trading analysis with chart screenshots"""
        if not self.config.get('notifications.send_daily_analysis', True):
            return
        
        # Send header message
        header = f"📊 *XAUUSD Trading Analysis*\n{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        # Split analysis into chunks (Telegram has 4096 char limit)
        max_length = 4000
        analysis_parts = [analysis[i:i+max_length] for i in range(0, len(analysis), max_length)]
        
        # Send first part with first screenshot
        first_screenshot = list(screenshots.values())[0] if screenshots else None
        self.send_message(header + analysis_parts[0], image_path=first_screenshot)
        
        # Send remaining parts
        for part in analysis_parts[1:]:
            self.send_message(part)
        
        # Send remaining screenshots
        for i, (timeframe, path) in enumerate(list(screenshots.items())[1:], 1):
            self.send_message(f"📈 {timeframe.upper()} Chart", image_path=path)
    
    def send_position_alert(self, alert: dict):
        """Send alert about position"""
        if not self.config.get('notifications.send_position_updates', True):
            return
        
        position = alert['position']
        message = alert['message']
        severity = alert.get('severity', 'medium')
        
        # Format position details
        details = (
            f"\n\n*Position Details:*\n"
            f"Ticket: #{position.ticket}\n"
            f"Type: {'BUY' if position.type == 0 else 'SELL'}\n"
            f"Entry: {position.open_price:.5f}\n"
            f"Current: {position.current_price:.5f}\n"
            f"P&L: ${position.profit:.2f}\n"
            f"SL: {position.sl:.5f} | TP: {position.tp:.5f}"
        )
        
        full_message = message + details
        
        # Urgent if high severity
        urgent = (severity == 'high')
        
        self.send_message(full_message, urgent=urgent)
    
    def send_error(self, error_message: str):
        """Send error notification"""
        if not self.config.get('notifications.send_error_alerts', True):
            return
        
        message = f"❌ *RiskBot Error*\n\n{error_message}"
        self.send_message(message, urgent=True)
    
    def _is_quiet_hours(self) -> bool:
        """Check if we're in quiet hours"""
        if not self.config.get('notifications.quiet_hours.enabled', False):
            return False
        
        now = datetime.now().time()
        start = self._parse_time(self.config.get('notifications.quiet_hours.start', '23:00'))
        end = self._parse_time(self.config.get('notifications.quiet_hours.end', '07:00'))
        
        if start < end:
            return start <= now <= end
        else:  # Crosses midnight
            return now >= start or now <= end
    
    def _parse_time(self, time_str: str) -> dt_time:
        """Parse time string (HH:MM) to time object"""
        hour, minute = map(int, time_str.split(':'))
        return dt_time(hour, minute) 