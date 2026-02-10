# 🚀 AI-Driven Auto-Scaler

An intelligent auto-scaling service that uses machine learning to predict infrastructure load and make autonomous scaling decisions. Built for demonstrating TPM/AI PM capabilities with zero UI fluff—pure backend engineering + AI judgment.

## 🎯 What It Does

- **Collects Metrics**: Simulates cloud infrastructure metrics (CPU, memory, requests/sec, response time)
- **Predicts Load**: Uses time-series ML to forecast future resource usage
- **Auto-Scales**: Makes intelligent scaling decisions with confidence scores
- **Logs Everything**: Tracks all decisions like: `Scaled from 2 → 4 instances (confidence: 87%)`

## ✨ Features

- 🤖 **ML-Based Predictions**: Linear regression with trend analysis
- 📊 **Confidence Scores**: Every decision includes confidence percentage
- 🔄 **Cooldown Logic**: Prevents rapid scaling oscillations
- 📈 **Pattern Analysis**: Detects traffic patterns and volatility
- 🛡️ **Smart Constraints**: Min/max instance limits with safety checks
- 📝 **Comprehensive Logging**: All decisions logged with reasoning
- 🌐 **REST API**: Full API for integration and monitoring
- 💻 **CLI Tool**: Easy command-line interface
- 🧪 **Testing Tools**: Built-in load spike simulator

## 🏗️ Architecture

```
┌─────────────────┐
│ Metrics         │  Simulates cloud metrics
│ Collector       │  (CPU, Memory, RPS, etc.)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ AI Predictor    │  Time-series forecasting
│ (ML Model)      │  + Confidence scoring
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Auto Scaler     │  Decision engine with
│ (Decision Eng.) │  cooldown & constraints
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Scaling Action  │  Logs + Executes
│ & Logging       │  decisions
└─────────────────┘
```

## 📦 Installation

### Prerequisites
- Python 3.8+
- pip

### Setup

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd ai-autoscaler
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Verify installation**
```bash
python autoscaler.py --help
```

## 🚀 Quick Start

### Option 1: API Server Mode (Recommended)

**Terminal 1 - Start API Server:**
```bash
python autoscaler.py serve
```

**Terminal 2 - Use CLI Commands:**
```bash
# View current metrics
python autoscaler.py metrics

# Get load prediction
python autoscaler.py predict

# Trigger scaling decision
python autoscaler.py scale

# View recent decisions
python autoscaler.py decisions

# View statistics
python autoscaler.py stats
```

### Option 2: Standalone Monitor Mode

Run continuous auto-scaling without API:
```bash
python autoscaler.py monitor --interval 10
```

## 📖 CLI Commands

| Command | Description | Example |
|---------|-------------|---------|
| `serve` | Start REST API server | `python autoscaler.py serve` |
| `monitor` | Run standalone auto-scaler | `python autoscaler.py monitor --interval 5` |
| `metrics` | View current metrics | `python autoscaler.py metrics` |
| `predict` | Get load prediction | `python autoscaler.py predict` |
| `scale` | Trigger scaling decision | `python autoscaler.py scale --force` |
| `decisions` | View scaling history | `python autoscaler.py decisions --count 20` |
| `stats` | View statistics | `python autoscaler.py stats` |
| `spike` | Simulate load spike | `python autoscaler.py spike --duration 5` |

## 🌐 REST API Endpoints

### Core Endpoints

**GET /health** - Health check
```bash
curl http://localhost:8000/health
```

**GET /metrics/current** - Current metric snapshot
```bash
curl http://localhost:8000/metrics/current
```

**GET /predict** - Load prediction + recommendation
```bash
curl http://localhost:8000/predict
```

**POST /scale** - Trigger scaling decision
```bash
curl -X POST http://localhost:8000/scale \
  -H "Content-Type: application/json" \
  -d '{"force": false}'
```

**GET /decisions** - Recent scaling decisions
```bash
curl http://localhost:8000/decisions?count=10
```

**GET /stats** - Statistics and insights
```bash
curl http://localhost:8000/stats
```

### Configuration Endpoints

**POST /config/constraints** - Update scaling limits
```bash
curl -X POST http://localhost:8000/config/constraints \
  -H "Content-Type: application/json" \
  -d '{"min_instances": 2, "max_instances": 8}'
```

### Testing Endpoints

**POST /simulate/spike** - Inject load spike
```bash
curl -X POST http://localhost:8000/simulate/spike \
  -H "Content-Type: application/json" \
  -d '{"duration": 5}'
```

**POST /simulate/reset** - Reset to normal load
```bash
curl -X POST http://localhost:8000/simulate/reset
```

## 📊 Example Output

