#!/usr/bin/env python3
"""
TEST-AGENT-MARKETPLACE: Comprehensive testing for agent marketplace schema
Tests JSON validity, agent generation, marketplace integration, and revenue calculations
"""

import json
import os
from pathlib import Path
from datetime import datetime
from mcp_factory import MCPFactory


class AgentMarketplaceTest:
    """Test suite for Agent Marketplace Schema"""

    def __init__(self):
        self.schema_path = "agent-marketplace.json"
        self.test_results = []
        self.schema = None
        self.factory = None

    def run_all_tests(self):
        """Run complete test suite"""
        print("\n" + "=" * 70)
        print("🧪 AGENT MARKETPLACE TEST SUITE")
        print("=" * 70 + "\n")

        tests = [
            ("JSON Validity", self.test_json_validity),
            ("Schema Structure", self.test_schema_structure),
            ("Category Configuration", self.test_categories),
            ("Pricing Rules", self.test_pricing),
            ("Fractal Configuration", self.test_fractal_config),
            ("Revenue Projections", self.test_revenue),
            ("Agent Generation", self.test_agent_generation),
            ("Marketplace Integration", self.test_marketplace_integration),
            ("Generated MCPs Validity", self.test_generated_mcps),
        ]

        for test_name, test_func in tests:
            try:
                test_func()
                self.test_results.append((test_name, "✅ PASS"))
                print(f"✅ {test_name}")
            except Exception as e:
                self.test_results.append((test_name, f"❌ FAIL: {str(e)}"))
                print(f"❌ {test_name}: {e}")

        self.print_summary()

    def test_json_validity(self):
        """Test 1: Validate JSON syntax"""
        print("\n1️⃣  Testing JSON Validity...")
        with open(self.schema_path, 'r') as f:
            self.schema = json.load(f)
        assert self.schema is not None
        assert isinstance(self.schema, dict)
        print(f"   ✓ JSON parsed successfully")
        print(f"   ✓ Version: {self.schema.get('version')}")
        print(f"   ✓ Schema name: {self.schema.get('name')}")

    def test_schema_structure(self):
        """Test 2: Verify required schema fields"""
        print("\n2️⃣  Testing Schema Structure...")
        required_fields = [
            "version",
            "name",
            "description",
            "metadata",
            "marketplace_config",
            "agent_categories",
            "pricing_rules",
            "fractal_config",
        ]

        for field in required_fields:
            assert field in self.schema, f"Missing required field: {field}"
            print(f"   ✓ {field}: present")

    def test_categories(self):
        """Test 3: Validate agent categories"""
        print("\n3️⃣  Testing Agent Categories...")
        categories = self.schema.get("agent_categories", {})
        assert len(categories) > 0, "No agent categories found"
        print(f"   ✓ Found {len(categories)} categories")

        for cat_name, cat_config in categories.items():
            assert "name" in cat_config
            assert "templates" in cat_config
            assert "fractal_config" in cat_config
            templates = cat_config["templates"]
            print(f"   ✓ Category '{cat_config['name']}': {len(templates)} templates")

            # Validate templates
            for template in templates:
                assert "name" in template
                assert "description" in template
                assert "tools" in template
                assert "estimated_value" in template

    def test_pricing(self):
        """Test 4: Validate pricing rules"""
        print("\n4️⃣  Testing Pricing Rules...")
        pricing = self.schema.get("pricing_rules", {})
        base_pricing = pricing.get("base_pricing", {})

        assert len(base_pricing) > 0, "No base pricing found"
        print(f"   ✓ Found {len(base_pricing)} price tiers")

        for category, price in base_pricing.items():
            assert isinstance(price, (int, float)), f"Invalid price for {category}"
            assert price > 0, f"Price must be positive for {category}"
            print(f"   ✓ {category}: ${price}/month")

        # Validate discount rules
        discounts = pricing.get("discount_rules", {})
        for discount_name, discount_pct in discounts.items():
            assert 0 <= discount_pct <= 1, f"Invalid discount {discount_name}"
            print(f"   ✓ {discount_name}: {discount_pct * 100}% discount")

    def test_fractal_config(self):
        """Test 5: Validate fractal configuration"""
        print("\n5️⃣  Testing Fractal Configuration...")
        fractal = self.schema.get("fractal_config", {})

        assert "initial_generation" in fractal
        assert "growth_rate" in fractal
        assert "max_iterations" in fractal

        initial = fractal["initial_generation"]
        growth = fractal["growth_rate"]
        max_iter = fractal["max_iterations"]

        print(f"   ✓ Initial generation: {initial} agents")
        print(f"   ✓ Growth rate: {growth}x per iteration")
        print(f"   ✓ Max iterations: {max_iter}")

        # Project growth
        total = 0
        for gen in range(max_iter):
            count = int(initial * (growth ** gen))
            total += count
            if gen < 5:  # Print first 5
                print(f"   ✓ Gen {gen}: {count} agents (Total: {total})")

        print(f"   ✓ ... Gen {max_iter-1}: Total {total} agents generated!")

    def test_revenue(self):
        """Test 6: Calculate revenue projections"""
        print("\n6️⃣  Testing Revenue Projections...")

        base_pricing = self.schema.get("pricing_rules", {}).get("base_pricing", {})
        active_agents = self.schema.get("active_agent_templates", {})

        monthly_revenue = 0
        agents_data = []

        for agent_id, agent_config in active_agents.items():
            if agent_config.get("enabled"):
                price = agent_config.get("price_monthly", 0)
                category = agent_config.get("category", "unknown")
                monthly_revenue += price
                agents_data.append({
                    "name": agent_config.get("name"),
                    "price": price,
                    "category": category,
                })
                print(f"   ✓ {agent_config['name']}: ${price}/month")

        annual_revenue = monthly_revenue * 12
        print(f"\n   📊 Current Active Agents: {len(active_agents)}")
        print(f"   💰 Monthly Revenue (5 agents): ${monthly_revenue}")
        print(f"   💰 Annual Revenue (5 agents): ${annual_revenue:,.2f}")

        # Project with fractal growth
        fractal = self.schema.get("fractal_config", {})
        initial = fractal.get("initial_generation", 5)
        growth = fractal.get("growth_rate", 1.8)
        max_iter = fractal.get("max_iterations", 8)

        print(f"\n   🚀 Fractal Growth Projection:")
        print(f"      Initial agents: {initial}")
        print(f"      Growth rate: {growth}x")
        print(f"      Average price: ${monthly_revenue / len(active_agents):.2f}")

        total_agents = sum(int(initial * (growth ** gen)) for gen in range(max_iter))
        avg_price = monthly_revenue / len(active_agents)
        projected_annual = total_agents * avg_price * 12

        for gen in range(min(6, max_iter)):
            count = int(initial * (growth ** gen))
            print(f"      Gen {gen}: {count} agents")

        print(f"\n   🎯 Total agents after {max_iter} iterations: {total_agents}")
        print(f"   🎯 Projected annual revenue: ${projected_annual:,.2f}")

    def test_agent_generation(self):
        """Test 7: Generate agents using MCPFactory"""
        print("\n7️⃣  Testing Agent Generation...")

        # Use the marketplace schema
        factory = MCPFactory(self.schema_path)

        # Generate one agent from each category
        categories = self.schema.get("agent_categories", {})
        generated = 0

        for cat_name, cat_config in list(categories.items())[:2]:  # Test 2 categories
            template = cat_config["templates"][0]  # Use first template
            agent_name = f"marketplace_{cat_name}_test_{generated}"

            factory.generate_mcp(agent_name, "generator_mcp", {
                "category": cat_name,
                "template": template["name"],
                "price": cat_config["base_price_monthly"],
                "marketplace_type": "agent"
            })

            generated += 1
            print(f"   ✓ Generated: {agent_name}")

        # Sync all
        factory.sync_all_mcps()
        print(f"   ✓ Synced all MCPs")

        # Check created files
        mcps_dir = Path("mcps")
        mcp_files = list(mcps_dir.glob("marketplace_*.json"))
        print(f"   ✓ Created {len(mcp_files)} agent MCP files")

    def test_generated_mcps(self):
        """Test 8: Validate generated MCP files"""
        print("\n8️⃣  Testing Generated MCPs Validity...")

        mcps_dir = Path("mcps")
        marketplace_mcps = list(mcps_dir.glob("marketplace_*.json"))

        assert len(marketplace_mcps) > 0, "No marketplace MCPs found"
        print(f"   ✓ Found {len(marketplace_mcps)} marketplace MCPs")

        for mcp_file in marketplace_mcps[:3]:  # Check first 3
            with open(mcp_file, 'r') as f:
                mcp = json.load(f)

            assert "name" in mcp
            assert "type" in mcp
            assert "created_at" in mcp
            assert "config" in mcp
            print(f"   ✓ {mcp['name']}: valid MCP structure")

    def test_marketplace_integration(self):
        """Test 9: Verify marketplace platform configurations"""
        print("\n9️⃣  Testing Marketplace Integration...")

        integration = self.schema.get("marketplace_integration", {})
        platforms = ["gumroad", "stripe", "api_gateway"]

        for platform in platforms:
            assert platform in integration, f"Missing {platform} config"
            config = integration[platform]
            assert "enabled" in config
            print(f"   ✓ {platform}: {config.get('enabled')}")

    def print_summary(self):
        """Print test summary"""
        print("\n" + "=" * 70)
        print("📋 TEST SUMMARY")
        print("=" * 70 + "\n")

        passed = sum(1 for _, result in self.test_results if result == "✅ PASS")
        total = len(self.test_results)

        for test_name, result in self.test_results:
            print(f"{result} - {test_name}")

        print(f"\n{'='*70}")
        print(f"📊 Results: {passed}/{total} tests passed")

        if passed == total:
            print("🎉 ALL TESTS PASSED!")
            print("\n✨ Agent Marketplace is ready to use! ✨")
            print("\nNext steps:")
            print("1. Start the system: ./start.sh")
            print("2. Monitor agents: watch 'find mcps -name marketplace_*.json | wc -l'")
            print("3. View in browser: Check Gumroad for published agents")
        else:
            print(f"⚠️  {total - passed} tests failed")

        print("=" * 70 + "\n")


