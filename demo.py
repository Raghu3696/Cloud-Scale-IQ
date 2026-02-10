#!/usr/bin/env python3
"""
Quick Demo Script - Shows AI Auto-Scaler in action
Run this to see the auto-scaler make decisions in real-time
"""
import time
import sys
from src.metrics_collector import MetricsCollector
from src.predictor import LoadPredictor
from src.scaler import AutoScaler


def print_header():
    print("=" * 70)
    print("🚀 AI-DRIVEN AUTO-SCALER DEMO")
    print("=" * 70)
    print("\nThis demo will:")
    print("  1. Collect simulated metrics")
    print("  2. Make AI predictions with confidence scores")
    print("  3. Execute scaling decisions")
    print("\nPress Ctrl+C to stop\n")
    print("=" * 70 + "\n")


def main():
    print_header()
    
    # Initialize components
    collector = MetricsCollector(current_instances=2)
    predictor = LoadPredictor()
    scaler = AutoScaler()
    
    iteration = 0
    
    try:
        while True:
            iteration += 1
            print(f"\n{'─' * 70}")
            print(f"📊 ITERATION {iteration}")
            print(f"{'─' * 70}")
            
            # Collect metric
            metric = collector.collect_metric()
            print(f"\n📈 Current Metrics:")
            print(f"   CPU: {metric.cpu_usage}% | Memory: {metric.memory_usage}%")
            print(f"   RPS: {metric.requests_per_second} | Response: {metric.response_time_ms}ms")
            print(f"   Instances: {metric.current_instances}")
            
            # After some iterations, inject a spike for demo
            if iteration == 5:
                print("\n🔥 Injecting load spike for demo purposes...")
                collector.inject_spike(duration=5)
            
            if iteration == 15:
                print("\n✅ Resetting load to normal...")
                collector.reset_load()
            
            # Get prediction
            recent = collector.get_recent_metrics(10)
            prediction = predictor.predict(recent, collector.current_instances)
            
            print(f"\n🔮 AI Prediction:")
            print(f"   Predicted CPU: {prediction.predicted_cpu}%")
            print(f"   Trend: {prediction.trend}")
            print(f"   Confidence: {prediction.confidence * 100:.0f}%")
            print(f"   Recommendation: {prediction.recommendation.upper()}")
            
            # Make decision
            decision = scaler.make_decision(
                collector.current_instances,
                prediction.__dict__
            )
            
            # Execute if needed
            if decision.action in ['scale_up', 'scale_down']:
                collector.set_instance_count(decision.to_instances)
            
            # Wait
            time.sleep(3)
            
            # Stop after 20 iterations
            if iteration >= 20:
                print("\n\n" + "=" * 70)
                print("✅ DEMO COMPLETED")
                print("=" * 70)
                
                stats = scaler.get_statistics()
                print(f"\n📊 Final Statistics:")
                print(f"   Total Decisions: {stats['total_decisions']}")
                print(f"   Scale-ups: {stats['scale_ups']}")
                print(f"   Scale-downs: {stats['scale_downs']}")
                print(f"   Average Confidence: {stats.get('avg_confidence', 0) * 100:.0f}%")
                print("\n💡 To continue exploring:")
                print("   - Run: python autoscaler.py serve")
                print("   - Or:  python autoscaler.py monitor")
                print("\n" + "=" * 70 + "\n")
                break
                
    except KeyboardInterrupt:
        print("\n\n⏹️  Demo stopped by user")
        stats = scaler.get_statistics()
        if stats['total_decisions'] > 0:
            print(f"\n📊 Statistics:")
            print(f"   Total Decisions: {stats['total_decisions']}")
            print(f"   Scale-ups: {stats['scale_ups']}")
            print(f"   Scale-downs: {stats['scale_downs']}")
        print()


if __name__ == '__main__':
    main()
