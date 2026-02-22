#!/usr/bin/env python3
"""
GUMROAD-PUBLISHER: Auto-publish AI agents to Gumroad marketplace
Handles API communication, product creation, and batch publishing
"""

import json
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import requests
from gumroad_config import GumroadConfig, GumroadProduct


class GumroadPublisher:
    """Publish agents to Gumroad marketplace"""

    def __init__(self):
        self.config = GumroadConfig()
        self.session = self._create_session()
        self.published_agents = []
        self.failed_agents = []
        self.stats = {
            "total": 0,
            "published": 0,
            "failed": 0,
            "skipped": 0,
            "revenue": 0
        }

    def _create_session(self) -> requests.Session:
        """Create authenticated requests session"""
        session = requests.Session()

        if self.config.api_key:
            session.headers.update({
                "Authorization": f"Bearer {self.config.api_key}",
                "Content-Type": "application/json"
            })

        return session

    def test_connection(self) -> bool:
        """Test Gumroad API connection"""
        if not self.config.api_key:
            print("❌ No API key configured")
            return False

        try:
            response = self.session.get(
                f"{self.config.api_url}/me",
                timeout=5
            )

            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    creator = data.get("creator", {})
                    print(f"✅ Connected as: {creator.get('name', 'Unknown')}")
                    print(f"   Email: {creator.get('email', 'N/A')}")
                    return True

            print(f"❌ API error: {response.status_code}")
            return False

        except Exception as e:
            print(f"❌ Connection failed: {e}")
            return False

    def publish_agent(self, agent_path: Path, tier: str = "basic", dry_run: bool = False) -> Tuple[bool, str]:
        """Publish single agent to Gumroad"""
        try:
            # Load agent
            with open(agent_path, 'r') as f:
                agent_data = json.load(f)

            # Convert to Gumroad format
            product = GumroadProduct(agent_data)
            product_data = product.to_gumroad_format(tier)

            print(f"\n📤 Publishing: {product_data['name']}")
            print(f"   Price: ${product_data['price']}/month")
            print(f"   Category: {product_data['category']}")

            if dry_run:
                print(f"   [DRY RUN] Would publish")
                return True, "dry_run"

            # Create product
            response = self.session.post(
                f"{self.config.api_url}/products",
                json=product_data,
                timeout=10
            )

            if response.status_code in [200, 201]:
                result = response.json()
                if result.get("success"):
                    product_id = result.get("product", {}).get("id")
                    print(f"   ✅ Published! ID: {product_id}")
                    self.published_agents.append({
                        "agent": agent_data.get("name"),
                        "gumroad_id": product_id,
                        "price": product_data["price"],
                        "tier": tier
                    })
                    self.stats["revenue"] += product_data["price"]
                    return True, product_id

            print(f"   ❌ API error: {response.status_code}")
            print(f"   Response: {response.text}")
            return False, f"error_{response.status_code}"

        except Exception as e:
            print(f"   ❌ Error: {e}")
            return False, str(e)

    def batch_publish(self, agents_dir: Path, tiers: List[str] = None, dry_run: bool = False) -> Dict:
        """Publish multiple agents"""
        if tiers is None:
            tiers = ["basic", "professional", "enterprise"]

        print("\n" + "=" * 70)
        print("🚀 BATCH PUBLISHING AGENTS TO GUMROAD")
        print("=" * 70 + "\n")

        if not self.config.api_key:
            print("❌ No API key configured")
            print("   Run: python3 gumroad_config.py --setup")
            return self.stats

        agent_files = sorted(agents_dir.glob("*.json"))

        if not agent_files:
            print(f"⚠️  No agents found in {agents_dir}")
            return self.stats

        print(f"📋 Found {len(agent_files)} agents\n")

        for tier in tiers:
            print(f"\n📊 Publishing {tier.upper()} tier agents...")
            print("-" * 70)

            tier_count = 0
            for agent_file in agent_files:
                # Skip if not matching tier
                if f"_{tier}_" not in agent_file.name:
                    continue

                tier_count += 1
                success, result = self.publish_agent(agent_file, tier, dry_run)

                if success:
                    self.stats["published"] += 1
                else:
                    self.stats["failed"] += 1
                    self.failed_agents.append({
                        "agent": agent_file.name,
                        "tier": tier,
                        "error": result
                    })

                self.stats["total"] += 1

                # Rate limiting (avoid hitting API limits)
                time.sleep(0.5)

            print(f"\n✅ {tier.upper()} tier: {tier_count} agents processed")

        self.print_summary()
        return self.stats

    def publish_all_agents(self, agents_dir: Path, dry_run: bool = False) -> Dict:
        """Publish all agents (one version each)"""
        print("\n" + "=" * 70)
        print("🚀 PUBLISHING ALL AGENTS TO GUMROAD")
        print("=" * 70 + "\n")

        if not self.config.api_key:
            print("❌ No API key configured")
            print("   Run: python3 gumroad_config.py --setup")
            return self.stats

        agent_files = sorted(agents_dir.glob("agent_*.json"))

        if not agent_files:
            print(f"⚠️  No agents found in {agents_dir}")
            return self.stats

        print(f"📋 Found {len(agent_files)} agents\n")

        # Group by agent type, publish one tier per agent
        seen_templates = {}

        for agent_file in agent_files:
            with open(agent_file, 'r') as f:
                agent = json.load(f)

            template = agent.get("template", "unknown")
            tier = agent.get("tier", "basic")

            # Skip if we already published this template
            if template in seen_templates:
                self.stats["skipped"] += 1
                continue

            seen_templates[template] = tier

            success, result = self.publish_agent(agent_file, tier, dry_run)

            if success:
                self.stats["published"] += 1
            else:
                self.stats["failed"] += 1
                self.failed_agents.append({
                    "agent": agent_file.name,
                    "tier": tier,
                    "error": result
                })

            self.stats["total"] += 1
            time.sleep(0.5)

        self.print_summary()
        return self.stats

    def print_summary(self):
        """Print publishing summary"""
        print("\n" + "=" * 70)
        print("📊 PUBLISHING SUMMARY")
        print("=" * 70 + "\n")

        print(f"✅ Published: {self.stats['published']}")
        print(f"❌ Failed: {self.stats['failed']}")
        print(f"⏭️  Skipped: {self.stats['skipped']}")
        print(f"📈 Total processed: {self.stats['total']}")

        if self.stats["revenue"]:
            monthly = sum(agent.get("price", 0) for agent in self.published_agents)
            annual = monthly * 12
            print(f"\n💰 Revenue potential:")
            print(f"   Monthly: ${monthly:.2f}")
            print(f"   Annual: ${annual:.2f}")

        if self.failed_agents:
            print(f"\n⚠️  Failed agents ({len(self.failed_agents)}):")
            for failed in self.failed_agents[:5]:
                print(f"   • {failed['agent']}: {failed['error']}")
            if len(self.failed_agents) > 5:
                print(f"   ... and {len(self.failed_agents) - 5} more")

        print("\n" + "=" * 70 + "\n")

    def get_published_products(self) -> List[Dict]:
        """Get list of published products from Gumroad"""
        try:
            response = self.session.get(
                f"{self.config.api_url}/products",
                timeout=10
            )

            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    return data.get("products", [])

            return []

        except Exception as e:
            print(f"❌ Error fetching products: {e}")
            return []

    def verify_published(self) -> Dict:
        """Verify published agents on Gumroad"""
        print("\n" + "=" * 70)
        print("✅ VERIFYING PUBLISHED AGENTS")
        print("=" * 70 + "\n")

        products = self.get_published_products()

        if not products:
            print("⚠️  No products found on Gumroad")
            return {"total": 0, "agents": []}

        # Filter for agent-related products
        agent_products = [p for p in products if "agent" in p.get("name", "").lower()]

        print(f"📋 Found {len(agent_products)} agent products on Gumroad\n")

        total_revenue = 0
        for product in agent_products[:10]:
            name = product.get("name", "Unknown")
            price = product.get("price", 0)
            sales = product.get("sales_count", 0)
            url = product.get("url", "")

            monthly_revenue = price * 12  # Assuming monthly price
            total_revenue += monthly_revenue

            print(f"✓ {name}")
            print(f"  Price: ${price}/month")
            print(f"  Sales: {sales}")
            print(f"  URL: {url}")
            print()

        if len(agent_products) > 10:
            print(f"... and {len(agent_products) - 10} more products")

        print(f"\n💰 Total revenue potential: ${total_revenue:.2f}/month")

        return {
            "total": len(agent_products),
            "agents": agent_products
        }


