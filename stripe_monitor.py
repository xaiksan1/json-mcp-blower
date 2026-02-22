#!/usr/bin/env python3
"""
STRIPE-MONITOR: Monitor Stripe payments, webhooks, and customer activity
Handles event tracking, payment analytics, and subscription management
"""

import json
import hmac
import hashlib
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime
from dataclasses import dataclass, asdict
from collections import defaultdict
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class PaymentEvent:
    """Track a payment event"""
    timestamp: str
    event_type: str  # payment_intent.succeeded, subscription.created, etc.
    customer_email: str
    product_id: str
    amount_cents: int
    currency: str
    status: str  # "success", "failed", "processing"
    stripe_event_id: Optional[str] = None
    error_message: Optional[str] = None
    metadata: Dict = None


class StripeMonitor:
    """Monitor and track Stripe payments"""

    def __init__(self, log_file: Path = Path("stripe_payments.log")):
        self.log_file = log_file
        self.events: List[PaymentEvent] = []
        self.webhook_secret = self._load_webhook_secret()
        self.stats = {
            "total_events": 0,
            "successful_payments": 0,
            "failed_payments": 0,
            "total_revenue": 0.0,
            "subscriptions_active": 0,
            "customers_total": 0,
        }
        self._load_previous_log()

    def _load_webhook_secret(self) -> Optional[str]:
        """Load webhook signing secret from environment or config"""
        import os
        secret = os.getenv("STRIPE_WEBHOOK_SECRET")

        if not secret:
            config_path = Path.home() / ".stripe" / "webhook_secret"
            if config_path.exists():
                with open(config_path) as f:
                    secret = f.read().strip()

        return secret

    def _load_previous_log(self):
        """Load previous payment log"""
        if self.log_file.exists():
            with open(self.log_file, 'r') as f:
                for line in f:
                    try:
                        data = json.loads(line)
                        event = PaymentEvent(**data)
                        self.events.append(event)
                        self._update_stats(event)
                    except Exception:
                        pass

    def _update_stats(self, event: PaymentEvent):
        """Update statistics based on event"""
        self.stats["total_events"] += 1

        if event.status == "success":
            self.stats["successful_payments"] += 1
            self.stats["total_revenue"] += event.amount_cents / 100  # Convert to dollars
        elif event.status == "failed":
            self.stats["failed_payments"] += 1

        if event.event_type == "customer.subscription.created":
            self.stats["subscriptions_active"] += 1
        elif event.event_type == "customer.subscription.deleted":
            self.stats["subscriptions_active"] = max(0, self.stats["subscriptions_active"] - 1)

    def log_event(self, event: PaymentEvent):
        """Log a payment event"""
        self.events.append(event)
        self._update_stats(event)

        # Append to log file
        with open(self.log_file, 'a') as f:
            event_dict = asdict(event)
            if event_dict["metadata"] is None:
                event_dict["metadata"] = {}
            f.write(json.dumps(event_dict) + "\n")

    def verify_webhook_signature(self, payload: str, signature: str) -> bool:
        """Verify Stripe webhook signature"""
        if not self.webhook_secret:
            logger.warning("⚠️  No webhook secret configured. Cannot verify signatures.")
            return False

        expected_sig = hmac.new(
            self.webhook_secret.encode(),
            payload.encode(),
            hashlib.sha256
        ).hexdigest()

        return hmac.compare_digest(expected_sig, signature)

    def process_webhook_event(self, webhook_data: Dict) -> bool:
        """Process incoming Stripe webhook event"""
        try:
            event_type = webhook_data.get("type", "unknown")
            event_id = webhook_data.get("id")
            event_obj = webhook_data.get("data", {}).get("object", {})

            if event_type == "payment_intent.succeeded":
                return self._handle_payment_succeeded(event_obj, event_id)

            elif event_type == "payment_intent.payment_failed":
                return self._handle_payment_failed(event_obj, event_id)

            elif event_type == "customer.subscription.created":
                return self._handle_subscription_created(event_obj, event_id)

            elif event_type == "customer.subscription.updated":
                return self._handle_subscription_updated(event_obj, event_id)

            elif event_type == "invoice.paid":
                return self._handle_invoice_paid(event_obj, event_id)

            else:
                logger.info(f"Received event: {event_type}")
                return True

        except Exception as e:
            logger.error(f"Error processing webhook: {e}")
            return False

    def _handle_payment_succeeded(self, payment_intent: Dict, event_id: str) -> bool:
        """Handle successful payment"""
        try:
            event = PaymentEvent(
                timestamp=datetime.now().isoformat(),
                event_type="payment_intent.succeeded",
                customer_email=payment_intent.get("receipt_email", "unknown"),
                product_id=payment_intent.get("metadata", {}).get("product_id", ""),
                amount_cents=payment_intent.get("amount", 0),
                currency=payment_intent.get("currency", "usd"),
                status="success",
                stripe_event_id=event_id,
                metadata=payment_intent.get("metadata", {})
            )

            self.log_event(event)
            logger.info(f"✅ Payment succeeded: ${event.amount_cents / 100:.2f} from {event.customer_email}")
            return True

        except Exception as e:
            logger.error(f"Error handling payment success: {e}")
            return False

    def _handle_payment_failed(self, payment_intent: Dict, event_id: str) -> bool:
        """Handle failed payment"""
        try:
            event = PaymentEvent(
                timestamp=datetime.now().isoformat(),
                event_type="payment_intent.payment_failed",
                customer_email=payment_intent.get("receipt_email", "unknown"),
                product_id=payment_intent.get("metadata", {}).get("product_id", ""),
                amount_cents=payment_intent.get("amount", 0),
                currency=payment_intent.get("currency", "usd"),
                status="failed",
                stripe_event_id=event_id,
                error_message=payment_intent.get("last_payment_error", {}).get("message"),
                metadata=payment_intent.get("metadata", {})
            )

            self.log_event(event)
            logger.error(f"❌ Payment failed: {event.error_message}")
            return True

        except Exception as e:
            logger.error(f"Error handling payment failure: {e}")
            return False

    def _handle_subscription_created(self, subscription: Dict, event_id: str) -> bool:
        """Handle subscription creation"""
        try:
            items = subscription.get("items", {}).get("data", [])
            amount = 0
            if items:
                price = items[0].get("price", {})
                amount = price.get("unit_amount", 0)

            event = PaymentEvent(
                timestamp=datetime.now().isoformat(),
                event_type="customer.subscription.created",
                customer_email=subscription.get("billing_details", {}).get("email", "unknown"),
                product_id=subscription.get("metadata", {}).get("product_id", ""),
                amount_cents=amount,
                currency=subscription.get("currency", "usd"),
                status="success",
                stripe_event_id=event_id,
                metadata={
                    "subscription_id": subscription.get("id"),
                    "status": subscription.get("status")
                }
            )

            self.log_event(event)
            logger.info(f"✅ Subscription created: {subscription.get('id')}")
            return True

        except Exception as e:
            logger.error(f"Error handling subscription creation: {e}")
            return False

    def _handle_subscription_updated(self, subscription: Dict, event_id: str) -> bool:
        """Handle subscription update"""
        try:
            logger.info(f"📝 Subscription updated: {subscription.get('id')} -> {subscription.get('status')}")
            return True

        except Exception as e:
            logger.error(f"Error handling subscription update: {e}")
            return False

    def _handle_invoice_paid(self, invoice: Dict, event_id: str) -> bool:
        """Handle paid invoice"""
        try:
            event = PaymentEvent(
                timestamp=datetime.now().isoformat(),
                event_type="invoice.paid",
                customer_email=invoice.get("customer_email", "unknown"),
                product_id=invoice.get("metadata", {}).get("product_id", ""),
                amount_cents=invoice.get("total", 0),
                currency=invoice.get("currency", "usd"),
                status="success",
                stripe_event_id=event_id,
                metadata={
                    "invoice_id": invoice.get("id"),
                    "subscription_id": invoice.get("subscription")
                }
            )

            self.log_event(event)
            logger.info(f"✅ Invoice paid: ${event.amount_cents / 100:.2f}")
            return True

        except Exception as e:
            logger.error(f"Error handling invoice payment: {e}")
            return False

    def get_summary(self) -> Dict:
        """Get payment summary"""
        by_event_type = defaultdict(int)
        by_customer = defaultdict(float)
        by_status = defaultdict(int)

        for event in self.events:
            by_event_type[event.event_type] += 1
            by_customer[event.customer_email] += event.amount_cents / 100
            by_status[event.status] += 1

        return {
            "total_events": len(self.events),
            "by_event_type": dict(by_event_type),
            "by_status": dict(by_status),
            "top_customers": sorted(by_customer.items(), key=lambda x: x[1], reverse=True)[:5],
            "stats": self.stats,
            "timestamp": datetime.now().isoformat()
        }

    def print_status_report(self):
        """Print detailed payment status report"""
        print("\n" + "=" * 70)
        print("💳 STRIPE PAYMENT STATUS REPORT")
        print("=" * 70 + "\n")

        summary = self.get_summary()

        print(f"📈 Overall Statistics:")
        print(f"   Total Revenue: ${summary['stats']['total_revenue']:,.2f}")
        print(f"   Successful Payments: {summary['stats']['successful_payments']} ✅")
        print(f"   Failed Payments: {summary['stats']['failed_payments']} ❌")
        print(f"   Active Subscriptions: {summary['stats']['subscriptions_active']} 🔄")
        print(f"   Total Events: {summary['total_events']}")

        print(f"\n💰 Top Customers:")
        if summary['top_customers']:
            for email, amount in summary['top_customers']:
                print(f"   • {email}: ${amount:.2f}")
        else:
            print(f"   No customers yet")

        print(f"\n📊 Events by Type:")
        for event_type, count in summary['by_event_type'].items():
            print(f"   • {event_type}: {count}")

        print(f"\n📅 Last 5 Events:")
        for event in self.events[-5:]:
            icon = "✅" if event.status == "success" else "❌"
            print(f"   [{event.timestamp}] {icon} {event.event_type}")
            print(f"      {event.customer_email} - ${event.amount_cents / 100:.2f}")

        print("\n" + "=" * 70 + "\n")

    def get_revenue_analytics(self) -> Dict:
        """Get detailed revenue analytics"""
        daily_revenue = defaultdict(float)
        monthly_revenue = defaultdict(float)

        for event in self.events:
            if event.status == "success":
                date = event.timestamp.split("T")[0]
                month = date[:7]  # YYYY-MM
                daily_revenue[date] += event.amount_cents / 100
                monthly_revenue[month] += event.amount_cents / 100

        return {
            "daily": dict(sorted(daily_revenue.items())),
            "monthly": dict(sorted(monthly_revenue.items())),
            "total": self.stats["total_revenue"],
            "average_transaction": self.stats["total_revenue"] / max(self.stats["successful_payments"], 1)
        }


