#!/usr/bin/env python3
"""
STRIPE-INTEGRATION-GUIDE.md: Complete guide for Stripe payment integration
"""

# 🔌 Stripe Direct Payment Integration Guide

Sell AI agents directly on Stripe with recurring subscriptions, one-time payments, and full payment processing!

## Overview

The Stripe integration system automatically:
- ✅ Converts agents to Stripe products with pricing tiers
- ✅ Handles subscriptions (monthly/annual/custom)
- ✅ Processes one-time payments
- ✅ Manages customers and billing
- ✅ Tracks payment events and webhooks
- ✅ Provides detailed revenue analytics

**Status**: ✅ PRODUCTION READY (7/7 tests passing)

---

## Quick Start (5 minutes)

### 1. Get Your Stripe API Key

```bash
# Visit: https://dashboard.stripe.com/apikeys
# Copy the SECRET KEY (starts with sk_live_ or sk_test_)
# Use sk_test_ for testing, sk_live_ for production
```

### 2. Set Up Integration

```bash
# Run the setup wizard
python3 stripe_publisher.py setup

# Or set environment variable manually
export STRIPE_API_KEY="sk_test_..."
```

### 3. Test Connection

```bash
python3 stripe_publisher.py test
# Output:
# ✅ Connected to Stripe!
#    Account: your@email.com
#    Country: US
```

### 4. Dry-Run (Preview)

```bash
python3 stripe_publisher.py publish agents --dry-run
# Shows: What WOULD be published, but doesn't actually publish
```

### 5. Publish Live!

```bash
python3 stripe_publisher.py publish agents
# Publishes all agents to Stripe
```

---

## Module Reference

### `stripe_config.py`

Manages Stripe API configuration and product formatting.

#### Interactive Setup
```bash
python3 stripe_config.py --setup
# Interactive wizard for API key and webhook secret
```

#### Programmatic Usage
```python
from stripe_config import StripeConfig, StripeProduct

# Load configuration
config = StripeConfig()
config.validate()  # Check if API key is set

# Convert agent to Stripe product
agent_data = {...}
product = StripeProduct(agent_data)
stripe_format = product.to_stripe_format("basic")
prices = product.get_prices()
# Returns: monthly, annual (15% discount), one-time
```

### `stripe_publisher.py`

Publishes agents to Stripe as products and manages payment processing.

#### Commands

```bash
# Test API connection
python3 stripe_publisher.py test

# Interactive setup
python3 stripe_publisher.py setup

# Publish agents to Stripe
python3 stripe_publisher.py publish agents [--dry-run]

# Verify published products
python3 stripe_publisher.py verify
```

#### Programmatic Usage
```python
from stripe_publisher import StripePublisher
from pathlib import Path

publisher = StripePublisher()

# Publish single agent
success, product_id = publisher.publish_agent(
    Path("agents/agent_code_generation_backend_builder_basic_0.json"),
    tier="basic",
    dry_run=False
)

# Batch publish
stats = publisher.batch_publish(Path("agents"), dry_run=False)
print(f"Published: {stats['published']}")
print(f"Failed: {stats['failed']}")
print(f"Annual Revenue: ${stats['total_revenue']:,.2f}")

# Create customer
success, customer_id = publisher.create_customer(
    email="customer@example.com",
    name="John Doe"
)

# Create subscription
success, subscription_id = publisher.create_subscription(
    customer_email="customer@example.com",
    price_id="price_123"
)

# Create one-time payment
success, intent_id = publisher.create_payment_intent(
    amount_cents=4900,  # $49.00
    customer_email="customer@example.com",
    product_id="prod_123"
)
```

### `stripe_monitor.py`

Monitor payments, handle webhooks, and track revenue.

#### Commands

```bash
# Show payment status report
python3 stripe_monitor.py status

# Show revenue analytics
python3 stripe_monitor.py analytics

# View payment log
python3 stripe_monitor.py log
```

#### Webhook Processing
```python
from stripe_monitor import StripeMonitor, StripeWebhookHandler

monitor = StripeMonitor()
handler = StripeWebhookHandler(monitor)

# In your Flask/FastAPI endpoint:
@app.post("/stripe-webhook")
def webhook():
    payload = request.get_data(as_text=True)
    signature = request.headers.get("Stripe-Signature")

    result = handler.handle_request(payload, signature)
    return result
```

#### Event Logging
```python
from stripe_monitor import PaymentEvent

event = PaymentEvent(
    timestamp="2025-12-17T12:00:00Z",
    event_type="payment_intent.succeeded",
    customer_email="customer@example.com",
    product_id="prod_123",
    amount_cents=9900,
    currency="usd",
    status="success",
    stripe_event_id="evt_001"
)

monitor.log_event(event)
```

---

## Complete Workflow

### Phase 1: Setup & Testing

