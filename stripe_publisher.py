#!/usr/bin/env python3
"""
STRIPE-PUBLISHER: Publish agents to Stripe as products with pricing and subscriptions
Handles product creation, pricing, payment intents, and customer management
"""

import json
import time
from pathlib import Path
from typing import Dict, Tuple, List, Optional
from datetime import datetime
import logging

from stripe_config import StripeConfig, StripeProduct

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class StripePublisher:
    """Publish agents to Stripe and manage payments"""

    def __init__(self):
        self.config = StripeConfig()
        self.products_map = {}  # Map agent_id -> stripe_product_id
        self.prices_map = {}    # Map agent_id -> {tier -> prices}
        self.customers_map = {} # Map customer_email -> stripe_customer_id
        self.session = self.config.session
        self.api_url = self.config.api_url
        self.rate_limit_delay = 0.1  # Seconds between API calls

    def test_connection(self) -> bool:
        """Test Stripe API connection"""
        try:
            response = self.session.get(f"{self.api_url}/account")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Connected to Stripe!")
                print(f"   Account: {data.get('email', 'Unknown')}")
                print(f"   Country: {data.get('country', 'Unknown')}")
                return True
            else:
                print(f"❌ Connection failed: {response.status_code}")
                print(f"   {response.text}")
                return False
        except Exception as e:
            print(f"❌ Connection error: {e}")
            return False

    def create_product(self, agent_data: Dict, tier: str = "basic", dry_run: bool = False) -> Tuple[bool, str]:
        """Create a Stripe product from agent data"""
        try:
            product = StripeProduct(agent_data)
            product_data = product.to_stripe_format(tier)

            agent_id = agent_data.get("id")
            agent_name = product_data.get("name")

            if dry_run:
                logger.info(f"[DRY-RUN] Would create product: {agent_name}")
                return True, f"dry_run_product_{agent_id}"

            # Create product in Stripe
            payload = {
                "name": product_data["name"],
                "description": product_data["description"],
                "type": product_data.get("type", "service"),
                "metadata[agent_id]": agent_id,
                "metadata[tier]": tier,
                "metadata[category]": product_data["metadata"]["category"],
            }

            response = self.session.post(f"{self.api_url}/products", data=payload)
            time.sleep(self.rate_limit_delay)

            if response.status_code == 200:
                stripe_product = response.json()
                product_id = stripe_product["id"]
                self.products_map[agent_id] = product_id

                logger.info(f"✅ Created product: {agent_name} (ID: {product_id})")
                return True, product_id
            else:
                error = response.json().get("error", {}).get("message", response.text)
                logger.error(f"❌ Failed to create product: {error}")
                return False, error

        except Exception as e:
            logger.error(f"Exception creating product: {e}")
            return False, str(e)

    def create_prices(self, product_id: str, agent_data: Dict, tier: str = "basic", dry_run: bool = False) -> Tuple[bool, Dict]:
        """Create prices for a product (monthly, annual, one-time)"""
        try:
            product = StripeProduct(agent_data)
            product.to_stripe_format(tier)
            prices = product.get_prices()

            price_ids = {}

            if dry_run:
                logger.info(f"[DRY-RUN] Would create prices for product: {product_id}")
                for price_type in prices.keys():
                    price_ids[price_type] = f"dry_run_price_{price_type}"
                return True, price_ids

            for price_type, price_config in prices.items():
                payload = {
                    "product": product_id,
                    "unit_amount": price_config["unit_amount"],
                    "currency": price_config["currency"],
                    "type": price_config["type"],
                }

                if price_config["type"] == "recurring":
                    payload["recurring[interval]"] = price_config["recurring"]["interval"]
                    payload["recurring[interval_count]"] = price_config["recurring"]["interval_count"]

                response = self.session.post(f"{self.api_url}/prices", data=payload)
                time.sleep(self.rate_limit_delay)

                if response.status_code == 200:
                    price_obj = response.json()
                    price_ids[price_type] = price_obj["id"]
                    logger.info(f"   ✓ Created {price_type} price: {price_obj['id']}")
                else:
                    error = response.json().get("error", {}).get("message", response.text)
                    logger.error(f"   ❌ Failed to create {price_type} price: {error}")

            if price_ids:
                agent_id = agent_data.get("id")
                if agent_id not in self.prices_map:
                    self.prices_map[agent_id] = {}
                self.prices_map[agent_id][tier] = price_ids
                return True, price_ids
            else:
                return False, {}

        except Exception as e:
            logger.error(f"Exception creating prices: {e}")
            return False, {}

    def publish_agent(self, agent_path: Path, tier: str = "basic", dry_run: bool = False) -> Tuple[bool, str]:
        """Publish a single agent to Stripe"""
        try:
            with open(agent_path) as f:
                agent_data = json.load(f)

            agent_id = agent_data.get("id")
            agent_name = agent_data.get("name")

            # Create product
            success, product_id = self.create_product(agent_data, tier, dry_run)
            if not success:
                return False, product_id

            # Create prices
            success, prices = self.create_prices(product_id, agent_data, tier, dry_run)
            if not success:
                return False, "Failed to create prices"

            logger.info(f"✅ Published agent: {agent_name}")
            return True, product_id

        except Exception as e:
            logger.error(f"Error publishing agent {agent_path}: {e}")
            return False, str(e)

    def batch_publish(self, agents_dir: Path, tiers: List[str] = None, dry_run: bool = False) -> Dict:
        """Publish multiple agents to Stripe"""
        if tiers is None:
            tiers = ["basic"]

        stats = {
            "published": 0,
            "failed": 0,
            "skipped": 0,
            "total_revenue": 0.0,
            "products": []
        }

        agent_files = sorted(agents_dir.glob("agent_*.json"))

        if not agent_files:
            logger.warning(f"No agent files found in {agents_dir}")
            return stats

        print(f"\n📦 Publishing {len(agent_files)} agents to Stripe\n")

        for agent_file in agent_files:
            try:
                with open(agent_file) as f:
                    agent_data = json.load(f)

                agent_name = agent_data.get("name", "Unknown")
                pricing = agent_data.get("pricing", {})
                monthly_price = pricing.get("monthly", 0) / 100  # Convert cents to dollars

                # Publish with basic tier (can expand to multiple tiers)
                success, product_id = self.publish_agent(agent_file, tier="basic", dry_run=dry_run)

                if success:
                    stats["published"] += 1
                    stats["total_revenue"] += monthly_price * 12  # Annual revenue
                    stats["products"].append({
                        "agent_id": agent_data.get("id"),
                        "name": agent_name,
                        "stripe_product_id": product_id,
                        "monthly_price": monthly_price
                    })
                    print(f"✅ {agent_name}")
                else:
                    stats["failed"] += 1
                    print(f"❌ {agent_name}: {product_id}")

            except Exception as e:
                stats["skipped"] += 1
                logger.error(f"Error processing {agent_file}: {e}")

        print(f"\n📊 Publishing Summary:")
        print(f"   Published: {stats['published']}")
        print(f"   Failed: {stats['failed']}")
        print(f"   Skipped: {stats['skipped']}")
        print(f"   Total Annual Revenue: ${stats['total_revenue']:,.2f}\n")

        return stats

    def publish_all_agents(self, agents_dir: Path, dry_run: bool = False) -> Dict:
        """Publish all agents in directory"""
        return self.batch_publish(agents_dir, tiers=["basic"], dry_run=dry_run)

    def create_customer(self, email: str, name: str = "", dry_run: bool = False) -> Tuple[bool, str]:
        """Create a Stripe customer"""
        try:
            if email in self.customers_map:
                return True, self.customers_map[email]

            if dry_run:
                customer_id = f"dry_run_cus_{email.split('@')[0]}"
                self.customers_map[email] = customer_id
                return True, customer_id

            payload = {
                "email": email,
                "name": name or email.split("@")[0],
            }

            response = self.session.post(f"{self.api_url}/customers", data=payload)
            time.sleep(self.rate_limit_delay)

            if response.status_code == 200:
                customer = response.json()
                customer_id = customer["id"]
                self.customers_map[email] = customer_id
                logger.info(f"✅ Created customer: {email} (ID: {customer_id})")
                return True, customer_id
            else:
                error = response.json().get("error", {}).get("message", response.text)
                logger.error(f"❌ Failed to create customer: {error}")
                return False, error

        except Exception as e:
            logger.error(f"Exception creating customer: {e}")
            return False, str(e)

    def create_payment_intent(self, amount_cents: int, customer_email: str, product_id: str, dry_run: bool = False) -> Tuple[bool, str]:
        """Create a payment intent for one-time payment"""
        try:
            # Create or get customer
            success, customer_id = self.create_customer(customer_email, dry_run=dry_run)
            if not success:
                return False, customer_id

            if dry_run:
                intent_id = f"dry_run_pi_{customer_email.split('@')[0]}"
                return True, intent_id

            payload = {
                "amount": amount_cents,
                "currency": "usd",
                "customer": customer_id,
                "payment_method_types[]": "card",
                "metadata[product_id]": product_id,
                "metadata[customer_email]": customer_email,
            }

            response = self.session.post(f"{self.api_url}/payment_intents", data=payload)
            time.sleep(self.rate_limit_delay)

            if response.status_code == 200:
                intent = response.json()
                intent_id = intent["id"]
                logger.info(f"✅ Created payment intent: {intent_id}")
                return True, intent_id
            else:
                error = response.json().get("error", {}).get("message", response.text)
                logger.error(f"❌ Failed to create payment intent: {error}")
                return False, error

        except Exception as e:
            logger.error(f"Exception creating payment intent: {e}")
            return False, str(e)

    def create_subscription(self, customer_email: str, price_id: str, dry_run: bool = False) -> Tuple[bool, str]:
        """Create a subscription for recurring billing"""
        try:
            # Create or get customer
            success, customer_id = self.create_customer(customer_email, dry_run=dry_run)
            if not success:
                return False, customer_id

            if dry_run:
                subscription_id = f"dry_run_sub_{customer_email.split('@')[0]}"
                return True, subscription_id

            payload = {
                "customer": customer_id,
                "items[0][price]": price_id,
                "payment_behavior": "default_incomplete",
                "expand[]": "latest_invoice.payment_intent",
            }

            response = self.session.post(f"{self.api_url}/subscriptions", data=payload)
            time.sleep(self.rate_limit_delay)

            if response.status_code == 200:
                subscription = response.json()
                subscription_id = subscription["id"]
                logger.info(f"✅ Created subscription: {subscription_id}")
                return True, subscription_id
            else:
                error = response.json().get("error", {}).get("message", response.text)
                logger.error(f"❌ Failed to create subscription: {error}")
                return False, error

        except Exception as e:
            logger.error(f"Exception creating subscription: {e}")
            return False, str(e)

    def get_published_products(self) -> List[Dict]:
        """Get all published products from Stripe"""
        try:
            response = self.session.get(f"{self.api_url}/products?limit=100")
            time.sleep(self.rate_limit_delay)

            if response.status_code == 200:
                data = response.json()
                products = data.get("data", [])
                logger.info(f"Retrieved {len(products)} products from Stripe")
                return products
            else:
                logger.error(f"Failed to retrieve products: {response.status_code}")
                return []

        except Exception as e:
            logger.error(f"Exception retrieving products: {e}")
            return []

    def verify_published(self) -> Dict:
        """Verify published products and gather stats"""
        products = self.get_published_products()

        stats = {
            "total_products": len(products),
            "by_category": {},
            "total_potential_revenue": 0.0,
            "products": []
        }

        for product in products:
            metadata = product.get("metadata", {})
            category = metadata.get("category", "unknown")
            agent_id = metadata.get("agent_id", "")

            if category not in stats["by_category"]:
                stats["by_category"][category] = 0
            stats["by_category"][category] += 1

            stats["products"].append({
                "id": product["id"],
                "name": product["name"],
                "category": category,
                "agent_id": agent_id,
                "active": product.get("active", True)
            })

        return stats


