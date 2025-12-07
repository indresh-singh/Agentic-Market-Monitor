# Agentic Market Monitor

An intelligent, autonomous stock market announcement monitoring system built with LangGraph and LangChain.

## Overview

This system uses multiple AI agents working together to:
- 🔍 Scrape corporate announcements from NSE
- 🏷️ Classify events by type and importance
- 📊 Extract financial metrics from earnings reports
- ⚠️ Analyze portfolio impact and risk
- 📈 Monitor market reactions
- 🔔 Generate intelligent alerts
- 📧 Send personalized notifications

## Key Features

### Agentic Architecture
- **Autonomous Decision-Making**: Agents decide what information to fetch and which tasks to execute
- **Multi-Step Processing**: Complex workflows broken down into specialized agent tasks
- **Real-time Adaptation**: Adjusts analysis based on market reactions and portfolio impact
- **Task Decomposition**: Automatically breaks down announcements into actionable subtasks

### Agent Workflow

```
Scraper Agent → Classifier Agent → Earnings Agent (conditional)
                                          ↓
Communication Agent ← Alert Agent ← Market Reaction Agent ← Risk Agent
```

1. **Scraper Agent**: Fetches latest announcements from NSE
2. **Classifier Agent**: Categorizes events and determines importance
3. **Earnings Agent**: Extracts financial metrics (for earnings announcements)
4. **Risk Agent**: Analyzes impact on user portfolios
5. **Market Reaction Agent**: Fetches price data and sentiment
6. **Alert Agent**: Decides notification urgency
7. **Communication Agent**: Sends personalized messages

## Project Structure

```
Agentic-Market-Monitor/
├── src/
│   ├── agents/              # AI agent implementations
│   │   ├── scraper_agent.py
│   │   ├── classifier_agent.py
│   │   ├── earnings_agent.py
│   │   ├── risk_agent.py
│   │   ├── market_reaction_agent.py
│   │   ├── alert_agent.py
│   │   └── communication_agent.py
│   ├── graph/               # LangGraph workflow
│   │   └── workflow.py
│   ├── models/              # Data models
│   │   ├── state.py
│   │   ├── announcement.py
│   │   ├── metrics.py
│   │   └── portfolio.py
│   ├── tools/               # Utility tools
│   │   ├── nse_scraper.py
│   │   ├── price_fetcher.py
│   │   ├── portfolio_checker.py
│   │   └── email_sender.py
│   ├── config/              # Configuration
│   │   └── settings.py
│   ├── scheduler/           # Periodic execution
│   │   └── runner.py
│   ├── monitoring/          # Dashboard and stats
│   │   └── dashboard.py
│   ├── utils/               # Helpers
│   │   └── logger.py
│   └── main.py             # Entry point
├── requirements.txt
├── .env.example
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/Agentic-Market-Monitor.git
cd Agentic-Market-Monitor
```

### 2. Create virtual environment

**Windows:**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux/Mac:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment

```bash
cp .env.example .env
# Edit .env with your API keys
```

Required:
- `OPENAI_API_KEY`: Your OpenAI API key

Optional (based on features you want):
- `BREVO_API_KEY`: For email notifications
- `ALPHA_VANTAGE_API_KEY`: For stock price data
- `TWILIO_*`: For SMS notifications

## Usage

### Run Once

```bash
python src/main.py
```

### Run Continuous Monitoring

```python
# Edit src/main.py and uncomment:
await run_continuous_monitoring(interval_minutes=5)
```

Then run:
```bash
python src/main.py
```

### Run Scheduler

```bash
python src/scheduler/runner.py
```

### View Dashboard

```bash
python src/monitoring/dashboard.py
```

## Configuration

Edit `.env` file:

```env
# Required
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini

# Email (choose one)
BREVO_API_KEY=xkeysib-...
# OR
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...

# Monitoring
MONITORING_INTERVAL_MINUTES=5
LOG_LEVEL=INFO
```

## How It Works

### Example Flow

A corporate announcement for RELIANCE drops:

1. **Scraper Agent** fetches: "Reliance Q4 Results: Revenue up 7.2% YoY, Profit down 4%"

2. **Classifier Agent** categorizes:
   - Type: `quarterly_results`
   - Importance: `high`

3. **Earnings Agent** extracts:
   - Revenue: ₹2,35,000 cr (+7.2% YoY)
   - Net Profit: ₹18,500 cr (-4% YoY)
   - Status: Mixed results

4. **Risk Agent** checks:
   - User holds 50 shares at ₹2,350 avg
   - Impact: Medium (profit miss but revenue beat)

5. **Market Reaction Agent** fetches:
   - Price: -2.3% (market reacting negatively)
   - Volume: +45% (high activity)

6. **Alert Agent** decides:
   - Urgency: High (negative reaction + user holds stock)
   - Channels: Email + Push

7. **Communication Agent** sends:
   - Personalized email with analysis
   - Recommended action: Monitor closely

### Autonomous Features

Unlike traditional systems, this agentic approach:

✅ **Decides what data to fetch** based on announcement type
✅ **Determines which analysis to run** dynamically
✅ **Adjusts alert urgency** based on market reaction
✅ **Personalizes notifications** per user's holdings
✅ **Continues monitoring** after initial announcement

## Extending the System

### Add a New Agent

1. Create `src/agents/your_agent.py`
2. Implement agent function
3. Add to `src/graph/workflow.py`
4. Update routing logic

### Add a New Data Source

1. Create tool in `src/tools/`
2. Call from appropriate agent
3. Update state schema if needed

### Add Database Persistence

1. Uncomment SQLAlchemy in `requirements.txt`
2. Create `src/database/` module
3. Define models and migrations
4. Update agents to use database

## Roadmap

- [ ] Implement actual NSE scraping
- [ ] Add database persistence
- [ ] Create web dashboard
- [ ] Add watchlist functionality
- [ ] Implement SMS/Push notifications
- [ ] Add backtesting capabilities
- [ ] Multi-language support
- [ ] Advanced risk analytics
- [ ] Integration with brokers

## Production Considerations

Before deploying:

1. **API Rate Limits**: Implement rate limiting for NSE/stock APIs
2. **Error Handling**: Add retry logic and circuit breakers
3. **Database**: Use PostgreSQL for user data and portfolios
4. **Authentication**: Implement user auth system
5. **Monitoring**: Set up proper logging and alerting
6. **Scalability**: Consider using Celery for task distribution
7. **Security**: Secure API keys, use secrets manager
8. **Testing**: Add comprehensive test suite

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - see LICENSE file for details

## Acknowledgments

- Built with [LangGraph](https://github.com/langchain-ai/langgraph)
- Powered by [LangChain](https://github.com/langchain-ai/langchain)
- Uses OpenAI GPT models

## Support

For issues and questions:
- Open an issue on GitHub
- Email: support@example.com

---

**Note**: This is a template implementation with mock data. Replace mock functions in `src/tools/` with actual API integrations for production use.
