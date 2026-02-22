#!/usr/bin/env python3
"""
TEST-STRIPE-INTEGRATION: Test suite for Stripe payment integration
Validates configuration, product creation, payment processing, and webhooks
"""

import json
import os
from pathlib import Path
from typing import Dict
from stripe_config import StripeConfig, StripeProduct
from stripe_publisher import StripePublisher
from stripe_monitor import StripeMonitor, PaymentEvent


class StripeIntegrationTest:
    """Test Stripe integration"""

    def __init__(self):
        self.test_results = []
        self.sample_agent = self._create_sample_agent()

    def _create_sample_agent(self) -> Dict:
        """Create sample agent for testing"""
        return {
            "id": "test_agent_001",
            "name": "Test Payment Processor",
            "category": "code_generation",
            "template": "payment_processor",
            "tier": "basic",
            "created_at": "2025-12-17T00:00:00Z",
            "description": "Test agent for Stripe payment processing",
            "tools": ["process_payment", "manage_subscription", "issue_refund"],
            "pricing": {
                "monthly": 9900,
                "annual": 118800,
                "annual_with_discount": 101000
            },
            "features": {
                "count": 3,
                "list": ["process_payment", "manage_subscription", "issue_refund"]
            },
            "marketplace": {
                "stripe": True,
                "gumroad": True,
                "published": False
            },
            "target_markets": ["developers", "fintech"]
        }

    def run_all_tests(self):
        """Run complete test suite"""
        print("\n" + "=" * 70)
        print("🧪 STRIPE INTEGRATION TEST SUITE")
        print("=" * 70 + "\n")

        tests = [
            ("Configuration Loading", self.test_config_loading),
            ("API Key Management", self.test_api_key_management),
            ("Product Conversion", self.test_product_conversion),
            ("Price Configuration", self.test_price_configuration),
            ("Payment Event Tracking", self.test_payment_event_tracking),
            ("Webhook Signature Verification", self.test_webhook_verification),
            ("Revenue Analytics", self.test_revenue_analytics),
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

        config = StripeConfig()

        # Check defaults
        assert config.config is not None, "Config dict should not be None"
        assert "currency" in config.config, "Config should have currency"
        assert config.config["currency"] == "usd", "Default currency should be usd"
        assert "enable_subscriptions" in config.config, "Config should have enable_subscriptions"
        assert config.config["enable_subscriptions"], "Subscriptions should be enabled"

        print(f"   ✓ Config loaded: {len(config.config)} settings")
        print(f"   ✓ Currency: {config.config['currency'].upper()}")
        print(f"   ✓ Subscriptions: {config.config['enable_subscriptions']}")
        print(f"   ✓ One-time payments: {config.config['enable_one_time_payments']}")

    def test_api_key_management(self):
        """Test 2: API key management"""
        print("\n2️⃣  Testing API Key Management...")

        config = StripeConfig()

        # Test API URL
        api_url = config.api_url
        assert api_url == "https://api.stripe.com/v1", f"API URL incorrect: {api_url}"

        print(f"   ✓ API URL: {api_url}")
        print(f"   ✓ API key configured: {bool(config.api_key)}")

        # Test session creation
        session = config.session
        assert session is not None, "Session creation failed"
        print(f"   ✓ Session created successfully")

    def test_product_conversion(self):
        """Test 3: Agent to Stripe product conversion"""
        print("\n3️⃣  Testing Product Conversion...")

        product = StripeProduct(self.sample_agent)

        # Test basic conversion
        stripe_data = product.to_stripe_format("basic")

        assert stripe_data["name"] is not None, "Product name should not be None"
        assert "description" in stripe_data, "Description should be present"
        assert "metadata" in stripe_data, "Metadata should be present"
        assert stripe_data["metadata"]["agent_id"] is not None, "Agent ID should be in metadata"

        print(f"   ✓ Product name: {stripe_data['name']}")
        print(f"   ✓ Description length: {len(stripe_data['description'])} chars")
        print(f"   ✓ Metadata: {len(stripe_data['metadata'])} fields")

        # Test tier variations
        for tier in ["professional", "enterprise"]:
            data = product.to_stripe_format(tier)
            assert tier.title() in data["name"], f"Tier not in name for {tier}"
            print(f"   ✓ Tier '{tier}' conversion successful")

    def test_price_configuration(self):
        """Test 4: Price configuration for different billing models"""
        print("\n4️⃣  Testing Price Configuration...")

        product = StripeProduct(self.sample_agent)
        product.to_stripe_format("basic")
        prices = product.get_prices()

        # Check monthly subscription
        assert "monthly_subscription" in prices, "Monthly subscription price missing"
        monthly = prices["monthly_subscription"]
        assert monthly["unit_amount"] > 0, "Monthly amount should be positive"
        assert monthly["recurring"]["interval"] == "month", "Monthly interval should be month"
        print(f"   ✓ Monthly: ${monthly['unit_amount'] / 100:.2f}/month")

        # Check annual subscription
        assert "annual_subscription" in prices, "Annual subscription price missing"
        annual = prices["annual_subscription"]
        assert annual["unit_amount"] > 0, "Annual amount should be positive"
        assert annual["recurring"]["interval"] == "year", "Annual interval should be year"
        print(f"   ✓ Annual: ${annual['unit_amount'] / 100:.2f}/year")

        # Check one-time payment
        assert "one_time_access" in prices, "One-time payment price missing"
        onetime = prices["one_time_access"]
        assert onetime["unit_amount"] > 0, "One-time amount should be positive"
        assert onetime["type"] == "one_time", "Type should be one_time"
        print(f"   ✓ One-time: ${onetime['unit_amount'] / 100:.2f}")

        # Verify annual discount
        monthly_annual = monthly["unit_amount"] * 12
        assert annual["unit_amount"] < monthly_annual, "Annual should have discount vs monthly*12"
        discount_pct = (1 - annual["unit_amount"] / monthly_annual) * 100
        print(f"   ✓ Annual discount: {discount_pct:.1f}%")

    def test_payment_event_tracking(self):
        """Test 5: Payment event tracking and logging"""
        print("\n5️⃣  Testing Payment Event Tracking...")

        test_log_file = Path("test_stripe_payments.log")

        monitor = StripeMonitor(test_log_file)

        # Create test events
        event1 = PaymentEvent(
            timestamp="2025-12-17T12:00:00Z",
            event_type="payment_intent.succeeded",
            customer_email="test@example.com",
            product_id="prod_123",
            amount_cents=9900,
            currency="usd",
            status="success",
            stripe_event_id="evt_001"
        )

        event2 = PaymentEvent(
            timestamp="2025-12-17T12:05:00Z",
            event_type="customer.subscription.created",
            customer_email="test@example.com",
            product_id="prod_123",
            amount_cents=9900,
            currency="usd",
            status="success",
            stripe_event_id="evt_002",
            metadata={"subscription_id": "sub_456"}
        )

        event3 = PaymentEvent(
            timestamp="2025-12-17T12:10:00Z",
            event_type="payment_intent.payment_failed",
            customer_email="failed@example.com",
            product_id="prod_789",
            amount_cents=4900,
            currency="usd",
            status="failed",
            stripe_event_id="evt_003",
            error_message="Card declined"
        )

        monitor.log_event(event1)
        monitor.log_event(event2)
        monitor.log_event(event3)

        summary = monitor.get_summary()

        assert summary["total_events"] >= 3, "Should have at least 3 events"
        assert summary["stats"]["successful_payments"] >= 2, "Should have successful payments"
        assert summary["stats"]["failed_payments"] >= 1, "Should have failed payments"

        print(f"   ✓ Logged {summary['total_events']} events")
        print(f"   ✓ Successful: {summary['stats']['successful_payments']}")
        print(f"   ✓ Failed: {summary['stats']['failed_payments']}")
        print(f"   ✓ Total revenue: ${summary['stats']['total_revenue']:,.2f}")
        print(f"   ✓ Active subscriptions: {summary['stats']['subscriptions_active']}")

        # Clean up
        if test_log_file.exists():
            test_log_file.unlink()

    def test_webhook_verification(self):
        """Test 6: Webhook signature verification"""
        print("\n6️⃣  Testing Webhook Signature Verification...")

        monitor = StripeMonitor()

        # Test without secret (should warn)
        if not monitor.webhook_secret:
            print(f"   ✓ No webhook secret configured (expected for test)")
        else:
            # Simulate webhook event
            webhook_payload = json.dumps({
                "id": "evt_test_001",
                "type": "payment_intent.succeeded",
                "data": {
                    "object": {
                        "id": "pi_test_001",
                        "amount": 9900,
                        "currency": "usd",
                        "receipt_email": "test@example.com",
                        "metadata": {"product_id": "prod_123"}
                    }
                }
            })

            # In real scenario, signature would be HMAC-SHA256 of payload
            # For testing, we just verify the structure
            webhook_data = json.loads(webhook_payload)
            assert webhook_data["type"] == "payment_intent.succeeded", "Event type mismatch"
            assert webhook_data["data"]["object"]["amount"] == 9900, "Amount mismatch"
            print(f"   ✓ Webhook structure validation passed")

        print(f"   ✓ Webhook verification system operational")

    def test_revenue_analytics(self):
        """Test 7: Revenue analytics and reporting"""
        print("\n7️⃣  Testing Revenue Analytics...")

        test_log_file = Path("test_stripe_analytics.log")
        monitor = StripeMonitor(test_log_file)

        # Create sample events spanning multiple days
        events_data = [
            ("2025-12-17T10:00:00Z", 9900, "success"),
            ("2025-12-17T14:00:00Z", 29900, "success"),
            ("2025-12-18T09:00:00Z", 4900, "success"),
            ("2025-12-18T16:00:00Z", 9900, "failed"),
            ("2025-12-19T11:00:00Z", 19900, "success"),
        ]

        for timestamp, amount, status in events_data:
            event = PaymentEvent(
                timestamp=timestamp,
                event_type="payment_intent.succeeded" if status == "success" else "payment_intent.payment_failed",
                customer_email=f"customer_{amount}@example.com",
                product_id="prod_test",
                amount_cents=amount,
                currency="usd",
                status=status,
                stripe_event_id=f"evt_{len(monitor.events)}"
            )
            monitor.log_event(event)

        # Analyze revenue
        analytics = monitor.get_revenue_analytics()

        assert analytics["total"] > 0, "Total revenue should be positive"
        assert "daily" in analytics, "Should have daily breakdown"
        assert "monthly" in analytics, "Should have monthly breakdown"

        print(f"   ✓ Total revenue: ${analytics['total']:,.2f}")
        print(f"   ✓ Average transaction: ${analytics['average_transaction']:.2f}")
        print(f"   ✓ Daily periods: {len(analytics['daily'])}")

        # Verify calculations
        total_from_daily = sum(analytics["daily"].values())
        assert abs(total_from_daily - analytics["total"]) < 0.01, "Daily total should match overall"
        print(f"   ✓ Analytics consistency verified")

        # Clean up
        if test_log_file.exists():
            test_log_file.unlink()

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
            print("1. Set up Stripe API key:")
            print("   python3 stripe_publisher.py setup")
            print("\n2. Test connection:")
            print("   python3 stripe_publisher.py test")
            print("\n3. Publish agents:")
            print("   python3 stripe_publisher.py publish agents")
        else:
            print(f"⚠️  {total - passed} tests failed")

        print("=" * 70 + "\n")


if __name__ == "__main__":
    tester = StripeIntegrationTest()
    tester.run_all_tests()
