#!/usr/bin/env python3
"""
STRIPE-CONFIG: Configuration and credentials management for Stripe API
Handles API keys, product creation, pricing, and secure session management
"""

import os
import json
from pathlib import Path
from typing import Optional, Dict, List
import warnings


class StripeConfig:
    """Manage Stripe API configuration and credentials"""

    def __init__(self):
        self.api_key = self._load_api_key()
        self.api_url = "https://api.stripe.com/v1"
        self.config_file = Path.home() / ".stripe" / "config.json"
        self.config = self._load_config()
        self.session = self._create_session()

    def _create_session(self):
        """Create authenticated requests session"""
        import requests
        session = requests.Session()
        if self.api_key:
            session.headers.update({
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/x-www-form-urlencoded"
            })
        return session

    def _load_api_key(self) -> Optional[str]:
        """Load Stripe API key from environment"""
        api_key = os.getenv("STRIPE_API_KEY")

        if not api_key:
            warnings.warn(
                "⚠️  STRIPE_API_KEY not set. Get it from: https://dashboard.stripe.com/apikeys\n"
                "Set with: export STRIPE_API_KEY='sk_live_...'\n"
                "For testing use: export STRIPE_API_KEY='sk_test_...'",
                UserWarning
            )
            return None

        return api_key

    def _load_config(self) -> Dict:
        """Load user configuration from config file"""
        if self.config_file.exists():
            with open(self.config_file, 'r') as f:
                return json.load(f)

        # Default configuration
        return {
            "currency": "usd",
            "payment_methods": ["card", "bank_account"],
            "enable_subscriptions": True,
            "enable_one_time_payments": True,
            "webhook_signing_secret": "",
            "billing_cycle": {
                "basic": {"interval": "month", "interval_count": 1},
                "professional": {"interval": "month", "interval_count": 1},
                "enterprise": {"interval": "month", "interval_count": 1}
            },
            "retry_policy": {
                "max_retries": 3,
                "retry_delay_seconds": 5
            },
            "webhook_events": [
                "payment_intent.succeeded",
                "payment_intent.payment_failed",
                "customer.subscription.created",
                "customer.subscription.updated",
                "customer.subscription.deleted",
                "invoice.paid",
                "invoice.payment_failed"
            ]
        }

    def save_config(self):
        """Save configuration to file"""
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=2)
        print(f"✅ Configuration saved to {self.config_file}")

    def validate(self) -> bool:
        """Validate configuration"""
        if not self.api_key:
            print("❌ STRIPE_API_KEY not set")
            return False

        if not self.api_key.startswith(("sk_live_", "sk_test_")):
            print("⚠️  API key format may be incorrect (should start with sk_live_ or sk_test_)")
            return False

        print("✅ Configuration valid")
        return True

    @staticmethod
    def setup_interactive():
        """Interactive setup wizard"""
        print("\n" + "=" * 70)
        print("🔧 STRIPE SETUP WIZARD")
        print("=" * 70 + "\n")

        print("1. Get your Stripe API key:")
        print("   Visit: https://dashboard.stripe.com/apikeys")
        print("   Copy the SECRET KEY (starts with sk_live_ or sk_test_)")
        print("   For testing, use sk_test_ key\n")

        api_key = input("Enter your Stripe SECRET API key: ").strip()

        if not api_key:
            print("❌ No API key provided")
            return False

        if not api_key.startswith(("sk_live_", "sk_test_")):
            print("⚠️  Warning: API key doesn't look correct (should start with sk_live_ or sk_test_)")
            confirm = input("Continue anyway? (y/n): ").strip().lower()
            if confirm != 'y':
                return False

        os.environ["STRIPE_API_KEY"] = api_key

        # Test API
        print("\n📡 Testing API connection...")
        from stripe_publisher import StripePublisher
        publisher = StripePublisher()

        if publisher.test_connection():
            print("✅ API connection successful!")

            # Get webhook signing secret
            print("\n2. Get your Webhook Signing Secret (optional):")
            print("   Visit: https://dashboard.stripe.com/webhooks")
            print("   Create endpoint or use existing one")
            print("   Copy the 'Signing secret' (starts with whsec_)\n")

            webhook_secret = input("Enter webhook signing secret (or press Enter to skip): ").strip()

            # Save for future use
            save_local = input("\nSave API key locally? (y/n): ").strip().lower() == 'y'
            if save_local:
                config_dir = Path.home() / ".stripe"
                config_dir.mkdir(parents=True, exist_ok=True)

                with open(config_dir / "api_key", 'w') as f:
                    f.write(api_key)
                os.chmod(config_dir / "api_key", 0o600)

                if webhook_secret:
                    with open(config_dir / "webhook_secret", 'w') as f:
                        f.write(webhook_secret)
                    os.chmod(config_dir / "webhook_secret", 0o600)

                print("✅ Credentials saved (files protected with 0600 permissions)")

            return True
        else:
            print("❌ API connection failed")
            return False


