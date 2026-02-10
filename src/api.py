"""
REST API - Provides HTTP endpoints for the auto-scaler
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict
from datetime import datetime

from .metrics_collector import MetricsCollector
from .predictor import LoadPredictor
from .scaler import AutoScaler


# Global state (in production, use dependency injection)
metrics_collector = MetricsCollector(current_instances=2)
predictor = LoadPredictor()
scaler = AutoScaler()

app = FastAPI(
    title="AI Auto-Scaler API",
    description="Intelligent auto-scaling service with ML-based predictions",
    version="1.0.0"
)


class ScalingRequest(BaseModel):
    force: Optional[bool] = False


class ConstraintsUpdate(BaseModel):
    min_instances: Optional[int] = None
    max_instances: Optional[int] = None


class LoadSpike(BaseModel):
    duration: Optional[int] = 5


@app.get("/")
def root():
    """API information"""
    return {
        "service": "AI Auto-Scaler",
        "version": "1.0.0",
        "status": "running",
        "current_instances": metrics_collector.current_instances,
        "endpoints": {
            "metrics": "/metrics/current",
            "predict": "/predict",
            "scale": "/scale",
            "decisions": "/decisions",
            "stats": "/stats"
        }
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }


@app.get("/metrics/current")
def get_current_metric():
    """Get current metric snapshot"""
    metric = metrics_collector.collect_metric()
    return {
        "metric": metric.__dict__,
        "timestamp": datetime.now().isoformat()
    }


@app.get("/metrics/history")
def get_metrics_history(count: int = 10):
    """Get recent metrics history"""
    return {
        "metrics": metrics_collector.get_recent_metrics(count),
        "count": len(metrics_collector.history),
        "requested": count
    }


@app.get("/predict")
def predict_load():
    """Predict future load and get recommendation"""
    # Collect fresh metrics
    current_metric = metrics_collector.collect_metric()
    recent_metrics = metrics_collector.get_recent_metrics(10)
    
    # Make prediction
    prediction = predictor.predict(
        recent_metrics,
        metrics_collector.current_instances
    )
    
    return {
        "prediction": {
            "predicted_cpu": prediction.predicted_cpu,
            "predicted_rps": prediction.predicted_rps,
            "confidence": prediction.confidence,
            "trend": prediction.trend,
            "recommendation": prediction.recommendation
        },
        "current_metric": current_metric.__dict__,
        "timestamp": datetime.now().isoformat()
    }


@app.post("/scale")
def trigger_scaling(request: ScalingRequest = ScalingRequest()):
    """Trigger scaling decision based on current metrics"""
    # Collect metrics and predict
    current_metric = metrics_collector.collect_metric()
    recent_metrics = metrics_collector.get_recent_metrics(10)
    
    prediction = predictor.predict(
        recent_metrics,
        metrics_collector.current_instances
    )
    
    # Make scaling decision
    decision = scaler.make_decision(
        metrics_collector.current_instances,
        prediction.__dict__,
        force=request.force
    )
    
    # Execute scaling if needed
    if decision.action in ['scale_up', 'scale_down']:
        metrics_collector.set_instance_count(decision.to_instances)
    
    return {
        "decision": decision.__dict__,
        "executed": decision.action in ['scale_up', 'scale_down'],
        "timestamp": datetime.now().isoformat()
    }


@app.get("/decisions")
def get_decisions(count: int = 10):
    """Get recent scaling decisions"""
    return {
        "decisions": scaler.get_recent_decisions(count),
        "total": len(scaler.decision_history)
    }


@app.get("/stats")
def get_statistics():
    """Get scaling statistics and insights"""
    recent_metrics = metrics_collector.get_recent_metrics(20)
    pattern_analysis = predictor.analyze_pattern(recent_metrics)
    scaling_stats = scaler.get_statistics()
    
    return {
        "scaling_stats": scaling_stats,
        "pattern_analysis": pattern_analysis,
        "current_state": {
            "instances": metrics_collector.current_instances,
            "constraints": {
                "min": scaler.min_instances,
                "max": scaler.max_instances
            }
        },
        "timestamp": datetime.now().isoformat()
    }


@app.post("/config/constraints")
def update_constraints(constraints: ConstraintsUpdate):
    """Update scaling constraints"""
    scaler.set_constraints(
        min_instances=constraints.min_instances,
        max_instances=constraints.max_instances
    )
    
    return {
        "updated": True,
        "constraints": {
            "min_instances": scaler.min_instances,
            "max_instances": scaler.max_instances
        }
    }


@app.post("/simulate/spike")
def simulate_spike(spike: LoadSpike = LoadSpike()):
    """Simulate a load spike for testing"""
    metrics_collector.inject_spike(spike.duration)
    
    return {
        "spike_injected": True,
        "duration": spike.duration,
        "message": "Load spike injected. Monitor /predict for scaling recommendations."
    }


@app.post("/simulate/reset")
def reset_load():
    """Reset simulated load to normal"""
    metrics_collector.reset_load()
    
    return {
        "load_reset": True,
        "message": "Load reset to normal levels"
    }


@app.get("/analyze")
def analyze_current_state():
    """Comprehensive analysis of current state"""
    current_metric = metrics_collector.collect_metric()
    recent_metrics = metrics_collector.get_recent_metrics(15)
    
    prediction = predictor.predict(
        recent_metrics,
        metrics_collector.current_instances
    )
    
    pattern = predictor.analyze_pattern(recent_metrics)
    
    return {
        "current_metric": current_metric.__dict__,
        "prediction": prediction.__dict__,
        "pattern_analysis": pattern,
        "instance_count": metrics_collector.current_instances,
        "timestamp": datetime.now().isoformat()
    }
