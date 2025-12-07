"""Portfolio checker - manages user portfolios and holdings."""

from typing import Dict, List, Optional, Any
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


def get_user_portfolios() -> Dict[str, List[Dict[str, Any]]]:
    """
    Get all user portfolios.
    
    In production, this would:
    - Query database for all active users
    - Fetch their current holdings
    - Calculate current values and P&L
    - Handle multiple portfolios per user
    
    Returns:
        Dictionary mapping user_id to list of holdings
    """
    
    logger.info("Fetching user portfolios")
    
    # TODO: Replace with actual database query
    # Example with SQLAlchemy:
    # from src.database import get_db
    # db = get_db()
    # users = db.query(User).filter(User.is_active == True).all()
    # portfolios = {}
    # for user in users:
    #     holdings = db.query(Holding).filter(Holding.user_id == user.id).all()
    #     portfolios[user.id] = [h.to_dict() for h in holdings]
    
    # Mock data for testing
    portfolios = _get_mock_portfolios()
    
    return portfolios


def check_holding(holdings: List[Dict[str, Any]], symbol: str) -> Optional[Dict[str, Any]]:
    """
    Check if a symbol exists in the holdings list.
    
    Args:
        holdings: List of holdings for a user
        symbol: Stock symbol to check
        
    Returns:
        Holding dictionary if found, None otherwise
    """
    
    for holding in holdings:
        if holding.get("symbol") == symbol:
            return holding
    
    return None


def get_user_watchlist(user_id: str) -> List[str]:
    """
    Get symbols in user's watchlist.
    
    Args:
        user_id: User identifier
        
    Returns:
        List of stock symbols
    """
    
    # TODO: Implement watchlist functionality
    # This allows users to track stocks they don't own
    
    return []


def update_holding_value(holding: Dict[str, Any], current_price: float) -> Dict[str, Any]:
    """
    Update holding with current market value and P&L.
    
    Args:
        holding: Holding dictionary
        current_price: Current market price
        
    Returns:
        Updated holding with current values
    """
    
    quantity = holding.get("quantity", 0)
    avg_price = holding.get("average_price", 0)
    
    current_value = quantity * current_price
    invested_value = quantity * avg_price
    unrealized_pnl = current_value - invested_value
    unrealized_pnl_pct = (unrealized_pnl / invested_value * 100) if invested_value > 0 else 0
    
    return {
        **holding,
        "current_price": current_price,
        "current_value": round(current_value, 2),
        "invested_value": round(invested_value, 2),
        "unrealized_pnl": round(unrealized_pnl, 2),
        "unrealized_pnl_pct": round(unrealized_pnl_pct, 2)
    }


def _get_mock_portfolios() -> Dict[str, List[Dict[str, Any]]]:
    """Generate mock portfolio data for testing."""
    
    return {
        "user_001": [
            {
                "symbol": "RELIANCE",
                "company_name": "Reliance Industries Limited",
                "quantity": 50,
                "average_price": 2350.00,
                "current_value": 122537.50,
                "unrealized_pnl": 5037.50,
                "unrealized_pnl_pct": 4.28
            },
            {
                "symbol": "TCS",
                "company_name": "Tata Consultancy Services",
                "quantity": 25,
                "average_price": 3500.00,
                "current_value": 90512.50,
                "unrealized_pnl": 3012.50,
                "unrealized_pnl_pct": 3.44
            }
        ],
        "user_002": [
            {
                "symbol": "INFY",
                "company_name": "Infosys Limited",
                "quantity": 100,
                "average_price": 1520.00,
                "current_value": 158020.00,
                "unrealized_pnl": 6020.00,
                "unrealized_pnl_pct": 3.96
            },
            {
                "symbol": "RELIANCE",
                "company_name": "Reliance Industries Limited",
                "quantity": 20,
                "average_price": 2400.00,
                "current_value": 49015.00,
                "unrealized_pnl": 1015.00,
                "unrealized_pnl_pct": 2.11
            }
        ],
        "user_003": [
            {
                "symbol": "HDFCBANK",
                "company_name": "HDFC Bank Limited",
                "quantity": 75,
                "average_price": 1600.00,
                "current_value": 123772.50,
                "unrealized_pnl": 3772.50,
                "unrealized_pnl_pct": 3.14
            }
        ]
    }