### Scaling Decision Log
```
📈 [2024-02-10T14:23:45] SCALE_UP
  Instances: 2 → 3
  Reason: High predicted CPU (78.5%), trend: increasing
  Predicted CPU: 78.5% | Trend: increasing | Confidence: 87%

✅ [2024-02-10T14:24:55] MAINTAIN
  Instances: 3 → 3
  Reason: Cooldown active (45s / 60s)
  Predicted CPU: 76.2% | Trend: stable | Confidence: 82%

📉 [2024-02-10T14:30:15] SCALE_DOWN
  Instances: 3 → 2
  Reason: Low predicted CPU (28.3%), trend: decreasing
  Predicted CPU: 28.3% | Trend: decreasing | Confidence: 91%
```

### API Response Example
```json
{
  "decision": {
    "timestamp": "2024-02-10T14:23:45.123456",
    "action": "scale_up",
    "from_instances": 2,
    "to_instances": 3,
    "reason": "High predicted CPU (78.5%), trend: increasing",
    "predicted_cpu": 78.5,
    "confidence": 0.87,
    "trend": "increasing"
  },
  "executed": true
}
```

## 🧪 Testing & Demonstration

### Test Scenario 1: Load Spike Response
```bash
# Terminal 1: Start API
python autoscaler.py serve

# Terminal 2: Monitor predictions
watch -n 2 'python autoscaler.py predict'

# Terminal 3: Inject load spike
python autoscaler.py spike --duration 10

# Watch the auto-scaler respond to increased load
```

### Test Scenario 2: Continuous Monitoring
```bash
# Run auto-scaler in monitor mode
python autoscaler.py monitor --interval 5 --max-iterations 20

# Observe scaling decisions in real-time
```

### Test Scenario 3: API Integration
```bash
# Start server
python autoscaler.py serve

# In another terminal, run test script:
curl http://localhost:8000/predict && \
curl -X POST http://localhost:8000/scale && \
curl http://localhost:8000/decisions
```

## ⚙️ Configuration

Edit `config/config.yaml` to customize:

```yaml
scaling:
  min_instances: 1
  max_instances: 10
  cooldown_seconds: 60

thresholds:
  scale_up_cpu: 75.0
  scale_down_cpu: 30.0
  min_confidence: 0.65
```

## 📁 Project Structure

```
ai-autoscaler/
├── src/
│   ├── __init__.py           # Package initialization
│   ├── metrics_collector.py  # Metric simulation
│   ├── predictor.py          # ML prediction engine
│   ├── scaler.py             # Scaling decision logic
│   ├── api.py                # FastAPI REST API
│   └── cli.py                # Click CLI tool
├── config/
│   └── config.yaml           # Configuration
├── logs/
│   └── scaling_decisions.log # Decision logs
├── requirements.txt          # Python dependencies
├── autoscaler.py            # Main entry point
└── README.md                # This file
```

## 🔧 How It Works

### 1. Metrics Collection
Simulates realistic cloud metrics with:
- Time-of-day patterns (higher load during business hours)
- Instance-based scaling (load distributes across instances)
- Random variance for realism

### 2. AI Prediction
- Uses **Linear Regression** on time-series data
- Analyzes last 10 metrics to predict next CPU/RPS
- Calculates **confidence score** based on:
  - Data variance (stable = higher confidence)
  - Trend consistency
  - Data recency

### 3. Scaling Decisions
Decision logic:
- **Scale Up**: CPU > 75% AND trend increasing AND confidence > 65%
- **Scale Down**: CPU < 30% AND trend decreasing AND confidence > 65%
- **Maintain**: Otherwise or during cooldown period

### 4. Safety Features
- Cooldown period (60s default) prevents oscillation
- Min/max instance constraints
- Confidence threshold requirement
- Comprehensive logging

## 🎓 Why This Project?

Perfect for **Technical Product Managers** and **AI Product Managers** because:

1. **No UI Fluff**: Pure backend engineering focus
2. **ML Integration**: Real AI decision-making with explainability
3. **Production Patterns**: Cooldowns, constraints, logging
4. **Measurable Impact**: Clear metrics and confidence scores
5. **API-First**: Integration-ready design
6. **Well-Documented**: Clear decisions and reasoning

## 🚀 Future Enhancements

- [ ] Multiple cloud provider integrations (AWS, GCP, Azure)
- [ ] Advanced ML models (LSTM, Prophet)
- [ ] Cost optimization logic
- [ ] Slack/PagerDuty alerting
- [ ] Grafana dashboard integration
- [ ] Historical data persistence (PostgreSQL)
- [ ] Multi-region support
- [ ] A/B testing framework for scaling algorithms

## 📝 License

MIT License - feel free to use for your portfolio!

## 🤝 Contributing

This is a portfolio/demonstration project, but suggestions welcome!

## 📧 Contact

Add your contact information here for GitHub profile.

---

**Built with:** Python, FastAPI, scikit-learn, Click  
**Purpose:** TPM/AI PM Portfolio Project  
**Status:** Production-Ready Demo
