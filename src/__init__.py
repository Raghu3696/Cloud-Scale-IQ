"""
AI-Driven Auto-Scaler
An intelligent auto-scaling service with ML-based load prediction
"""

__version__ = "1.0.0"
__author__ = "AI Auto-Scaler Team"

from .metrics_collector import MetricsCollector
from .predictor import LoadPredictor
from .scaler import AutoScaler

__all__ = [
    'MetricsCollector',
    'LoadPredictor',
    'AutoScaler'
]