if __name__ == "__main__":
    import sys

    publisher = GumroadPublisher()

    if len(sys.argv) > 1:
        command = sys.argv[1]

        if command == "test":
            print("🧪 Testing Gumroad connection...")
            publisher.test_connection()

        elif command == "setup":
            print("🔧 Running setup wizard...")
            GumroadConfig.setup_interactive()

        elif command == "publish":
            agents_dir = Path("agents")
            if len(sys.argv) > 2:
                agents_dir = Path(sys.argv[2])

            dry_run = "--dry-run" in sys.argv
            mode = sys.argv[3] if len(sys.argv) > 3 else "all"

            if mode == "all":
                publisher.publish_all_agents(agents_dir, dry_run)
            else:
                publisher.batch_publish(agents_dir, dry_run=dry_run)

        elif command == "verify":
            publisher.verify_published()

        else:
            print(f"Unknown command: {command}")
            sys.exit(1)

    else:
        print("\n" + "=" * 70)
        print("🚀 GUMROAD PUBLISHER - AI AGENT AUTO-PUBLISH TOOL")
        print("=" * 70 + "\n")

        print("Usage:")
        print("  python3 gumroad_publisher.py test                    - Test API connection")
        print("  python3 gumroad_publisher.py setup                   - Setup wizard")
        print("  python3 gumroad_publisher.py publish [dir] [--dry-run] - Publish agents")
        print("  python3 gumroad_publisher.py verify                  - Check published products")

        print("\nExamples:")
        print("  python3 gumroad_publisher.py test")
        print("  python3 gumroad_publisher.py publish agents --dry-run")
        print("  python3 gumroad_publisher.py publish agents")
        print("  python3 gumroad_publisher.py verify")

        print("\n" + "=" * 70 + "\n")