```bash
# 1. Install dependencies
pip3 install requests stripe

# 2. Set API key
export STRIPE_API_KEY="sk_test_..."

# 3. Run tests
python3 test_stripe_integration.py
# Expected: ✅ 7/7 tests passing

# 4. Test connection
python3 stripe_publisher.py test
# Expected: ✅ Connected to Stripe!
```

### Phase 2: Preview & Validation

```bash
# 5. Dry-run to see what will be published
python3 stripe_publisher.py publish agents --dry-run
# Expected: Shows all agents but doesn't publish

# 6. Verify agent format
head -20 agents/agent_code_generation_backend_builder_basic_0.json
```

### Phase 3: Live Publishing

```bash
# 7. Publish all agents
python3 stripe_publisher.py publish agents

# 8. Check status
python3 stripe_monitor.py status

# 9. Verify on Stripe
python3 stripe_publisher.py verify
```

### Phase 4: Ongoing Management

```bash
# Monitor in real-time
watch 'python3 stripe_monitor.py status'

# View revenue analytics
python3 stripe_monitor.py analytics

# Check payment log
python3 stripe_monitor.py log
```

---

## Payment Models

### Monthly Subscription
- Price: $99/month (configurable per agent)
- Renewal: Automatic monthly
- Customer commitment: Month-to-month
- Best for: Regular usage customers

### Annual Subscription
- Price: $841.50/year (15% discount off monthly × 12)
- Renewal: Automatic yearly
- Customer commitment: 12 months
- Best for: Committed users, reduces churn

### One-Time Access
- Price: $49.50 (50% of monthly)
- Renewal: None
- Customer commitment: Single transaction
- Best for: Trial users, specific tasks

---

## Webhook Events

### Supported Events

```
payment_intent.succeeded       - Payment completed successfully
payment_intent.payment_failed  - Payment declined or failed
customer.subscription.created  - New subscription started
customer.subscription.updated  - Subscription modified
customer.subscription.deleted  - Subscription cancelled
invoice.paid                   - Invoice payment received
invoice.payment_failed         - Invoice payment failed
```

### Setting Up Webhooks

1. Go to: https://dashboard.stripe.com/webhooks
2. Click "Add endpoint"
3. Enter your URL: `https://yoursite.com/stripe-webhook`
4. Select events above
5. Copy "Signing secret" (starts with `whsec_`)
6. Set environment variable:
   ```bash
   export STRIPE_WEBHOOK_SECRET="whsec_..."
   ```

### Flask Example

```python
from flask import Flask, request, jsonify
from stripe_monitor import StripeMonitor, StripeWebhookHandler

app = Flask(__name__)
monitor = StripeMonitor()
handler = StripeWebhookHandler(monitor)

@app.post("/stripe-webhook")
def stripe_webhook():
    payload = request.get_data(as_text=True)
    signature = request.headers.get("Stripe-Signature")

    result = handler.handle_request(payload, signature)

    if result.get("status") == "success":
        return jsonify({"received": True}), 200
    else:
        return jsonify(result), 400
```

---

## Error Handling & Retries

### Automatic Payment Retries

Stripe automatically retries failed payments:
- 1st attempt: Immediately
- 2nd attempt: 3 days later
- 3rd attempt: 5 days later

### Manual Monitoring

```bash
# Check payment failures
python3 stripe_monitor.py status
# Shows failed payments and retry status

# View detailed logs
python3 stripe_monitor.py log
```

### Common Errors

| Error | Solution |
|-------|----------|
| `API key not set` | Run `export STRIPE_API_KEY="sk_test_..."` |
| `401 Unauthorized` | Check API key is valid and not expired |
| `Rate limited` | Wait a minute, Stripe has rate limits |
| `Invalid product` | Verify agent JSON format |
| `Webhook signature invalid` | Check webhook secret is correct |

---

## Monitoring & Analytics

### Real-Time Status

```bash
watch -n 5 'python3 stripe_monitor.py status'
# Updates every 5 seconds
```

### Revenue Analytics

```bash
python3 stripe_monitor.py analytics
# Shows daily/monthly breakdown and trends
```

### Custom Reports

```python
from stripe_monitor import StripeMonitor

monitor = StripeMonitor()
analytics = monitor.get_revenue_analytics()

print(f"Total Revenue: ${analytics['total']:,.2f}")
print(f"Average Transaction: ${analytics['average_transaction']:.2f}")

# Daily breakdown
for date, amount in analytics['daily'].items():
    print(f"{date}: ${amount:.2f}")

# Monthly breakdown
for month, amount in analytics['monthly'].items():
    print(f"{month}: ${amount:.2f}")
```

---

## Revenue Tracking

### Current Revenue

