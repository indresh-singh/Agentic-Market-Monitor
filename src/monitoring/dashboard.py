"""Simple monitoring dashboard to view system status."""

from datetime import datetime
from typing import Dict, Any, List
from pathlib import Path
import json


class MonitoringDashboard:
    """Simple dashboard for monitoring the system."""
    
    def __init__(self, stats_file: str = "logs/stats.json"):
        """Initialize dashboard with stats file location."""
        self.stats_file = Path(stats_file)
        self.stats_file.parent.mkdir(exist_ok=True)
        
    def record_run(self, stats: Dict[str, Any]):
        """
        Record statistics from a monitoring run.
        
        Args:
            stats: Dictionary with run statistics
        """
        stats["timestamp"] = datetime.now().isoformat()
        
        # Load existing stats
        all_stats = self._load_stats()
        all_stats.append(stats)
        
        # Keep only last 100 runs
        if len(all_stats) > 100:
            all_stats = all_stats[-100:]
        
        # Save
        self._save_stats(all_stats)
    
    def get_summary(self) -> Dict[str, Any]:
        """Get summary statistics."""
        stats = self._load_stats()
        
        if not stats:
            return {
                "total_runs": 0,
                "last_run": None,
                "total_announcements": 0,
                "total_alerts": 0,
                "total_notifications": 0
            }
        
        return {
            "total_runs": len(stats),
            "last_run": stats[-1].get("timestamp"),
            "total_announcements": sum(s.get("announcements", 0) for s in stats),
            "total_alerts": sum(s.get("alerts", 0) for s in stats),
            "total_notifications": sum(s.get("notifications", 0) for s in stats),
            "avg_announcements_per_run": sum(s.get("announcements", 0) for s in stats) / len(stats),
            "recent_runs": stats[-10:]  # Last 10 runs
        }
    
    def _load_stats(self) -> List[Dict[str, Any]]:
        """Load statistics from file."""
        if not self.stats_file.exists():
            return []
        
        try:
            with open(self.stats_file, 'r') as f:
                return json.load(f)
        except Exception:
            return []
    
    def _save_stats(self, stats: List[Dict[str, Any]]):
        """Save statistics to file."""
        with open(self.stats_file, 'w') as f:
            json.dump(stats, f, indent=2)
    
    def print_dashboard(self):
        """Print dashboard to console."""
        summary = self.get_summary()
        
        print("\n" + "="*60)
        print("MARKET MONITOR DASHBOARD")
        print("="*60)
        print(f"Total Runs: {summary['total_runs']}")
        print(f"Last Run: {summary['last_run']}")
        print(f"Total Announcements: {summary['total_announcements']}")
        print(f"Total Alerts: {summary['total_alerts']}")
        print(f"Total Notifications: {summary['total_notifications']}")
        print(f"Avg Announcements/Run: {summary.get('avg_announcements_per_run', 0):.2f}")
        print("="*60)
        
        print("\nRecent Runs:")
        for run in summary.get("recent_runs", [])[-5:]:
            print(f"  {run.get('timestamp')}: "
                  f"{run.get('announcements', 0)} announcements, "
                  f"{run.get('alerts', 0)} alerts")
        print()


# Global dashboard instance
dashboard = MonitoringDashboard()


if __name__ == "__main__":
    # Display dashboard
    dashboard.print_dashboard()
