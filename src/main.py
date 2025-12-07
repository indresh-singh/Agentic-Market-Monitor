"""Main entry point for the Agentic Market Monitor."""

import asyncio
from typing import Optional
from datetime import datetime
from src.graph.workflow import create_market_monitor_graph
from src.models.state import GraphState
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


async def process_announcements(graph, initial_state: Optional[GraphState] = None):
    """Process market announcements through the agent workflow."""
    if initial_state is None:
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
    
    logger.info("Starting announcement processing workflow")
    
    try:
        # Execute the graph
        result = await graph.ainvoke(initial_state)
        logger.info(f"Workflow completed. Processed {len(result.get('announcements', []))} announcements")
        return result
    except Exception as e:
        logger.error(f"Error in workflow execution: {e}", exc_info=True)
        raise


async def run_continuous_monitoring(interval_minutes: int = 5):
    """Run the monitoring system continuously at specified intervals."""
    graph = create_market_monitor_graph()
    
    logger.info(f"Starting continuous monitoring with {interval_minutes} minute interval")
    
    while True:
        try:
            await process_announcements(graph)
        except Exception as e:
            logger.error(f"Error in monitoring cycle: {e}")
        
        # Wait for next cycle
        await asyncio.sleep(interval_minutes * 60)


async def main():
    """Main execution function."""
    # For testing, run once
    graph = create_market_monitor_graph()
    result = await process_announcements(graph)
    
    # Uncomment below for continuous monitoring
    # await run_continuous_monitoring(interval_minutes=5)


if __name__ == "__main__":
    asyncio.run(main())
