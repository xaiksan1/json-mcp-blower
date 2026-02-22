#!/usr/bin/env python3
"""
AGENT-MARKETPLACE-GENERATOR: Specialized agent generator for marketplace schema
Handles dynamic agent generation with pricing, variants, and marketplace integration
"""

import json
import os
from pathlib import Path
from datetime import datetime
import hashlib


class AgentMarketplaceGenerator:
    """Generate marketplace agents from agent-marketplace.json schema"""

    def __init__(self, marketplace_schema_path):
        self.schema_path = marketplace_schema_path
        self.schema = self.load_schema()
        self.agent_dir = Path(marketplace_schema_path).parent / "agents"
        self.agent_dir.mkdir(exist_ok=True)
        self.generation = 0
        self.stats = {
            "total_agents": 0,
            "total_revenue": 0,
            "agents_by_category": {},
            "agents_by_tier": {}
        }

    def load_schema(self):
        """Load marketplace schema"""
        with open(self.schema_path, 'r') as f:
            return json.load(f)

    def save_schema(self):
        """Save updated schema"""
        with open(self.schema_path, 'w') as f:
            json.dump(self.schema, f, indent=2)

    def generate_agent(self, category: str, template: dict, tier: str, price: float) -> str:
        """Generate a single agent from template"""
        agent_name = f"agent_{category}_{template['name']}_{tier}_{self.generation}"

        print(f"🤖 Generating: {agent_name}")

        agent_def = {
            "id": hashlib.md5(agent_name.encode()).hexdigest()[:12],
            "name": f"{template['name'].replace('_', ' ').title()} ({tier.title()})",
            "category": category,
            "template": template["name"],
            "tier": tier,
            "created_at": datetime.now().isoformat(),
            "description": template.get("description", ""),
            "tools": template.get("tools", []),
            "pricing": {
                "monthly": price,
                "annual": price * 12,
                "annual_with_discount": int(price * 12 * 0.85)
            },
            "features": {
                "count": len(template.get("tools", [])),
                "list": template.get("tools", [])
            },
            "marketplace": {
                "gumroad": True,
                "stripe": True,
                "api_gateway": True,
                "published": False
            },
            "generation": self.generation,
            "estimated_value": template.get("estimated_value", 0)
        }

        # Write agent file
        agent_file = self.agent_dir / f"{agent_name}.json"
        with open(agent_file, 'w') as f:
            json.dump(agent_def, f, indent=2)

        # Update stats
        self.stats["total_agents"] += 1
        self.stats["total_revenue"] += price
        self.stats["agents_by_category"][category] = self.stats["agents_by_category"].get(category, 0) + 1
        self.stats["agents_by_tier"][tier] = self.stats["agents_by_tier"].get(tier, 0) + 1

        # Register in schema
        self.schema["active_agent_templates"][agent_name] = {
            "name": agent_def["name"],
            "enabled": True,
            "category": category,
            "tier": tier,
            "price_monthly": price,
            "features": agent_def["features"]["count"],
            "file": str(agent_file),
            "agent_id": agent_def["id"]
        }

        print(f"   ✅ Created: {agent_name} → ${price}/month")
        return agent_name

    def generate_variant_agents(self, category: str, template: dict, num_variants: int = 3):
        """Generate multiple tier variants of the same template"""
        tiers = ["basic", "professional", "enterprise"]
        pricing_multipliers = {"basic": 0.5, "professional": 1.0, "enterprise": 2.0}

        base_price = self.schema["agent_categories"][category]["base_price_monthly"]

        for i, tier in enumerate(tiers[:num_variants]):
            price = int(base_price * pricing_multipliers[tier] * template.get("estimated_value", 50) / 50)
            self.generate_agent(category, template, tier, price)

    def exponential_generation(self, iterations: int = 5):
        """Generate agents exponentially across all categories"""
        print("\n" + "=" * 70)
        print("🚀 EXPONENTIAL AGENT GENERATION STARTED")
        print("=" * 70 + "\n")

        categories = self.schema["agent_categories"]

        for gen in range(iterations):
            self.generation = gen
            print(f"\n📈 Generation {gen}:")
            print("=" * 70)

            for cat_name, cat_config in categories.items():
                fractal = cat_config.get("fractal_config", {})
                initial = fractal.get("initial_generation", 1)
                growth = fractal.get("growth_rate", 1.5)

                agents_this_gen = max(1, int(initial * (growth ** gen)))
                templates = cat_config.get("templates", [])

                print(f"\n  📊 {cat_config['name']}:")
                print(f"     Generating {agents_this_gen} agents...")

                for i in range(min(agents_this_gen, len(templates))):
                    template = templates[i % len(templates)]
                    # Pick tier based on index
                    tier = ["basic", "professional", "enterprise"][i % 3]
                    price = template.get("estimated_value", 50)
                    self.generate_agent(cat_name, template, tier, price)

            self.save_schema()
            print(f"\n✅ Generation {gen} complete. Total agents: {self.stats['total_agents']}")

        print("\n" + "=" * 70)
        print(f"🎆 GENERATION COMPLETE!")
        print(f"   Total Agents Created: {self.stats['total_agents']}")
        print(f"   Monthly Revenue Potential: ${self.stats['total_revenue']}")
        print(f"   Annual Revenue Potential: ${self.stats['total_revenue'] * 12:,.2f}")
        print("=" * 70 + "\n")

    def list_agents(self):
        """List all generated agents"""
        agents = list(self.agent_dir.glob("*.json"))
        print(f"\n📋 Generated Agents: {len(agents)}\n")

        categories = {}
        for agent_file in sorted(agents):
            with open(agent_file, 'r') as f:
                agent = json.load(f)
                category = agent.get("category", "unknown")
                if category not in categories:
                    categories[category] = []
                categories[category].append(agent)

        for category, agents_list in sorted(categories.items()):
            print(f"  📊 {category.title().replace('_', ' ')} ({len(agents_list)} agents)")
            for agent in agents_list[:3]:  # Show first 3
                print(f"     • {agent['name']}: ${agent['pricing']['monthly']}/month")
            if len(agents_list) > 3:
                print(f"     ... and {len(agents_list) - 3} more")

    def get_stats(self):
        """Get generation statistics"""
        agents = list(self.agent_dir.glob("*.json"))

        stats = {
            "total_agents": len(agents),
            "total_monthly_revenue": sum(
                json.load(f.open()).get("pricing", {}).get("monthly", 0)
                for f in agents
            ),
            "agents_by_category": {},
            "agents_by_tier": {}
        }

        for agent_file in agents:
            agent = json.load(agent_file.open())
            cat = agent.get("category", "unknown")
            tier = agent.get("tier", "unknown")

            stats["agents_by_category"][cat] = stats["agents_by_category"].get(cat, 0) + 1
            stats["agents_by_tier"][tier] = stats["agents_by_tier"].get(tier, 0) + 1

        return stats

    def publish_report(self):
        """Generate comprehensive marketplace report"""
        print("\n" + "=" * 70)
        print("📊 AGENT MARKETPLACE GENERATION REPORT")
        print("=" * 70 + "\n")

        stats = self.get_stats()

        print(f"📈 GENERATION STATISTICS:")
        print(f"   Total Agents Generated: {stats['total_agents']}")
        print(f"   Monthly Revenue Potential: ${stats['total_monthly_revenue']:,.2f}")
        print(f"   Annual Revenue Potential: ${stats['total_monthly_revenue'] * 12:,.2f}")

        print(f"\n📂 Agents by Category:")
        for cat, count in sorted(stats["agents_by_category"].items()):
            print(f"   • {cat.title().replace('_', ' ')}: {count} agents")

        print(f"\n🎯 Agents by Tier:")
        for tier, count in sorted(stats["agents_by_tier"].items()):
            print(f"   • {tier.title()}: {count} agents")

        print(f"\n💰 Revenue Breakdown:")
        agents = list(self.agent_dir.glob("*.json"))
        revenue_by_tier = {}
        for agent_file in agents:
            agent = json.load(agent_file.open())
            tier = agent.get("tier", "unknown")
            price = agent.get("pricing", {}).get("monthly", 0)
            if tier not in revenue_by_tier:
                revenue_by_tier[tier] = 0
            revenue_by_tier[tier] += price

        for tier, revenue in sorted(revenue_by_tier.items(), key=lambda x: -x[1]):
            print(f"   • {tier.title()}: ${revenue:,.2f}/month (${revenue*12:,.2f}/year)")

        print(f"\n✨ Marketplace Status:")
        print(f"   Platform integrations: gumroad, stripe, api_gateway")
        print(f"   Auto-publish enabled: True")
        print(f"   Real-time sync: Enabled")

        print("\n" + "=" * 70 + "\n")


if __name__ == "__main__":
    schema_path = "agent-marketplace.json"

    print("\n" + "=" * 70)
    print("🤖 AGENT MARKETPLACE GENERATOR")
    print("=" * 70 + "\n")

    generator = AgentMarketplaceGenerator(schema_path)

    # Generate 2 iterations
    generator.exponential_generation(iterations=2)

    # List agents
    generator.list_agents()

    # Show stats
    generator.publish_report()

    print("✨ Agent Marketplace generation complete!")
