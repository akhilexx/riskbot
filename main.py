#!/usr/bin/env python3
"""
RiskBot - Automated Trading Analysis & Monitoring System
Main Entry Point
"""
import sys
import argparse
import signal
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.utils.logger import get_logger
from src.utils.config_loader import config
from src.screenshot.screenshot_manager import ScreenshotManager
from src.analysis.llm_analyzer import LLMAnalyzer
from src.monitoring.position_monitor import PositionMonitor
from src.notifications.notifier import Notifier
from src.scheduler.task_scheduler import TaskScheduler

logger = get_logger(__name__)


class RiskBot:
    """Main RiskBot application"""
    
    def __init__(self):
        """Initialize all components"""
        logger.info("=" * 80)
        logger.info("Initializing RiskBot")
        logger.info("=" * 80)
        
        try:
            self.screenshot_manager = ScreenshotManager()
            self.analyzer = LLMAnalyzer()
            self.position_monitor = PositionMonitor()
            self.notifier = Notifier()
            self.scheduler = TaskScheduler(self)
            
            logger.info("All components initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize RiskBot: {e}")
            self.notifier = Notifier()  # Try to send error notification
            self.notifier.send_error(f"RiskBot initialization failed: {e}")
            raise
    
    def run_daily_analysis(self):
        """Run complete daily analysis workflow"""
        logger.info("Starting daily analysis workflow")
        
        try:
            # 1. Capture screenshots
            logger.info("Capturing chart screenshots...")
            screenshots = self.screenshot_manager.capture_all_timeframes()
            
            if not screenshots:
                raise Exception("Failed to capture screenshots")
            
            logger.info(f"Captured {len(screenshots)} screenshots")
            
            # 2. Get current positions
            logger.info("Fetching current positions...")
            positions = self.position_monitor.get_open_positions()
            positions_text = self.position_monitor.format_positions_summary(positions)
            
            # 3. Run LLM analysis
            logger.info("Running AI analysis...")
            analysis = self.analyzer.analyze_charts(screenshots, positions_text)
            
            # 4. Send notifications
            logger.info("Sending analysis via notifications...")
            self.notifier.send_analysis(analysis, screenshots)
            
            logger.info("Daily analysis completed successfully")
            
        except Exception as e:
            error_msg = f"Daily analysis failed: {e}"
            logger.error(error_msg)
            self.notifier.send_error(error_msg)
    
    def check_positions(self):
        """Check positions and send alerts if needed"""
        try:
            # Get positions
            positions = self.position_monitor.get_open_positions()
            
            if not positions:
                logger.debug("No positions to monitor")
                return
            
            # Check for alerts
            alerts = self.position_monitor.check_alerts(positions)
            
            # Send alerts
            for alert in alerts:
                logger.info(f"Position alert: {alert['type']}")
                self.notifier.send_position_alert(alert)
            
        except Exception as e:
            logger.error(f"Error checking positions: {e}")
    
    def cleanup_old_data(self):
        """Clean up old screenshots and analyses"""
        logger.info("Running data cleanup")
        
        try:
            self.screenshot_manager.cleanup_old_screenshots()
            self.analyzer.cleanup_old_analyses()
            logger.info("Data cleanup completed")
        except Exception as e:
            logger.error(f"Cleanup failed: {e}")
    
    def start_automation(self):
        """Start automated scheduling"""
        logger.info("Starting automation mode")
        
        # Show schedule
        logger.info("Scheduled tasks:")
        for job in self.scheduler.get_next_runs():
            logger.info(f"  - {job['name']}: {job['next_run']}")
        
        # Start scheduler
        self.scheduler.start()
        
        # Send startup notification
        self.notifier.send_message(
            "🤖 *RiskBot Started*\n\n"
            "Automation is now active.\n"
            "Daily analysis will run as scheduled.\n"
            "Position monitoring is active.",
            urgent=False
        )
        
        # Keep running
        try:
            logger.info("RiskBot is running. Press Ctrl+C to stop.")
            signal.pause()
        except KeyboardInterrupt:
            logger.info("Shutdown signal received")
            self.shutdown()
    
    def shutdown(self):
        """Clean shutdown"""
        logger.info("Shutting down RiskBot")
        
        try:
            self.scheduler.stop()
            self.position_monitor.shutdown()
            
            self.notifier.send_message(
                "🛑 *RiskBot Stopped*\n\n"
                "Automation has been stopped.",
                urgent=False
            )
            
        except Exception as e:
            logger.error(f"Error during shutdown: {e}")
        
        logger.info("RiskBot shut down successfully")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='RiskBot - Automated Trading Analysis & Monitoring',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --start              Start automated mode (runs 24/7)
  %(prog)s --analyze            Run analysis once now
  %(prog)s --monitor            Check positions once now
  %(prog)s --test               Test all components
        """
    )
    
    parser.add_argument('--start', action='store_true',
                        help='Start automated mode with scheduling')
    parser.add_argument('--analyze', action='store_true',
                        help='Run daily analysis once')
    parser.add_argument('--monitor', action='store_true',
                        help='Check positions once')
    parser.add_argument('--test', action='store_true',
                        help='Test all components')
    
    args = parser.parse_args()
    
    # Initialize RiskBot
    try:
        bot = RiskBot()
    except Exception as e:
        logger.error(f"Failed to start RiskBot: {e}")
        sys.exit(1)
    
    # Execute requested action
    try:
        if args.start:
            # Start automated mode
            bot.start_automation()
        
        elif args.analyze:
            # Run analysis once
            logger.info("Running one-time analysis")
            bot.run_daily_analysis()
            logger.info("Analysis complete")
        
        elif args.monitor:
            # Check positions once
            logger.info("Checking positions")
            bot.check_positions()
            logger.info("Position check complete")
        
        elif args.test:
            # Test all components
            logger.info("Testing all components...")
            
            # Test notifications
            bot.notifier.send_message("🧪 RiskBot test message")
            
            # Test screenshot
            logger.info("Testing screenshot capture...")
            screenshots = bot.screenshot_manager.capture_all_timeframes()
            logger.info(f"Captured {len(screenshots)} screenshots")
            
            # Test position monitor
            logger.info("Testing position monitor...")
            positions = bot.position_monitor.get_open_positions()
            logger.info(f"Found {len(positions)} open positions")
            
            logger.info("✅ All tests completed")
        
        else:
            # No argument provided
            parser.print_help()
            sys.exit(1)
    
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
        bot.shutdown()
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        bot.notifier.send_error(str(e))
        sys.exit(1)


if __name__ == '__main__':
    main() 