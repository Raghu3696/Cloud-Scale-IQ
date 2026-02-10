"""
Auto Scaler - Makes and executes scaling decisions
"""
import json
from datetime import datetime
from typing import Dict, List
from dataclasses import dataclass, asdict
from pathlib import Path


@dataclass
class ScalingDecision:
    timestamp: str
    action: str  # 'scale_up', 'scale_down', 'maintain'
    from_instances: int
    to_instances: int
    reason: str
    predicted_cpu: float
    confidence: float
    trend: str
    

class AutoScaler:
    """Manages scaling decisions and executes them"""
    
    def __init__(self, log_file: str = "logs/scaling_decisions.log"):
        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(exist_ok=True, parents=True)
        self.decision_history: List[ScalingDecision] = []
        
        # Constraints
        self.min_instances = 1
        self.max_instances = 10
        self.cooldown_seconds = 60  # Prevent rapid scaling
        self.last_scale_time = None
        
    def make_decision(
        self,
        current_instances: int,
        prediction: Dict,
        force: bool = False
    ) -> ScalingDecision:
        """Make a scaling decision based on prediction"""
        
        recommendation = prediction['recommendation']
        confidence = prediction['confidence']
        
        # Check cooldown period
        if not force and self.last_scale_time:
            time_since_last = (datetime.now() - self.last_scale_time).seconds
            if time_since_last < self.cooldown_seconds:
                return ScalingDecision(
                    timestamp=datetime.now().isoformat(),
                    action='maintain',
                    from_instances=current_instances,
                    to_instances=current_instances,
                    reason=f'Cooldown active ({time_since_last}s / {self.cooldown_seconds}s)',
                    predicted_cpu=prediction['predicted_cpu'],
                    confidence=confidence,
                    trend=prediction['trend']
                )
        
        # Determine new instance count
        new_instances = current_instances
        action = 'maintain'
        reason = 'No scaling needed'
        
        if recommendation == 'scale_up':
            new_instances = min(current_instances + 1, self.max_instances)
            if new_instances > current_instances:
                action = 'scale_up'
                reason = f"High predicted CPU ({prediction['predicted_cpu']}%), trend: {prediction['trend']}"
            else:
                reason = f'Already at maximum instances ({self.max_instances})'
                
        elif recommendation == 'scale_down':
            new_instances = max(current_instances - 1, self.min_instances)
            if new_instances < current_instances:
                action = 'scale_down'
                reason = f"Low predicted CPU ({prediction['predicted_cpu']}%), trend: {prediction['trend']}"
            else:
                reason = f'Already at minimum instances ({self.min_instances})'
        
        # Create decision
        decision = ScalingDecision(
            timestamp=datetime.now().isoformat(),
            action=action,
            from_instances=current_instances,
            to_instances=new_instances,
            reason=reason,
            predicted_cpu=prediction['predicted_cpu'],
            confidence=confidence,
            trend=prediction['trend']
        )
        
        # Update last scale time if action was taken
        if action in ['scale_up', 'scale_down']:
            self.last_scale_time = datetime.now()
        
        # Log decision
        self._log_decision(decision)
        self.decision_history.append(decision)
        
        return decision
    
    def _log_decision(self, decision: ScalingDecision):
        """Log scaling decision to file"""
        log_entry = {
            **asdict(decision),
            'log_level': 'INFO' if decision.action == 'maintain' else 'ACTION'
        }
        
        # Console output with formatting
        self._print_decision(decision)
        
        # File logging
        with open(self.log_file, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
    
    def _print_decision(self, decision: ScalingDecision):
        """Print formatted decision to console"""
        emoji = {
            'scale_up': '📈',
            'scale_down': '📉',
            'maintain': '✅'
        }
        
        color = {
            'scale_up': '\033[92m',  # Green
            'scale_down': '\033[93m',  # Yellow
            'maintain': '\033[94m'   # Blue
        }
        
        reset = '\033[0m'
        
        print(f"\n{emoji.get(decision.action, '•')} {color.get(decision.action, '')}"
              f"[{decision.timestamp}] {decision.action.upper()}{reset}")
        print(f"  Instances: {decision.from_instances} → {decision.to_instances}")
        print(f"  Reason: {decision.reason}")
        print(f"  Predicted CPU: {decision.predicted_cpu}% | "
              f"Trend: {decision.trend} | "
              f"Confidence: {decision.confidence * 100:.0f}%")
    
    def get_recent_decisions(self, count: int = 10) -> List[Dict]:
        """Get recent scaling decisions"""
        recent = self.decision_history[-count:] if len(self.decision_history) >= count else self.decision_history
        return [asdict(d) for d in recent]
    
    def get_statistics(self) -> Dict:
        """Get scaling statistics"""
        if not self.decision_history:
            return {
                'total_decisions': 0,
                'scale_ups': 0,
                'scale_downs': 0,
                'maintains': 0
            }
        
        actions = [d.action for d in self.decision_history]
        
        return {
            'total_decisions': len(self.decision_history),
            'scale_ups': actions.count('scale_up'),
            'scale_downs': actions.count('scale_down'),
            'maintains': actions.count('maintain'),
            'avg_confidence': round(
                sum(d.confidence for d in self.decision_history) / len(self.decision_history),
                2
            )
        }
    
    def set_constraints(self, min_instances: int = None, max_instances: int = None):
        """Update scaling constraints"""
        if min_instances is not None:
            self.min_instances = max(1, min_instances)
        if max_instances is not None:
            self.max_instances = max(self.min_instances, max_instances)