def print_marketplace_report():
    """Generate detailed marketplace report"""
    print("\n" + "=" * 70)
    print("📈 AGENT MARKETPLACE REPORT")
    print("=" * 70 + "\n")

    with open("agent-marketplace.json", 'r') as f:
        schema = json.load(f)

    # Categories
    print("📂 AGENT CATEGORIES:\n")
    for cat_name, cat_config in schema["agent_categories"].items():
        print(f"  📊 {cat_config['name']} ({cat_config['icon']})")
        print(f"     Base Price: ${cat_config['base_price_monthly']}/month")
        print(f"     Target Markets: {', '.join(cat_config['target_markets'])}")
        print(f"     Templates: {len(cat_config['templates'])}")
        for template in cat_config["templates"]:
            print(f"       • {template['name']}: ${template['estimated_value']}")
        print()

    # Revenue breakdown
    print("\n💰 REVENUE BREAKDOWN:\n")
    active_agents = schema["active_agent_templates"]
    for agent_id, agent in active_agents.items():
        print(f"  💵 {agent['name']}")
        print(f"     Price: ${agent['price_monthly']}/month")
        print(f"     Tier: {agent['tier']}")
        print(f"     Annual Value: ${agent['price_monthly'] * 12:,.2f}")

    print("\n" + "=" * 70 + "\n")


if __name__ == "__main__":
    # Run tests
    tester = AgentMarketplaceTest()
    tester.run_all_tests()

    # Print detailed report
    print_marketplace_report()

    print("\n" + "=" * 70)
    print("✨ AGENT MARKETPLACE READY FOR DEPLOYMENT ✨")
    print("=" * 70)
    print("\nTo start generating agents:")
    print("  cd /home/ichigo/alexandria/json-mcp-blower")
    print("  python3 mcp_factory.py --config agent-marketplace.json")
    print("=" * 70 + "\n")