class StripeProduct:
    """Represent a Stripe product with pricing"""

    def __init__(self, agent_data: Dict):
        self.agent_data = agent_data
        self.stripe_product = None
        self.stripe_prices = {}

    def to_stripe_format(self, tier: str = "basic") -> Dict:
        """Convert agent to Stripe product format"""
        agent = self.agent_data

        name = agent.get("name", "Agent")
        if tier != "basic":
            name += f" ({tier.title()})"

        description = self._create_description(agent, tier)
        pricing = agent.get("pricing", {})

        # Stripe expects amounts in cents
        monthly_cents = pricing.get("monthly", 0)

        self.stripe_product = {
            "name": name,
            "description": description,
            "metadata": {
                "agent_id": agent.get("id"),
                "category": agent.get("category"),
                "tier": tier,
                "template": agent.get("template"),
                "created_at": agent.get("created_at"),
                "features": json.dumps(agent.get("features", {}))
            },
            "images": [],
            "type": "service"
        }

        # Create price objects for different billing modes
        # Annual discount: 15% off (equivalent to 2 months free)
        annual_cents = int(monthly_cents * 12 * 0.85)

        self.stripe_prices = {
            "monthly_subscription": {
                "unit_amount": monthly_cents,
                "currency": "usd",
                "recurring": {
                    "interval": "month",
                    "interval_count": 1
                },
                "type": "recurring",
                "billing_scheme": "per_unit"
            },
            "annual_subscription": {
                "unit_amount": annual_cents,
                "currency": "usd",
                "recurring": {
                    "interval": "year",
                    "interval_count": 1
                },
                "type": "recurring",
                "billing_scheme": "per_unit"
            },
            "one_time_access": {
                "unit_amount": int(monthly_cents * 0.5),  # 50% of monthly for one-time
                "currency": "usd",
                "type": "one_time"
            }
        }

        return self.stripe_product

    @staticmethod
    def _create_description(agent: Dict, tier: str) -> str:
        """Generate product description for Stripe"""
        template = agent.get("template", "").replace("_", " ").title()
        category = agent.get("category", "").replace("_", " ").title()
        desc = agent.get("description", "AI agent for various tasks")

        tools = agent.get("tools", [])
        tools_str = ", ".join(tools[:3]) if tools else "Multiple AI capabilities"

        parts = [
            f"{category} Agent - {tier.upper()} Tier",
            f"",
            f"{desc}",
            f"",
            f"Capabilities:",
            f"• {tools_str}",
            f"",
            f"What you get:",
            f"✓ AI agent for {category}",
            f"✓ {len(tools)} specialized tools",
            f"✓ Monthly updates and improvements",
            f"✓ Priority support and documentation",
            f"",
            f"Perfect for: {', '.join(agent.get('target_markets', ['All users'])[:2])}"
        ]

        return "\n".join(parts)

    def get_product_data(self) -> Dict:
        """Get formatted product data"""
        return self.stripe_product

    def get_prices(self) -> Dict:
        """Get price configurations"""
        return self.stripe_prices


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--setup":
        StripeConfig.setup_interactive()
    else:
        config = StripeConfig()
        if config.validate():
            print(f"\n✅ Stripe configuration ready!")
            print(f"   API URL: {config.api_url}")
            print(f"   Currency: {config.config.get('currency', 'usd').upper()}")
            print(f"   Subscriptions: {config.config.get('enable_subscriptions', True)}")
            print(f"   One-Time Payments: {config.config.get('enable_one_time_payments', True)}")
        else:
            print("❌ Configuration validation failed")
            sys.exit(1)
