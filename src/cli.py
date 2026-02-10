"""
CLI Tool - Command-line interface for the auto-scaler
"""
import click
import time
import json
import requests
from datetime import datetime
from pathlib import Path

from .metrics_collector import MetricsCollector
from .predictor import LoadPredictor
from .scaler import AutoScaler


API_BASE_URL = "http://localhost:8000"


@click.group()
def cli():
    """AI-Driven Auto-Scaler CLI
    
    An intelligent auto-scaling service that predicts load and makes scaling decisions.
    """
    pass


@cli.command()
@click.option('--port', default=8000, help='Port to run API server on')
def serve(port):
    """Start the API server"""
    import uvicorn
    from .api import app
    
    click.echo(f"🚀 Starting AI Auto-Scaler API on port {port}...")
    click.echo(f"📊 API Docs: http://localhost:{port}/docs")
    click.echo(f"🔍 Health Check: http://localhost:{port}/health")
    
    uvicorn.run(app, host="0.0.0.0", port=port)


@cli.command()
@click.option('--interval', default=10, help='Seconds between evaluations')
@click.option('--max-iterations', default=None, type=int, help='Maximum iterations (default: infinite)')
def monitor(interval, max_iterations):
    """Monitor metrics and auto-scale (standalone mode)"""
    click.echo("🔄 Starting Auto-Scaler in monitor mode...")
    click.echo(f"📊 Evaluation interval: {interval} seconds")
    click.echo("Press Ctrl+C to stop\n")
    
    collector = MetricsCollector(current_instances=2)
    predictor = LoadPredictor()
    scaler = AutoScaler()
    
    iteration = 0
    
    try:
        while True:
            iteration += 1
            
            if max_iterations and iteration > max_iterations:
                click.echo(f"\n✅ Completed {max_iterations} iterations")
                break
            
            # Collect metric
            metric = collector.collect_metric()
            
            # Get recent history
            recent = collector.get_recent_metrics(10)
            
            # Predict
            prediction = predictor.predict(recent, collector.current_instances)
            
            # Make decision
            decision = scaler.make_decision(
                collector.current_instances,
                prediction.__dict__
            )
            
            # Execute scaling
            if decision.action in ['scale_up', 'scale_down']:
                collector.set_instance_count(decision.to_instances)
            
            # Wait
            time.sleep(interval)
            
    except KeyboardInterrupt:
        click.echo("\n\n⏹️  Stopping auto-scaler...")
        stats = scaler.get_statistics()
        click.echo(f"\n📈 Statistics:")
        click.echo(f"  Total decisions: {stats['total_decisions']}")
        click.echo(f"  Scale-ups: {stats['scale_ups']}")
        click.echo(f"  Scale-downs: {stats['scale_downs']}")
        click.echo(f"  Avg confidence: {stats.get('avg_confidence', 0) * 100:.0f}%")


@cli.command()
def metrics():
    """Get current metrics"""
    try:
        response = requests.get(f"{API_BASE_URL}/metrics/current")
        response.raise_for_status()
        data = response.json()
        
        metric = data['metric']
        click.echo("\n📊 Current Metrics:")
        click.echo(f"  CPU Usage: {metric['cpu_usage']}%")
        click.echo(f"  Memory Usage: {metric['memory_usage']}%")
        click.echo(f"  Requests/sec: {metric['requests_per_second']}")
        click.echo(f"  Response Time: {metric['response_time_ms']}ms")
        click.echo(f"  Instances: {metric['current_instances']}")
        click.echo(f"  Timestamp: {metric['timestamp']}\n")
        
    except requests.exceptions.ConnectionError:
        click.echo("❌ Error: API server not running. Start it with: autoscaler serve")
    except Exception as e:
        click.echo(f"❌ Error: {str(e)}")


@cli.command()
def predict():
    """Get load prediction and recommendation"""
    try:
        response = requests.get(f"{API_BASE_URL}/predict")
        response.raise_for_status()
        data = response.json()
        
        pred = data['prediction']
        
        click.echo("\n🔮 Load Prediction:")
        click.echo(f"  Predicted CPU: {pred['predicted_cpu']}%")
        click.echo(f"  Predicted RPS: {pred['predicted_rps']}")
        click.echo(f"  Trend: {pred['trend']}")
        click.echo(f"  Confidence: {pred['confidence'] * 100:.0f}%")
        click.echo(f"  Recommendation: {pred['recommendation'].upper()}\n")
        
    except requests.exceptions.ConnectionError:
        click.echo("❌ Error: API server not running. Start it with: autoscaler serve")
    except Exception as e:
        click.echo(f"❌ Error: {str(e)}")


