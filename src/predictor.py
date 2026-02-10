"""
AI Predictor - Predicts future load and provides confidence scores
"""
import numpy as np
from typing import Dict, List, Tuple
from sklearn.linear_model import LinearRegression
from dataclasses import dataclass


@dataclass
class Prediction:
    predicted_cpu: float
    predicted_rps: float
    confidence: float
    trend: str  # 'increasing', 'decreasing', 'stable'
    recommendation: str  # 'scale_up', 'scale_down', 'maintain'
    

class LoadPredictor:
    """AI-based load predictor using time series analysis"""
    
    def __init__(self, window_size: int = 10):
        self.window_size = window_size
        self.cpu_model = LinearRegression()
        self.rps_model = LinearRegression()
        
    def _prepare_time_series(self, values: List[float]) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare time series data for prediction"""
        if len(values) < 3:
            return None, None
            
        X = np.array(range(len(values))).reshape(-1, 1)
        y = np.array(values)
        return X, y
    
    def _calculate_confidence(self, values: List[float], prediction: float) -> float:
        """Calculate prediction confidence based on variance and trend stability"""
        if len(values) < 3:
            return 0.5
        
        # Calculate variance (lower variance = higher confidence)
        variance = np.var(values)
        variance_score = max(0, 1 - (variance / 1000))
        
        # Calculate trend consistency
        diffs = np.diff(values)
        trend_changes = sum(1 for i in range(len(diffs)-1) 
                          if diffs[i] * diffs[i+1] < 0)
        consistency_score = max(0, 1 - (trend_changes / len(diffs)))
        
        # Data recency factor (more recent data = higher confidence)
        recency_score = min(1.0, len(values) / self.window_size)
        
        # Combined confidence score
        confidence = (variance_score * 0.4 + 
                     consistency_score * 0.4 + 
                     recency_score * 0.2)
        
        return round(min(0.95, max(0.5, confidence)), 2)
    
    def _determine_trend(self, values: List[float]) -> str:
        """Determine if trend is increasing, decreasing, or stable"""
        if len(values) < 3:
            return 'stable'
        
        # Calculate moving average slope
        recent = values[-5:] if len(values) >= 5 else values
        slope = (recent[-1] - recent[0]) / len(recent)
        
        if slope > 5:
            return 'increasing'
        elif slope < -5:
            return 'decreasing'
        else:
            return 'stable'
    
    def predict(self, metrics: List[Dict], current_instances: int) -> Prediction:
        """Predict future load and provide scaling recommendation"""
        if not metrics or len(metrics) < 2:
            # Not enough data - maintain current state
            return Prediction(
                predicted_cpu=50.0,
                predicted_rps=100.0,
                confidence=0.5,
                trend='stable',
                recommendation='maintain'
            )
        
        # Extract time series data
        cpu_values = [m['cpu_usage'] for m in metrics]
        rps_values = [m['requests_per_second'] for m in metrics]
        
        # Prepare data
        X_cpu, y_cpu = self._prepare_time_series(cpu_values)
        X_rps, y_rps = self._prepare_time_series(rps_values)
        
        if X_cpu is None:
            return Prediction(
                predicted_cpu=50.0,
                predicted_rps=100.0,
                confidence=0.5,
                trend='stable',
                recommendation='maintain'
            )
        
        # Train models
        self.cpu_model.fit(X_cpu, y_cpu)
        self.rps_model.fit(X_rps, y_rps)
        
        # Predict next value
        next_point = np.array([[len(cpu_values)]])
        predicted_cpu = float(self.cpu_model.predict(next_point)[0])
        predicted_rps = float(self.rps_model.predict(next_point)[0])
        
        # Calculate confidence
        confidence = self._calculate_confidence(cpu_values, predicted_cpu)
        
        # Determine trend
        trend = self._determine_trend(cpu_values)
        
        # Generate recommendation
        recommendation = self._generate_recommendation(
            predicted_cpu, trend, confidence, current_instances
        )
        
        return Prediction(
            predicted_cpu=round(predicted_cpu, 2),
            predicted_rps=round(predicted_rps, 2),
            confidence=confidence,
            trend=trend,
            recommendation=recommendation
        )
    
    def _generate_recommendation(
        self, 
        predicted_cpu: float, 
        trend: str, 
        confidence: float,
        current_instances: int
    ) -> str:
        """Generate scaling recommendation based on predictions"""
        # Thresholds
        SCALE_UP_THRESHOLD = 75.0
        SCALE_DOWN_THRESHOLD = 30.0
        MIN_CONFIDENCE = 0.65
        MAX_INSTANCES = 10
        MIN_INSTANCES = 1
        
        # Only act on high-confidence predictions
        if confidence < MIN_CONFIDENCE:
            return 'maintain'
        
        # Scale up conditions
        if predicted_cpu > SCALE_UP_THRESHOLD and trend == 'increasing':
            if current_instances < MAX_INSTANCES:
                return 'scale_up'
            else:
                return 'maintain'  # Already at max
        
        # Scale down conditions
        if predicted_cpu < SCALE_DOWN_THRESHOLD and trend == 'decreasing':
            if current_instances > MIN_INSTANCES:
                return 'scale_down'
            else:
                return 'maintain'  # Already at min
        
        return 'maintain'
    
    def analyze_pattern(self, metrics: List[Dict]) -> Dict:
        """Analyze traffic patterns and provide insights"""
        if len(metrics) < 5:
            return {
                'pattern': 'insufficient_data',
                'insights': 'Need more data points for pattern analysis'
            }
        
        cpu_values = [m['cpu_usage'] for m in metrics]
        rps_values = [m['requests_per_second'] for m in metrics]
        
        avg_cpu = np.mean(cpu_values)
        avg_rps = np.mean(rps_values)
        cpu_volatility = np.std(cpu_values)
        
        insights = []
        
        if cpu_volatility > 20:
            insights.append('High load volatility detected')
        
        if avg_cpu > 70:
            insights.append('Sustained high CPU usage')
        elif avg_cpu < 30:
            insights.append('Low resource utilization - consider scaling down')
        
        return {
            'avg_cpu': round(avg_cpu, 2),
            'avg_rps': round(avg_rps, 2),
            'cpu_volatility': round(cpu_volatility, 2),
            'insights': insights
        }
