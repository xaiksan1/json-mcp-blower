#!/usr/bin/env python3
"""
PLATFORM-ORCHESTRATOR: Unified interface for multi-platform publishing
Manages publishing to Gumroad, Stripe, and other platforms from single control
"""

import json
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import logging

from gumroad_publisher import GumroadPublisher
from gumroad_monitor import GumroadMonitor
from stripe_publisher import StripePublisher
from stripe_monitor import StripeMonitor

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PlatformOrchestrator:
    """Orchestrate publishing across multiple platforms"""

    def __init__(self):
        self.gumroad_publisher = GumroadPublisher()
        self.gumroad_monitor = GumroadMonitor()
        self.stripe_publisher = StripePublisher()
        self.stripe_monitor = StripeMonitor()
        self.platforms = {
            "gumroad": {
                "enabled": True,
                "publisher": self.gumroad_publisher,
                "monitor": self.gumroad_monitor
            },
            "stripe": {
                "enabled": True,
                "publisher": self.stripe_publisher,
                "monitor": self.stripe_monitor
            }
        }
        self.publish_log = Path("multi_platform_publish.log")

    def test_all_platforms(self) -> Dict[str, bool]:
        """Test connection to all platforms"""
        print("\n" + "=" * 70)
        print("🔍 TESTING ALL PLATFORMS")
        print("=" * 70 + "\n")

        results = {}

        # Test Gumroad
        print("Testing Gumroad...")
        gumroad_ok = self.gumroad_publisher.test_connection()
        results["gumroad"] = gumroad_ok
        if gumroad_ok:
            print("✅ Gumroad: Connected")
        else:
            print("⚠️  Gumroad: Not configured (optional)")

        # Test Stripe
        print("\nTesting Stripe...")
        stripe_ok = self.stripe_publisher.test_connection()
        results["stripe"] = stripe_ok
        if stripe_ok:
            print("✅ Stripe: Connected")
        else:
            print("⚠️  Stripe: Not configured (optional)")

        print("\n" + "=" * 70 + "\n")

        if any(results.values()):
            print("✅ At least one platform is configured and ready\n")
            return results
        else:
            print("⚠️  No platforms configured. Run setup on at least one:\n")
            print("   python3 gumroad_publisher.py setup")
            print("   python3 stripe_publisher.py setup\n")
            return results

    def publish_to_platform(self, agent_path: Path, platform: str, tier: str = "basic", dry_run: bool = False) -> Tuple[bool, str]:
        """Publish agent to specific platform"""
        if platform not in self.platforms:
            return False, f"Unknown platform: {platform}"

        try:
            publisher = self.platforms[platform]["publisher"]

            if platform == "gumroad":
                success, product_id = publisher.publish_agent(agent_path, tier, dry_run)
            elif platform == "stripe":
                with open(agent_path) as f:
                    agent_data = json.load(f)
                success, product_id = publisher.publish_agent(agent_path, tier, dry_run)
            else:
                return False, f"Platform not implemented: {platform}"

            return success, product_id

        except Exception as e:
            logger.error(f"Error publishing to {platform}: {e}")
            return False, str(e)

    def publish_to_all_platforms(self, agent_path: Path, tiers: List[str] = None, dry_run: bool = False) -> Dict:
        """Publish agent to all enabled platforms"""
        if tiers is None:
            tiers = ["basic"]

        results = {
            "agent": agent_path.name,
            "timestamp": datetime.now().isoformat(),
            "platforms": {}
        }

        for platform_name, platform_config in self.platforms.items():
            if not platform_config["enabled"]:
                continue

            results["platforms"][platform_name] = {
                "success": False,
                "product_id": None,
                "tiers": {}
            }

            for tier in tiers:
                success, product_id = self.publish_to_platform(agent_path, platform_name, tier, dry_run)
                results["platforms"][platform_name]["tiers"][tier] = {
                    "success": success,
                    "product_id": product_id
                }

                if success:
                    results["platforms"][platform_name]["success"] = True

        return results

    def batch_publish(self, agents_dir: Path, platforms: List[str] = None, tiers: List[str] = None, dry_run: bool = False) -> Dict:
        """Batch publish agents to multiple platforms"""
        if platforms is None:
            platforms = list(self.platforms.keys())
        if tiers is None:
            tiers = ["basic"]

        stats = {
            "total_agents": 0,
            "total_published": 0,
            "total_failed": 0,
            "platforms": {p: {"published": 0, "failed": 0} for p in platforms},
            "by_tier": {t: {"published": 0, "failed": 0} for t in tiers},
            "revenue_potential": 0.0,
            "duration": "0s"
        }

        start_time = datetime.now()
        agent_files = sorted(agents_dir.glob("agent_*.json"))

        if not agent_files:
            logger.warning(f"No agents found in {agents_dir}")
            return stats

        print(f"\n📦 MULTI-PLATFORM PUBLISHING")
        print(f"   Agents: {len(agent_files)}")
        print(f"   Platforms: {', '.join(platforms)}")
        print(f"   Tiers: {', '.join(tiers)}\n")

        for agent_file in agent_files:
            try:
                with open(agent_file) as f:
                    agent_data = json.load(f)

                agent_name = agent_data.get("name", "Unknown")
                pricing = agent_data.get("pricing", {})
                monthly_price = pricing.get("monthly", 0) / 100

                stats["total_agents"] += 1

                for platform in platforms:
                    if platform not in self.platforms:
                        logger.warning(f"Skipping unknown platform: {platform}")
                        continue

                    for tier in tiers:
                        success, product_id = self.publish_to_platform(agent_file, platform, tier, dry_run)

                        if success:
                            stats["platforms"][platform]["published"] += 1
                            stats["by_tier"][tier]["published"] += 1
                            stats["total_published"] += 1
                            stats["revenue_potential"] += monthly_price * 12
                            print(f"✅ {agent_name} -> {platform} ({tier})")
                        else:
                            stats["platforms"][platform]["failed"] += 1
                            stats["by_tier"][tier]["failed"] += 1
                            stats["total_failed"] += 1
                            print(f"❌ {agent_name} -> {platform} ({tier})")

            except Exception as e:
                stats["total_failed"] += 1
                logger.error(f"Error processing {agent_file}: {e}")

        # Calculate duration
        duration = datetime.now() - start_time
        stats["duration"] = f"{duration.total_seconds():.1f}s"

        # Print summary
        self._print_batch_summary(stats)

        return stats

    def _print_batch_summary(self, stats: Dict):
        """Print batch publishing summary"""
        print(f"\n{'='*70}")
        print("📊 MULTI-PLATFORM PUBLISHING SUMMARY")
        print(f"{'='*70}\n")

        print(f"📈 Overall:")
        print(f"   Total Agents: {stats['total_agents']}")
        print(f"   Total Published: {stats['total_published']}")
        print(f"   Total Failed: {stats['total_failed']}")
        print(f"   Success Rate: {(stats['total_published'] / max(stats['total_agents'], 1) * 100):.1f}%")

        print(f"\n🌐 By Platform:")
        for platform, data in stats['platforms'].items():
            total = data['published'] + data['failed']
            if total > 0:
                success_rate = (data['published'] / total * 100)
                print(f"   {platform.title()}: {data['published']}/{total} ({success_rate:.0f}%)")

        print(f"\n📦 By Tier:")
        for tier, data in stats['by_tier'].items():
            total = data['published'] + data['failed']
            if total > 0:
                success_rate = (data['published'] / total * 100)
                print(f"   {tier.title()}: {data['published']}/{total} ({success_rate:.0f}%)")

        print(f"\n💰 Revenue Potential:")
        print(f"   Annual: ${stats['revenue_potential']:,.2f}")
        print(f"   Monthly: ${stats['revenue_potential'] / 12:,.2f}")

        print(f"\n⏱️  Duration: {stats['duration']}")
        print(f"{'='*70}\n")

    def get_unified_status(self) -> Dict:
        """Get unified status across all platforms"""
        status = {
            "timestamp": datetime.now().isoformat(),
            "platforms": {}
        }

        # Gumroad status
        gumroad_summary = self.gumroad_monitor.get_summary()
        status["platforms"]["gumroad"] = {
            "total_events": gumroad_summary.get("total_events", 0),
            "successful": gumroad_summary.get("stats", {}).get("successful", 0),
            "failed": gumroad_summary.get("stats", {}).get("failed", 0),
            "revenue": gumroad_summary.get("stats", {}).get("total_revenue", 0)
        }

        # Stripe status
        stripe_summary = self.stripe_monitor.get_summary()
        status["platforms"]["stripe"] = {
            "total_events": stripe_summary.get("total_events", 0),
            "successful": stripe_summary.get("stats", {}).get("successful_payments", 0),
            "failed": stripe_summary.get("stats", {}).get("failed_payments", 0),
            "revenue": stripe_summary.get("stats", {}).get("total_revenue", 0)
        }

        # Combined
        total_revenue = status["platforms"]["gumroad"]["revenue"] + status["platforms"]["stripe"]["revenue"]
        status["combined"] = {
            "total_revenue": total_revenue,
            "total_published": status["platforms"]["gumroad"]["successful"] + status["platforms"]["stripe"]["successful"],
            "total_events": status["platforms"]["gumroad"]["total_events"] + status["platforms"]["stripe"]["total_events"]
        }

        return status

    def print_unified_status(self):
        """Print unified status report"""
        status = self.get_unified_status()

        print("\n" + "=" * 70)
        print("📊 UNIFIED PLATFORM STATUS")
        print("=" * 70 + "\n")

        print(f"💰 Combined Revenue:")
        print(f"   Annual: ${status['combined']['total_revenue']:,.2f}")
        print(f"   Monthly: ${status['combined']['total_revenue'] / 12:,.2f}")

        print(f"\n📈 Combined Stats:")
        print(f"   Total Published: {status['combined']['total_published']}")
        print(f"   Total Events: {status['combined']['total_events']}")

        print(f"\n🌐 Platform Breakdown:")
        for platform, data in status['platforms'].items():
            print(f"\n   {platform.title()}:")
            print(f"      Successful: {data['successful']}")
            print(f"      Failed: {data['failed']}")
            print(f"      Revenue: ${data['revenue']:,.2f}")

        print(f"\n{'='*70}\n")