@cli.command()
@click.option('--force', is_flag=True, help='Force scaling even during cooldown')
def scale(force):
    """Trigger scaling decision"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/scale",
            json={"force": force}
        )
        response.raise_for_status()
        data = response.json()
        
        decision = data['decision']
        
        emoji = {
            'scale_up': '📈',
            'scale_down': '📉',
            'maintain': '✅'
        }
        
        click.echo(f"\n{emoji.get(decision['action'], '•')} Scaling Decision:")
        click.echo(f"  Action: {decision['action'].upper()}")
        click.echo(f"  Instances: {decision['from_instances']} → {decision['to_instances']}")
        click.echo(f"  Reason: {decision['reason']}")
        click.echo(f"  Confidence: {decision['confidence'] * 100:.0f}%")
        click.echo(f"  Executed: {data['executed']}\n")
        
    except requests.exceptions.ConnectionError:
        click.echo("❌ Error: API server not running. Start it with: autoscaler serve")
    except Exception as e:
        click.echo(f"❌ Error: {str(e)}")


@cli.command()
@click.option('--count', default=10, help='Number of recent decisions to show')
def decisions(count):
    """View recent scaling decisions"""
    try:
        response = requests.get(f"{API_BASE_URL}/decisions?count={count}")
        response.raise_for_status()
        data = response.json()
        
        if not data['decisions']:
            click.echo("📋 No scaling decisions yet")
            return
        
        click.echo(f"\n📋 Recent Scaling Decisions (showing {len(data['decisions'])}):\n")
        
        for dec in reversed(data['decisions']):
            emoji = {
                'scale_up': '📈',
                'scale_down': '📉',
                'maintain': '✅'
            }
            
            click.echo(f"{emoji.get(dec['action'], '•')} [{dec['timestamp'][:19]}]")
            click.echo(f"   {dec['action'].upper()}: {dec['from_instances']} → {dec['to_instances']} instances")
            click.echo(f"   Reason: {dec['reason']}")
            click.echo(f"   Confidence: {dec['confidence'] * 100:.0f}%\n")
            
    except requests.exceptions.ConnectionError:
        click.echo("❌ Error: API server not running. Start it with: autoscaler serve")
    except Exception as e:
        click.echo(f"❌ Error: {str(e)}")


@cli.command()
def stats():
    """View scaling statistics"""
    try:
        response = requests.get(f"{API_BASE_URL}/stats")
        response.raise_for_status()
        data = response.json()
        
        click.echo("\n📊 Scaling Statistics:")
        
        stats = data['scaling_stats']
        click.echo(f"  Total Decisions: {stats['total_decisions']}")
        click.echo(f"  Scale-ups: {stats['scale_ups']}")
        click.echo(f"  Scale-downs: {stats['scale_downs']}")
        click.echo(f"  Maintains: {stats['maintains']}")
        if stats['total_decisions'] > 0:
            click.echo(f"  Avg Confidence: {stats.get('avg_confidence', 0) * 100:.0f}%")
        
        click.echo("\n🔧 Current Configuration:")
        state = data['current_state']
        click.echo(f"  Active Instances: {state['instances']}")
        click.echo(f"  Min Instances: {state['constraints']['min']}")
        click.echo(f"  Max Instances: {state['constraints']['max']}")
        
        if 'pattern_analysis' in data and data['pattern_analysis']['pattern'] != 'insufficient_data':
            pattern = data['pattern_analysis']
            click.echo("\n📈 Pattern Analysis:")
            click.echo(f"  Avg CPU: {pattern['avg_cpu']}%")
            click.echo(f"  Avg RPS: {pattern['avg_rps']}")
            click.echo(f"  Volatility: {pattern['cpu_volatility']}")
            if pattern['insights']:
                click.echo("  Insights:")
                for insight in pattern['insights']:
                    click.echo(f"    • {insight}")
        
        click.echo()
        
    except requests.exceptions.ConnectionError:
        click.echo("❌ Error: API server not running. Start it with: autoscaler serve")
    except Exception as e:
        click.echo(f"❌ Error: {str(e)}")


@cli.command()
@click.option('--duration', default=5, help='Spike duration in evaluation cycles')
def spike(duration):
    """Simulate a load spike"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/simulate/spike",
            json={"duration": duration}
        )
        response.raise_for_status()
        data = response.json()
        
        click.echo(f"\n🔥 {data['message']}")
        click.echo(f"Monitor with: autoscaler predict\n")
        
    except requests.exceptions.ConnectionError:
        click.echo("❌ Error: API server not running. Start it with: autoscaler serve")
    except Exception as e:
        click.echo(f"❌ Error: {str(e)}")


if __name__ == '__main__':
    cli()
