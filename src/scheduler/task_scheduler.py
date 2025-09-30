"""
Task Scheduler - Manages scheduled tasks for analysis and monitoring
"""
import time
import threading
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz
from src.utils.config_loader import config
from src.utils.logger import get_logger

logger = get_logger(__name__)


class TaskScheduler:
    """Manages scheduled tasks"""
    
    def __init__(self, riskbot):
        """
        Args:
            riskbot: Reference to main RiskBot instance
        """
        self.riskbot = riskbot
        self.config = config
        self.timezone = pytz.timezone(self.config.get('analysis.timezone', 'UTC'))
        
        # Create scheduler
        self.scheduler = BackgroundScheduler(timezone=self.timezone)
        self.monitoring_thread = None
        self.monitoring_active = False
    
    def start(self):
        """Start all scheduled tasks"""
        logger.info("Starting task scheduler")
        
        # Schedule daily analysis
        analysis_times = self.config.get('analysis.schedule', ['08:00', '16:00', '22:00'])
        for time_str in analysis_times:
            hour, minute = map(int, time_str.split(':'))
            self.scheduler.add_job(
                self.riskbot.run_daily_analysis,
                CronTrigger(hour=hour, minute=minute, timezone=self.timezone),
                id=f'analysis_{time_str}',
                name=f'Daily Analysis at {time_str}'
            )
            logger.info(f"Scheduled daily analysis at {time_str}")
        
        # Schedule cleanup tasks (daily at 3 AM)
        self.scheduler.add_job(
            self.riskbot.cleanup_old_data,
            CronTrigger(hour=3, minute=0, timezone=self.timezone),
            id='cleanup',
            name='Daily Cleanup'
        )
        logger.info("Scheduled daily cleanup at 03:00")
        
        # Start scheduler
        self.scheduler.start()
        
        # Start continuous position monitoring in separate thread
        self.start_monitoring()
        
        logger.info("Task scheduler started successfully")
    
    def start_monitoring(self):
        """Start continuous position monitoring"""
        if self.monitoring_active:
            logger.warning("Monitoring already active")
            return
        
        self.monitoring_active = True
        self.monitoring_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitoring_thread.start()
        logger.info("Position monitoring thread started")
    
    def _monitoring_loop(self):
        """Continuous monitoring loop"""
        check_interval = self.config.get('monitoring.check_interval', 15) * 60  # seconds
        
        while self.monitoring_active:
            try:
                self.riskbot.check_positions()
            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}")
            
            time.sleep(check_interval)
    
    def stop(self):
        """Stop scheduler and monitoring"""
        logger.info("Stopping task scheduler")
        
        # Stop monitoring thread
        self.monitoring_active = False
        if self.monitoring_thread:
            self.monitoring_thread.join(timeout=5)
        
        # Stop scheduler
        if self.scheduler.running:
            self.scheduler.shutdown()
        
        logger.info("Task scheduler stopped")
    
    def get_next_runs(self):
        """Get information about next scheduled runs"""
        jobs = self.scheduler.get_jobs()
        next_runs = []
        
        for job in jobs:
            next_run = job.next_run_time
            if next_run:
                next_runs.append({
                    'name': job.name,
                    'next_run': next_run.strftime('%Y-%m-%d %H:%M:%S %Z')
                })
        
        return next_runs 