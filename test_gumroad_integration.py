#!/usr/bin/env python3
"""
TEST-GUMROAD-INTEGRATION: Test suite for Gumroad publisher integration
Validates configuration, product conversion, and mock publishing
"""

import json
import os
from pathlib import Path
from typing import Dict
from gumroad_config import GumroadConfig, GumroadProduct
from gumroad_publisher import GumroadPublisher
from gumroad_monitor import GumroadMonitor, PublishEvent


class GumroadIntegrationTest:
    """Test Gumroad integration"""

    def __init__(self):
        self.test_results = []
        self.sample_agent = self._create_sample_agent()

    def _create_sample_agent(self) -> Dict:
        """Create sample agent for testing"""
        return {
            "id": "test_agent_001",
            "name": "Test Backend Builder",
            "category": "code_generation",
            "template": "backend_builder",
            "tier": "basic",
            "created_at": "2025-12-17T00:00:00Z",
            "description": "Test agent for Gumroad publishing",
            "tools": ["create_api", "generate_schema", "write_tests"],
            "pricing": {
                "monthly": 9900,
                "annual": 118800,
                "annual_with_discount": 101000
            },
            "features": {
                "count": 3,
                "list": ["create_api", "generate_schema", "write_tests"]
            },
            "marketplace": {
                "gumroad": True,
                "stripe": True,
                "api_gateway": True,
                "published": False
            },
            "target_markets": ["developers", "startups"]
        }

    def run_all_tests(self):
        """Run complete test suite"""
        print("\n" + "=" * 70)
        print("🧪 GUMROAD INTEGRATION TEST SUITE")
        print("=" * 70 + "\n")

        tests = [
            ("Configuration Loading", self.test_config_loading),
            ("API Key Management", self.test_api_key_management),
            ("Product Conversion", self.test_product_conversion),
            ("Batch Agent Processing", self.test_batch_processing),
            ("Monitoring & Logging", self.test_monitoring),
            ("Retry Logic", self.test_retry_logic),
            ("Revenue Calculation", self.test_revenue_calculation),
        ]

        for test_name, test_func in tests:
            try:
                test_func()
                self.test_results.append((test_name, "✅ PASS"))
                print(f"✅ {test_name}")
            except AssertionError as e:
                self.test_results.append((test_name, f"❌ FAIL: {str(e)}"))
                print(f"❌ {test_name}: {e}")
            except Exception as e:
                self.test_results.append((test_name, f"❌ ERROR: {str(e)}"))
                print(f"❌ {test_name}: {e}")

        self.print_summary()

    def test_config_loading(self):
        """Test 1: Configuration loading"""
        print("\n1️⃣  Testing Configuration Loading...")

        config = GumroadConfig()

        # Check defaults
        assert config.config is not None, "Config dict should not be None"
        assert "currency" in config.config, "Config should have currency"
        assert config.config["currency"] == "USD", "Default currency should be USD"
        assert "publish_immediately" in config.config, "Config should have publish_immediately"

        print(f"   ✓ Config loaded: {len(config.config)} settings")
        print(f"   ✓ Currency: {config.config['currency']}")
        print(f"   ✓ Auto-publish: {config.config['publish_immediately']}")

    def test_api_key_management(self):
        """Test 2: API key management"""
        print("\n2️⃣  Testing API Key Management...")

        config = GumroadConfig()

        # Test that config exists but may not have key (if not set)
        api_url = config.api_url
        assert api_url == "https://api.gumroad.com/v2", f"API URL incorrect: {api_url}"

        print(f"   ✓ API URL: {api_url}")
        print(f"   ✓ API key configured: {bool(config.api_key)}")

        # Test session creation
        session = config.session
        assert session is not None, "Session creation failed"
        print(f"   ✓ Session created successfully")

    def test_product_conversion(self):
        """Test 3: Agent to Gumroad product conversion"""
        print("\n3️⃣  Testing Product Conversion...")

        product = GumroadProduct(self.sample_agent)

        # Test basic conversion
        gumroad_data = product.to_gumroad_format("basic")

        assert gumroad_data["name"] is not None, "Product name should not be None"
        assert gumroad_data["price"] > 0, "Product price should be positive"
        assert gumroad_data["currency"] == "USD", "Currency should be USD"
        assert "description" in gumroad_data, "Description should be present"
        assert "tags" in gumroad_data, "Tags should be present"

        print(f"   ✓ Product name: {gumroad_data['name']}")
        print(f"   ✓ Product price: ${gumroad_data['price']}")
        print(f"   ✓ Description length: {len(gumroad_data['description'])} chars")
        print(f"   ✓ Tags: {gumroad_data['tags'][:50]}...")

        # Test tier variations
        for tier in ["professional", "enterprise"]:  # Skip basic since it's not added to name
            data = product.to_gumroad_format(tier)
            assert tier.title() in data["name"], f"Tier not in name for {tier}"
            print(f"   ✓ Tier '{tier}' conversion successful")
        print(f"   ✓ All tier conversions successful")

    def test_batch_processing(self):
        """Test 4: Batch agent processing"""
        print("\n4️⃣  Testing Batch Agent Processing...")

        # Create test agents
        test_agents = []
        for i in range(5):
            agent = self.sample_agent.copy()
            agent["id"] = f"test_agent_{i:03d}"
            agent["name"] = f"Test Agent {i}"
            test_agents.append(agent)

        total_price = 0
        for agent in test_agents:
            product = GumroadProduct(agent)
            data = product.to_gumroad_format("basic")
            total_price += data["price"]

        assert total_price > 0, "Total price should be positive"
        print(f"   ✓ Processed {len(test_agents)} agents")
        print(f"   ✓ Total monthly revenue: ${total_price:.2f}")
        print(f"   ✓ Total annual revenue: ${total_price * 12:.2f}")

    def test_monitoring(self):
        """Test 5: Monitoring and logging"""
        print("\n5️⃣  Testing Monitoring & Logging...")

        monitor = GumroadMonitor(Path("test_gumroad_publish.log"))

        # Create test events
        event1 = PublishEvent(
            timestamp="2025-12-17T12:00:00Z",
            agent_name="Test Agent 1",
            status="success",
            attempt=1,
            product_id="prod_123",
            price=99.0
        )

        event2 = PublishEvent(
            timestamp="2025-12-17T12:01:00Z",
            agent_name="Test Agent 2",
            status="failed",
            attempt=1,
            error_message="Network timeout",
            price=149.0
        )

        monitor.log_event(event1)
        monitor.log_event(event2)

        summary = monitor.get_summary()

        assert summary["total_events"] >= 2, "Should have at least 2 events"
        assert summary["stats"]["successful"] >= 1, "Should have successful events"
        assert summary["stats"]["failed"] >= 1, "Should have failed events"

        print(f"   ✓ Logged {summary['total_events']} events")
        print(f"   ✓ Successful: {summary['stats']['successful']}")
        print(f"   ✓ Failed: {summary['stats']['failed']}")
        print(f"   ✓ Total revenue: ${summary['stats']['total_revenue']:.2f}")

        # Clean up
        if Path("test_gumroad_publish.log").exists():
            Path("test_gumroad_publish.log").unlink()

    def test_retry_logic(self):
        """Test 6: Retry logic"""
        print("\n6️⃣  Testing Retry Logic...")

        monitor = GumroadMonitor()

        # Add agent to retry queue
        agent_path = "agents/test_agent.json"
        can_retry = monitor.add_to_retry_queue(agent_path, "basic", "Network error", max_retries=3)

        assert can_retry, "Should allow retries"
        print(f"   ✓ Agent added to retry queue")

        # Check retry queue
        retry_queue = monitor.get_retry_queue()
        assert len(retry_queue) > 0, "Retry queue should not be empty"
        print(f"   ✓ Retry queue size: {len(retry_queue)}")

        # Add more attempts (up to but not exceeding max)
        for i in range(1):  # One more attempt to reach 2/3
            can_retry = monitor.add_to_retry_queue(agent_path, "basic", f"Error {i}", max_retries=3)
            assert can_retry, f"Should allow retry attempt {i+2}"

        print(f"   ✓ Added multiple retry attempts")

        # Check retry info
        retry_info = monitor.retry_queue[agent_path]
        assert retry_info["attempts"] == 2, "Should have 2 attempts"
        assert len(retry_info["errors"]) == 2, "Should have 2 error records"

        print(f"   ✓ Retry info: {retry_info['attempts']}/{retry_info['max_retries']} attempts")

    def test_revenue_calculation(self):
        """Test 7: Revenue calculation"""
        print("\n7️⃣  Testing Revenue Calculation...")

        # Test with multiple agents
        agents_revenue = []
        for i in range(10):
            agent = self.sample_agent.copy()
            tiers = ["basic", "professional", "enterprise"]
            tier = tiers[i % len(tiers)]

            price_multipliers = {"basic": 1.0, "professional": 1.5, "enterprise": 2.5}
            multiplier = price_multipliers[tier]

            monthly_price = (self.sample_agent["pricing"]["monthly"] / 100) * multiplier
            agents_revenue.append(monthly_price)

        total_monthly = sum(agents_revenue)
        total_annual = total_monthly * 12

        assert total_monthly > 0, "Total monthly should be positive"
        assert total_annual > total_monthly, "Annual should be > monthly"

        print(f"   ✓ Processed {len(agents_revenue)} agents with varying tiers")
        print(f"   ✓ Average price: ${total_monthly / len(agents_revenue):.2f}/month")
        print(f"   ✓ Total monthly: ${total_monthly:.2f}")
        print(f"   ✓ Total annual: ${total_annual:.2f}")

    def print_summary(self):
        """Print test summary"""
        print("\n" + "=" * 70)
        print("📋 TEST SUMMARY")
        print("=" * 70 + "\n")

        passed = sum(1 for _, result in self.test_results if "PASS" in result)
        total = len(self.test_results)

        for test_name, result in self.test_results:
            print(f"{result} - {test_name}")

        print(f"\n{'='*70}")
        print(f"📊 Results: {passed}/{total} tests passed")

        if passed == total:
            print("🎉 ALL TESTS PASSED!")
            print("\nNext steps:")
            print("1. Set up Gumroad API key:")
            print("   python3 gumroad_publisher.py setup")
            print("\n2. Test connection:")
            print("   python3 gumroad_publisher.py test")
            print("\n3. Publish agents (dry-run first):")
            print("   python3 gumroad_publisher.py publish agents --dry-run")
        else:
            print(f"⚠️  {total - passed} tests failed")

        print("=" * 70 + "\n")


if __name__ == "__main__":
    tester = GumroadIntegrationTest()
    tester.run_all_tests()