if __name__ == "__main__":
    import sys

    publisher = StripePublisher()

    if len(sys.argv) > 1:
        command = sys.argv[1]

        if command == "test":
            publisher.test_connection()

        elif command == "setup":
            from stripe_config import StripeConfig
            StripeConfig.setup_interactive()

        elif command == "publish":
            if len(sys.argv) > 2:
                agents_path = sys.argv[2]
                dry_run = "--dry-run" in sys.argv
                stats = publisher.publish_all_agents(Path(agents_path), dry_run=dry_run)
            else:
                print("Usage: stripe_publisher.py publish <agents_dir> [--dry-run]")

        elif command == "verify":
            stats = publisher.verify_published()
            print(f"\n📊 STRIPE PUBLISHED PRODUCTS")
            print(f"   Total: {stats['total_products']}")
            for category, count in stats['by_category'].items():
                print(f"   {category}: {count}")

        else:
            print(f"Unknown command: {command}")
            sys.exit(1)

    else:
        print("\n" + "=" * 70)
        print("🔌 STRIPE PUBLISHER")
        print("=" * 70 + "\n")

        print("Commands:")
        print("  python3 stripe_publisher.py test              - Test API connection")
        print("  python3 stripe_publisher.py setup             - Interactive setup")
        print("  python3 stripe_publisher.py publish <dir>     - Publish agents")
        print("  python3 stripe_publisher.py verify            - Verify published products")

        print("\n" + "=" * 70 + "\n")
