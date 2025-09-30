"""
Screenshot Manager - Captures trading charts from TradingView or MT5
"""
import time
from pathlib import Path
from datetime import datetime
from typing import List, Dict
from playwright.sync_api import sync_playwright, Page, Browser
from PIL import Image
from src.utils.config_loader import config
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ScreenshotManager:
    """Manages automated screenshot capture from TradingView"""
    
    def __init__(self):
        self.config = config
        self.platform = self.config.get('screenshots.platform', 'tradingview')
        self.timeframes = self.config.get('screenshots.timeframes', ['15m', '1h', '4h', '1d', '1w'])
        self.symbol = self.config.get('trading.symbol', 'XAUUSD')
        self.save_path = Path(self.config.get('screenshots.save_path', 'data/screenshots'))
        self.save_path.mkdir(parents=True, exist_ok=True)
        
    def capture_all_timeframes(self) -> Dict[str, str]:
        """
        Capture screenshots for all configured timeframes
        Returns: Dict mapping timeframe to file path
        """
        logger.info(f"Starting screenshot capture for {len(self.timeframes)} timeframes")
        
        if self.platform == 'tradingview':
            return self._capture_tradingview()
        elif self.platform == 'mt5':
            return self._capture_mt5()
        else:
            raise ValueError(f"Unsupported platform: {self.platform}")
    
    def _capture_tradingview(self) -> Dict[str, str]:
        """Capture screenshots from TradingView using Playwright"""
        screenshots = {}
        
        with sync_playwright() as p:
            # Launch browser
            headless = self.config.get('advanced.headless', True)
            browser = p.chromium.launch(headless=headless)
            
            try:
                # Create context with desktop viewport
                context = browser.new_context(
                    viewport={
                        'width': self.config.get('screenshots.width', 1920),
                        'height': self.config.get('screenshots.height', 1080)
                    },
                    user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
                )
                
                page = context.new_page()
                
                # Login to TradingView (if credentials provided)
                if self._login_tradingview(page):
                    logger.info("Logged in to TradingView successfully")
                
                # Capture each timeframe
                for timeframe in self.timeframes:
                    try:
                        screenshot_path = self._capture_timeframe(page, timeframe)
                        screenshots[timeframe] = screenshot_path
                        logger.info(f"Captured {timeframe}: {screenshot_path}")
                        time.sleep(2)  # Wait between captures
                    except Exception as e:
                        logger.error(f"Failed to capture {timeframe}: {e}")
                
            finally:
                browser.close()
        
        return screenshots
    
    def _login_tradingview(self, page: Page) -> bool:
        """Login to TradingView if credentials are provided"""
        username = self.config.get('screenshots.tradingview.username')
        password = self.config.get('screenshots.tradingview.password')
        
        if not username or not password or username.startswith('$'):
            logger.info("No TradingView credentials provided, proceeding without login")
            return False
        
        try:
            # Navigate to login page
            page.goto('https://www.tradingview.com/accounts/signin/', timeout=30000)
            time.sleep(2)
            
            # Click email login button
            page.click('button[name="Email"]', timeout=10000)
            time.sleep(1)
            
            # Enter credentials
            page.fill('input[name="username"]', username)
            page.fill('input[name="password"]', password)
            
            # Submit
            page.click('button[type="submit"]')
            time.sleep(5)
            
            return True
            
        except Exception as e:
            logger.warning(f"Failed to login to TradingView: {e}")
            return False
    
    def _capture_timeframe(self, page: Page, timeframe: str) -> str:
        """Capture screenshot for a specific timeframe"""
        # Convert timeframe to TradingView format
        tv_timeframe = self._convert_timeframe(timeframe)
        
        # Build TradingView URL
        base_url = self.config.get('screenshots.tradingview.url', 'https://www.tradingview.com/chart/')
        chart_url = f"{base_url}?symbol={self.symbol}&interval={tv_timeframe}"
        
        logger.debug(f"Navigating to {chart_url}")
        page.goto(chart_url, timeout=30000)
        
        # Wait for chart to load
        time.sleep(5)
        
        # Try to close any popups
        try:
            page.click('button[aria-label="Close"]', timeout=2000)
        except:
            pass
        
        # Take screenshot
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.symbol}_{timeframe}_{timestamp}.png"
        filepath = self.save_path / filename
        
        # Screenshot the chart area
        page.screenshot(path=str(filepath), full_page=False)
        
        return str(filepath)
    
    def _convert_timeframe(self, timeframe: str) -> str:
        """Convert timeframe notation to TradingView format"""
        mapping = {
            '1m': '1',
            '5m': '5',
            '15m': '15',
            '30m': '30',
            '1h': '60',
            '4h': '240',
            '1d': 'D',
            '1w': 'W',
            '1M': 'M'
        }
        return mapping.get(timeframe.lower(), timeframe)
    
    def _capture_mt5(self) -> Dict[str, str]:
        """Capture screenshots from MT5 (to be implemented)"""
        logger.warning("MT5 screenshot capture not yet implemented")
        # This would require MT5 automation or screen capture
        # Implementation depends on whether MT5 is running locally or remotely
        return {}
    
    def cleanup_old_screenshots(self, days: int = None):
        """Delete screenshots older than specified days"""
        if days is None:
            days = self.config.get('advanced.keep_screenshots_days', 30)
        
        cutoff_time = time.time() - (days * 86400)
        deleted = 0
        
        for filepath in self.save_path.glob('*.png'):
            if filepath.stat().st_mtime < cutoff_time:
                filepath.unlink()
                deleted += 1
        
        if deleted > 0:
            logger.info(f"Cleaned up {deleted} old screenshots") 