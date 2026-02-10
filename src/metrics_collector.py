"""
Metrics Collector - Simulates cloud infrastructure metrics
"""
import random
import time
from datetime import datetime
from typing import Dict, List
from dataclasses import dataclass, asdict
import json


@dataclass
class Metric:
    timestamp: str
    cpu_usage: float
    memory_usage: float
    requests_per_second: float
    response_time_ms: float
    current_instances: int


class MetricsCollector:
    """Simulates cloud metrics with realistic patterns"""
    
    def __init__(self, current_instances: int = 2):
        self.current_instances = current_instances
        self.history: List[Metric] = []
        self.base_load = 50.0  # Base CPU load percentage
        self.time_of_day_factor = 1.0
        
    def simulate_time_pattern(self) -> float:
        """Simulate daily traffic patterns (higher during business hours)"""
        hour = datetime.now().hour
        # Peak hours: 9 AM - 5 PM
        if 9 <= hour <= 17:
            return 1.5 + random.uniform(-0.2, 0.2)
        # Evening: 6 PM - 11 PM
        elif 18 <= hour <= 23:
            return 1.2 + random.uniform(-0.2, 0.2)
        # Night/Early morning
        else:
            return 0.6 + random.uniform(-0.1, 0.1)
    
    def collect_metric(self) -> Metric:
        """Collect a single metric snapshot"""
        # Simulate time-based load variation
        self.time_of_day_factor = self.simulate_time_pattern()
        
        # Calculate load based on instances (more instances = lower per-instance load)
        instance_factor = 2.0 / max(self.current_instances, 1)
        
        # CPU usage with some randomness
        cpu = min(95, max(10, 
            self.base_load * self.time_of_day_factor * instance_factor + 
            random.uniform(-15, 15)
        ))
        
        # Memory usage (correlates with CPU but less volatile)
        memory = min(90, max(15, 
            cpu * 0.8 + random.uniform(-10, 10)
        ))
        
        # Requests per second
        rps = max(10, 
            100 * self.time_of_day_factor * (cpu / 50) + 
            random.uniform(-20, 20)
        )
        
        # Response time (increases with load)
        response_time = max(50, 
            150 + (cpu - 50) * 5 + random.uniform(-30, 30)
        )
        
        metric = Metric(
            timestamp=datetime.now().isoformat(),
            cpu_usage=round(cpu, 2),
            memory_usage=round(memory, 2),
            requests_per_second=round(rps, 2),
            response_time_ms=round(response_time, 2),
            current_instances=self.current_instances
        )
        
        self.history.append(metric)
        # Keep only last 100 metrics
        if len(self.history) > 100:
            self.history = self.history[-100:]
            
        return metric
    
    def get_recent_metrics(self, count: int = 10) -> List[Dict]:
        """Get recent metrics as dictionaries"""
        recent = self.history[-count:] if len(self.history) >= count else self.history
        return [asdict(m) for m in recent]
    
    def set_instance_count(self, count: int):
        """Update current instance count"""
        self.current_instances = max(1, count)
    
    def inject_spike(self, duration: int = 5):
        """Simulate a traffic spike for testing"""
        self.base_load = 80.0
        print(f"🔥 Injecting load spike for {duration} intervals...")
    
    def reset_load(self):
        """Reset to normal load"""
        self.base_load = 50.0
        print("✅ Load reset to normal")