class StripeWebhookHandler:
    """Handle incoming Stripe webhooks"""

    def __init__(self, monitor: StripeMonitor):
        self.monitor = monitor

    def handle_request(self, payload: str, signature: str) -> Dict:
        """Handle webhook request"""
        try:
            # Verify signature
            if not self.monitor.verify_webhook_signature(payload, signature):
                logger.warning("⚠️  Invalid webhook signature")
                return {"status": "error", "message": "Invalid signature"}

            # Parse event
            webhook_data = json.loads(payload)

            # Process event
            success = self.monitor.process_webhook_event(webhook_data)

            if success:
                return {"status": "success", "id": webhook_data.get("id")}
            else:
                return {"status": "error", "message": "Failed to process event"}

        except Exception as e:
            logger.error(f"Error handling webhook: {e}")
            return {"status": "error", "message": str(e)}


if __name__ == "__main__":
    import sys

    monitor = StripeMonitor()

    if len(sys.argv) > 1:
        command = sys.argv[1]

        if command == "status":
            monitor.print_status_report()

        elif command == "analytics":
            analytics = monitor.get_revenue_analytics()
            print(f"\n💰 REVENUE ANALYTICS")
            print(f"   Total: ${analytics['total']:,.2f}")
            print(f"   Average Transaction: ${analytics['average_transaction']:.2f}")
            print(f"   Daily Revenue by Date:")
            for date, amount in sorted(analytics['daily'].items())[-10:]:
                print(f"      {date}: ${amount:.2f}")

        elif command == "log":
            print(f"\n📋 Payment Log ({monitor.log_file}):\n")
            for event in monitor.events[-20:]:
                status_icon = "✅" if event.status == "success" else "❌"
                print(f"[{event.timestamp}] {status_icon} {event.event_type}")
                print(f"   Customer: {event.customer_email}")
                print(f"   Amount: ${event.amount_cents / 100:.2f} {event.currency.upper()}")
                if event.error_message:
                    print(f"   Error: {event.error_message}")
                print()

        else:
            print(f"Unknown command: {command}")
            sys.exit(1)

    else:
        print("\n" + "=" * 70)
        print("💳 STRIPE PAYMENT MONITOR")
        print("=" * 70 + "\n")

        print("Commands:")
        print("  python3 stripe_monitor.py status      - Show payment status")
        print("  python3 stripe_monitor.py analytics   - Show revenue analytics")
        print("  python3 stripe_monitor.py log         - Show payment log")

        print("\n" + "=" * 70 + "\n")
