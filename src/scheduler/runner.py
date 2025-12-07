"""Scheduler for periodic execution of the monitoring workflow."""

import asyncio
import schedule
import time
from datetime import datetime
from typing import Optional
from src.graph.workflow import create_market_monitor_graph
from src.models.state import GraphState
from src.utils.logger import setup_logger
from src.config import settings

logger = setup_logger(__name__)


class MonitorScheduler:
    """Scheduler for running the market monitoring workflow periodically."""
    
    def __init__(self, interval_minutes: int = 5):
        """
        Initialize the scheduler.
        
        Args:
            interval_minutes: How often to run the monitoring workflow
        """
        self.interval_minutes = interval_minutes
        self.graph = create_market_monitor_graph()
        self.is_running = False
        self.last_run: Optional[datetime] = None
        self.run_count = 0
        
    async def run_once(self):
        """Execute the monitoring workflow once."""
        logger.info(f"Starting scheduled run #{self.run_count + 1}")
        
        try:
            initial_state = GraphState(
                timestamp=datetime.now(),
                messages=[],
                announcements=[],
                classified_events=[],
                extracted_metrics={},
                portfolio_impact=[],
                market_data={},
                alerts=[],
                notifications=[],
                next_step="scraper"
            )
            
            result = await self.graph.ainvoke(initial_state)
            
            self.last_run = datetime.now()
            self.run_count += 1
            
            # Log summary
            announcements = len(result.get("announcements", []))
            alerts = len(result.get("alerts", []))
            notifications = len(result.get("notifications", []))
            
            logger.info(f"Completed run #{self.run_count}: "
                       f"{announcements} announcements, {alerts} alerts, {notifications} notifications sent")
            
        except Exception as e:
            logger.error(f"Error in scheduled run: {e}", exc_info=True)
    
    def start_async_scheduler(self):
        """Start the async scheduler."""
        logger.info(f"Starting async scheduler with {self.interval_minutes} minute interval")
        self.is_running = True
        
        async def run_loop():
            while self.is_running:
                await self.run_once()
                await asyncio.sleep(self.interval_minutes * 60)
        
        asyncio.run(run_loop())
    
    def start_schedule_library(self):
        """
        Start scheduler using the schedule library.
        
        This is simpler but runs in blocking mode.
        """
        logger.info(f"Starting scheduler with {self.interval_minutes} minute interval")
        
        # Schedule the job
        schedule.every(self.interval_minutes).minutes.do(
            lambda: asyncio.run(self.run_once())
        )
        
        self.is_running = True
        
        # Run scheduler loop
        while self.is_running:
            schedule.run_pending()
            time.sleep(1)
    
    def stop(self):
        """Stop the scheduler."""
        logger.info("Stopping scheduler")
        self.is_running = False


def run_scheduler(interval_minutes: Optional[int] = None):
    """
    Run the monitoring scheduler.
    
    Args:
        interval_minutes: Override default interval from settings
    """
    interval = interval_minutes or settings.monitoring_interval_minutes
    
    scheduler = MonitorScheduler(interval_minutes=interval)
    
    try:
        scheduler.start_async_scheduler()
    except KeyboardInterrupt:
        logger.info("Scheduler stopped by user")
        scheduler.stop()


if __name__ == "__main__":
    # Run scheduler when executed directly
    run_scheduler()
