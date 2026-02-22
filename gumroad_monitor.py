#!/usr/bin/env python3
"""
GUMROAD-MONITOR: Monitor publishing status, handle retries, track analytics
Provides real-time monitoring and error recovery
"""

import json
import time
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime
from dataclasses import dataclass, asdict
import threading
from collections import defaultdict


@dataclass
class PublishEvent:
    """Track a publish event"""
    timestamp: str
    agent_name: str
    status: str  # "pending", "success", "failed", "retrying"
    attempt: int
    error_message: Optional[str] = None
    product_id: Optional[str] = None
    price: float = 0.0


class GumroadMonitor:
    """Monitor and track Gumroad publishing"""

    def __init__(self, log_file: Path = Path("gumroad_publish.log")):
        self.log_file = log_file
        self.events: List[PublishEvent] = []
        self.retry_queue: Dict[str, Dict] = {}
        self.stats = {
            "total_attempts": 0,
            "successful": 0,
            "failed": 0,
            "retried": 0,
            "skipped": 0,
            "total_revenue": 0.0
        }
        self._load_previous_log()

    def _load_previous_log(self):
        """Load previous publishing log"""
        if self.log_file.exists():
            with open(self.log_file, 'r') as f:
                for line in f:
                    try:
                        data = json.loads(line)
                        event = PublishEvent(**data)
                        self.events.append(event)
                        self._update_stats(event)
                    except Exception:
                        pass

    def _update_stats(self, event: PublishEvent):
        """Update statistics based on event"""
        if event.status == "success":
            self.stats["successful"] += 1
            self.stats["total_revenue"] += event.price * 12  # Monthly * 12
        elif event.status == "failed":
            self.stats["failed"] += 1
        elif event.status == "retrying":
            self.stats["retried"] += 1

    def log_event(self, event: PublishEvent):
        """Log a publishing event"""
        self.events.append(event)
        self._update_stats(event)

        # Append to log file
        with open(self.log_file, 'a') as f:
            f.write(json.dumps(asdict(event)) + "\n")

    def add_to_retry_queue(self, agent_path: str, tier: str, error: str, max_retries: int = 3):
        """Add failed agent to retry queue"""
        if agent_path not in self.retry_queue:
            self.retry_queue[agent_path] = {
                "tier": tier,
                "attempts": 0,
                "max_retries": max_retries,
                "errors": []
            }

        retry_info = self.retry_queue[agent_path]
        retry_info["attempts"] += 1
        retry_info["errors"].append({
            "timestamp": datetime.now().isoformat(),
            "error": error
        })

        self.stats["retried"] += 1

        return retry_info["attempts"] < max_retries

    def should_retry(self, agent_path: str) -> bool:
        """Check if agent should be retried"""
        if agent_path not in self.retry_queue:
            return False

        retry_info = self.retry_queue[agent_path]
        return retry_info["attempts"] < retry_info["max_retries"]

    def get_retry_queue(self) -> List[Dict]:
        """Get agents that should be retried"""
        return [
            {
                "agent_path": path,
                "attempts": info["attempts"],
                "max_retries": info["max_retries"],
                "tier": info["tier"]
            }
            for path, info in self.retry_queue.items()
            if self.should_retry(path)
        ]

    def clear_retry_queue(self):
        """Clear retry queue after successful retries"""
        self.retry_queue.clear()

    def get_summary(self) -> Dict:
        """Get publishing summary"""
        by_status = defaultdict(int)
        by_agent = defaultdict(list)

        for event in self.events:
            by_status[event.status] += 1
            by_agent[event.agent_name].append(event.status)

        return {
            "total_events": len(self.events),
            "by_status": dict(by_status),
            "stats": self.stats,
            "retry_queue_size": len(self.retry_queue),
            "timestamp": datetime.now().isoformat()
        }

    def print_status_report(self):
        """Print detailed status report"""
        print("\n" + "=" * 70)
        print("📊 GUMROAD PUBLISHING STATUS REPORT")
        print("=" * 70 + "\n")

        summary = self.get_summary()

        print(f"📈 Overall Statistics:")
        print(f"   Total Attempts: {summary['stats']['total_attempts']}")
        print(f"   Successful: {summary['stats']['successful']} ✅")
        print(f"   Failed: {summary['stats']['failed']} ❌")
        print(f"   Retried: {summary['stats']['retried']} 🔄")

        print(f"\n💰 Revenue:")
        print(f"   Total Annual Revenue: ${summary['stats']['total_revenue']:,.2f}")
        print(f"   Per Agent (avg): ${summary['stats']['total_revenue'] / max(summary['stats']['successful'], 1):,.2f}")

        print(f"\n⏳ Retry Queue:")
        retry_queue = self.get_retry_queue()
        if retry_queue:
            print(f"   Pending retries: {len(retry_queue)}")
            for item in retry_queue[:5]:
                print(f"   • {item['agent_path']} ({item['attempts']}/{item['max_retries']} attempts)")
            if len(retry_queue) > 5:
                print(f"   ... and {len(retry_queue) - 5} more")
        else:
            print(f"   ✅ No pending retries")

        print(f"\n📅 Last Event:")
        if self.events:
            last_event = self.events[-1]
            print(f"   Agent: {last_event.agent_name}")
            print(f"   Status: {last_event.status}")
            print(f"   Time: {last_event.timestamp}")

        print("\n" + "=" * 70 + "\n")

    def retry_failed_agents(self, publisher, max_retries: int = 3):
        """Retry failed agents"""
        print("\n🔄 RETRYING FAILED AGENTS\n")

        retry_queue = self.get_retry_queue()

        if not retry_queue:
            print("✅ No agents to retry")
            return

        print(f"📋 Found {len(retry_queue)} agents to retry\n")

        for item in retry_queue:
            agent_path = Path(item['agent_path'])

            if not agent_path.exists():
                print(f"⚠️  Agent file not found: {agent_path}")
                continue

            print(f"🔄 Retrying: {agent_path.name}")
            success, result = publisher.publish_agent(agent_path, item['tier'])

            if success:
                print(f"   ✅ Success! Product ID: {result}")
                self.retry_queue.pop(str(agent_path), None)
            else:
                print(f"   ❌ Failed: {result}")

            time.sleep(0.5)

        print(f"\n✅ Retry cycle complete")
        self.print_status_report()