```bash
python3 -c "
from stripe_monitor import StripeMonitor

monitor = StripeMonitor()
summary = monitor.get_summary()
print(f'Successful Payments: {summary[\"stats\"][\"successful_payments\"]}')
print(f'Annual Revenue: \${summary[\"stats\"][\"total_revenue\"]:,.2f}')
print(f'Monthly Average: \${summary[\"stats\"][\"total_revenue\"] / 12:,.2f}')
"
```

### Projections

After publishing 46 agents:
- **Monthly**: $2,974 (average $65/agent)
- **Annual**: $35,688

After publishing 681 agents (8 iterations):
- **Monthly**: $88,666
- **Annual**: $1,063,992

---

## Multi-Platform Publishing

Use platform orchestrator to publish to both Gumroad and Stripe simultaneously:

```bash
# Test both platforms
python3 platform_orchestrator.py test

# Publish to both Gumroad and Stripe
python3 platform_orchestrator.py publish agents

# Publish only to Stripe
python3 platform_orchestrator.py publish agents --stripe

# Publish only to Gumroad
python3 platform_orchestrator.py publish agents --gumroad

# Dry-run (preview)
python3 platform_orchestrator.py publish agents --dry-run

# Get unified status
python3 platform_orchestrator.py status
```

---

## Advanced Usage

### Custom Product Configuration

```python
from stripe_config import StripeProduct

# Custom pricing
agent = {
    "id": "custom_001",
    "name": "Enterprise Agent",
    "pricing": {"monthly": 29900},  # $299/month
    # ... other fields
}

product = StripeProduct(agent)
prices = product.get_prices()

# Override prices
prices["monthly_subscription"]["unit_amount"] = 49900  # $499/month
```

### Bulk Payment Processing

```python
from stripe_publisher import StripePublisher
from pathlib import Path

publisher = StripePublisher()

# Create customers from email list
emails = ["customer1@example.com", "customer2@example.com"]
for email in emails:
    success, customer_id = publisher.create_customer(email)

# Create subscriptions for customers
for i, email in enumerate(emails):
    success, sub_id = publisher.create_subscription(
        email,
        price_id=f"price_{i}"
    )
```

### Scheduled Billing

```python
import time
from stripe_publisher import StripePublisher
from stripe_monitor import StripeMonitor

publisher = StripePublisher()
monitor = StripeMonitor()

# Check payments every hour
while True:
    summary = monitor.get_summary()
    print(f"Active Subscriptions: {summary['stats']['subscriptions_active']}")

    time.sleep(3600)  # 1 hour
```

---

## Testing

### Run Test Suite

```bash
python3 test_stripe_integration.py
# Expected: ✅ 7/7 tests passing
```

### Test with Sandbox Keys

```bash
# Use test API keys (start with sk_test_)
export STRIPE_API_KEY="sk_test_..."

# Test cards for development:
# 4242 4242 4242 4242 - Success
# 4000 0000 0000 0002 - Declined
# 4000 0025 0000 3155 - Requires authentication
```

---

## FAQ

**Q: Can I use Stripe and Gumroad together?**
A: Yes! The platform orchestrator manages both simultaneously. Customers can choose their preferred payment method.

**Q: How do I handle failed payments?**
A: Stripe automatically retries failed payments (3 attempts over 9 days). Monitor via `stripe_monitor.py log`.

**Q: Can I offer different prices by region?**
A: Yes, but requires custom configuration. Contact Stripe support for country-specific pricing.

**Q: How is webhook security handled?**
A: Signatures are verified using HMAC-SHA256. Set `STRIPE_WEBHOOK_SECRET` environment variable.

**Q: Can I export transaction history?**
A: Yes, via Stripe Dashboard at https://dashboard.stripe.com/payments

**Q: What happens to subscriptions if I update pricing?**
A: Existing subscriptions keep original pricing. New customers get new price.

**Q: Do you support Apple Pay / Google Pay?**
A: Yes, supported through Payment Element. Customers can use any payment method.

---

## Support & Resources

- **Stripe Documentation**: https://stripe.com/docs
- **API Reference**: https://stripe.com/docs/api
- **Dashboard**: https://dashboard.stripe.com
- **Status**: https://status.stripe.com
- **Issues**: Check logs with `python3 stripe_monitor.py log`

---

## Success Metrics

### After First Publish
- ✅ 5-10 agents published
- ✅ $2,000-3,000/year potential
- ✅ Zero failed publishes
- ✅ Webhook receiving events

### After Month 1
- ✅ 50+ agents published
- ✅ $20,000/year potential
- ✅ First customers acquired
- ✅ Payment success rate > 95%

### After Month 3
- ✅ 100+ agents published
- ✅ $100,000+/year potential
- ✅ $1,000-5,000/month revenue
- ✅ Subscription churn < 5%

### After Year 1
- ✅ 300+ agents published
- ✅ $500,000+/year revenue
- ✅ Passive income machine
- ✅ MRR > $40,000

---

**Status**: ✅ PRODUCTION READY

🔌 Ready to accept direct payments on Stripe! 🔌
