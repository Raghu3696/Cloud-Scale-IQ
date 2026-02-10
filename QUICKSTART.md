# 🚀 Quick Start Guide

Get up and running with AI Auto-Scaler in 2 minutes!

## Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

## Step 2: Run the Demo
```bash
python demo.py
```

This will show you:
- ✅ Real-time metric collection
- ✅ AI predictions with confidence scores
- ✅ Automatic scaling decisions
- ✅ Load spike simulation

## Step 3: Try the CLI

### Start the API Server
```bash
python autoscaler.py serve
```

### In Another Terminal - Use Commands
```bash
# Get current metrics
python autoscaler.py metrics

# Get AI prediction
python autoscaler.py predict

# Trigger a scaling decision
python autoscaler.py scale

# View recent decisions
python autoscaler.py decisions

# View statistics
python autoscaler.py stats
```

## Step 4: Test Load Spike Response

```bash
# Terminal 1: Start API
python autoscaler.py serve

# Terminal 2: Inject spike
python autoscaler.py spike --duration 10

# Terminal 3: Watch predictions
watch -n 2 'python autoscaler.py predict'
```

## Alternative: Standalone Mode

Run without API server:
```bash
python autoscaler.py monitor --interval 5
```

## API Examples

```bash
# Get prediction
curl http://localhost:8000/predict

# Trigger scaling
curl -X POST http://localhost:8000/scale

# View decisions
curl http://localhost:8000/decisions

# Get statistics
curl http://localhost:8000/stats
```

## What You'll See

### Scaling Decision Example:
```
📈 [2024-02-10T14:23:45] SCALE_UP
  Instances: 2 → 3
  Reason: High predicted CPU (78.5%), trend: increasing
  Predicted CPU: 78.5% | Trend: increasing | Confidence: 87%
```

### API Response Example:
```json
{
  "decision": {
    "action": "scale_up",
    "from_instances": 2,
    "to_instances": 3,
    "confidence": 0.87,
    "predicted_cpu": 78.5
  }
}
```

## Next Steps

- 📖 Read the full [README.md](README.md) for detailed documentation
- 🔧 Edit `config/config.yaml` to customize behavior
- 📊 Check `logs/scaling_decisions.log` for decision history
- 🌐 Visit http://localhost:8000/docs for API documentation

## Need Help?

All commands support `--help`:
```bash
python autoscaler.py --help
python autoscaler.py serve --help
python autoscaler.py monitor --help
```