class PublishingScheduler:
    """Schedule periodic publishing"""

    def __init__(self, publisher, monitor: GumroadMonitor):
        self.publisher = publisher
        self.monitor = monitor
        self.is_running = False
        self.thread = None

    def start_scheduled_publishing(self, interval_hours: int = 24, agents_dir: Path = Path("agents")):
        """Start scheduled publishing"""
        if self.is_running:
            print("⚠️  Scheduler already running")
            return

        self.is_running = True

        def publish_loop():
            while self.is_running:
                print(f"\n⏰ Publishing cycle started at {datetime.now()}")

                # Retry failed agents
                self.monitor.retry_failed_agents(self.publisher)

                # Check for new agents
                stats = self.publisher.publish_all_agents(agents_dir, dry_run=False)

                print(f"\n✅ Publishing cycle complete")
                print(f"   Published: {stats.get('published', 0)}")
                print(f"   Failed: {stats.get('failed', 0)}")

                # Wait for next cycle
                print(f"\n⏳ Next cycle in {interval_hours} hours...")
                time.sleep(interval_hours * 3600)

        self.thread = threading.Thread(target=publish_loop, daemon=True)
        self.thread.start()
        print(f"✅ Scheduler started (every {interval_hours} hours)")

    def stop_scheduled_publishing(self):
        """Stop scheduled publishing"""
        self.is_running = False
        if self.thread:
            self.thread.join(timeout=5)
        print("✅ Scheduler stopped")


if __name__ == "__main__":
    import sys
    from gumroad_publisher import GumroadPublisher

    monitor = GumroadMonitor()

    if len(sys.argv) > 1:
        command = sys.argv[1]

        if command == "status":
            monitor.print_status_report()

        elif command == "retry":
            publisher = GumroadPublisher()
            monitor.retry_failed_agents(publisher)

        elif command == "log":
            print(f"\n📋 Publishing Log ({monitor.log_file}):\n")
            for event in monitor.events[-20:]:  # Last 20 events
                print(f"[{event.timestamp}] {event.agent_name}: {event.status}")
                if event.error_message:
                    print(f"    Error: {event.error_message}")

        else:
            print(f"Unknown command: {command}")
            sys.exit(1)

    else:
        print("\n" + "=" * 70)
        print("🔍 GUMROAD MONITORING & RETRY TOOL")
        print("=" * 70 + "\n")

        print("Usage:")
        print("  python3 gumroad_monitor.py status    - Show status report")
        print("  python3 gumroad_monitor.py retry     - Retry failed agents")
        print("  python3 gumroad_monitor.py log       - Show publishing log")

        print("\n" + "=" * 70 + "\n")