if __name__ == "__main__":
    import sys

    orchestrator = PlatformOrchestrator()

    if len(sys.argv) > 1:
        command = sys.argv[1]

        if command == "test":
            orchestrator.test_all_platforms()

        elif command == "publish":
            if len(sys.argv) > 2:
                agents_path = sys.argv[2]
                dry_run = "--dry-run" in sys.argv
                platforms = []
                if "--gumroad" in sys.argv:
                    platforms.append("gumroad")
                if "--stripe" in sys.argv:
                    platforms.append("stripe")
                if not platforms:
                    platforms = ["gumroad", "stripe"]  # Default to all

                stats = orchestrator.batch_publish(Path(agents_path), platforms=platforms, dry_run=dry_run)
            else:
                print("Usage: platform_orchestrator.py publish <agents_dir> [--gumroad] [--stripe] [--dry-run]")

        elif command == "status":
            orchestrator.print_unified_status()

        else:
            print(f"Unknown command: {command}")
            sys.exit(1)

    else:
        print("\n" + "=" * 70)
        print("🌐 MULTI-PLATFORM ORCHESTRATOR")
        print("=" * 70 + "\n")

        print("Commands:")
        print("  python3 platform_orchestrator.py test                 - Test all platforms")
        print("  python3 platform_orchestrator.py publish <dir>        - Publish to all platforms")
        print("  python3 platform_orchestrator.py status               - Show unified status")
        print("\nPublish options:")
        print("  --gumroad     - Publish only to Gumroad")
        print("  --stripe      - Publish only to Stripe")
        print("  --dry-run     - Preview without publishing")

        print("\n" + "=" * 70 + "\n")
