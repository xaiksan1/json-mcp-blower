#!/usr/bin/env python3
"""
GUMROAD-CONFIG: Configuration and credentials management for Gumroad API
Handles environment variables, secrets, and API setup
"""

import os
import json
from pathlib import Path
from typing import Optional, Dict
import warnings


class GumroadConfig:
    """Manage Gumroad API configuration and credentials"""

    def __init__(self):
        self.api_key = self._load_api_key()
        self.api_url = "https://api.gumroad.com/v2"
        self.config_file = Path.home() / ".gumroad" / "config.json"
        self.config = self._load_config()
        self.session = self._create_session()

    def _create_session(self):
        """Create authenticated requests session"""
        import requests
        session = requests.Session()
        if self.api_key:
            session.headers.update({
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            })
        return session

    def _load_api_key(self) -> Optional[str]:
        """Load Gumroad API key from environment"""
        api_key = os.getenv("GUMROAD_API_KEY")

        if not api_key:
            warnings.warn(
                "⚠️  GUMROAD_API_KEY not set. Get it from: https://app.gumroad.com/settings/creator\n"
                "Set with: export GUMROAD_API_KEY='your_token_here'",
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
            "currency": "USD",
            "publish_immediately": True,
            "enable_affiliates": True,
            "enable_licensing": False,
            "email_on_purchase": True,
            "disable_comments": False,
            "requires_license": False,
            "tier_mapping": {
                "basic": {"license_expires_in_months": 0},
                "professional": {"license_expires_in_months": 12},
                "enterprise": {"license_expires_in_months": 24}
            }
        }

    def save_config(self):
        """Save configuration to file"""
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=2)
        print(f"✅ Configuration saved to {self.config_file}")

    def get_product_config(self, tier: str) -> Dict:
        """Get product configuration for tier"""
        tier_config = self.config.get("tier_mapping", {}).get(tier, {})
        return {
            "currency": self.config.get("currency", "USD"),
            "publish_immediately": self.config.get("publish_immediately", True),
            "enable_affiliates": self.config.get("enable_affiliates", True),
            "enable_licensing": self.config.get("enable_licensing", False),
            "email_on_purchase": self.config.get("email_on_purchase", True),
            "disable_comments": self.config.get("disable_comments", False),
            **tier_config
        }

    def validate(self) -> bool:
        """Validate configuration"""
        if not self.api_key:
            print("❌ GUMROAD_API_KEY not set")
            return False

        if not self.api_key.startswith(("Bearer ", "token_")):
            print("⚠️  API key format may be incorrect")

        print("✅ Configuration valid")
        return True

    @staticmethod
    def setup_interactive():
        """Interactive setup wizard"""
        print("\n" + "=" * 70)
        print("🔧 GUMROAD SETUP WIZARD")
        print("=" * 70 + "\n")

        print("1. Get your API token:")
        print("   Visit: https://app.gumroad.com/settings/creator")
        print("   Copy the token from 'API Token' section\n")

        api_key = input("Enter your Gumroad API token: ").strip()

        if not api_key:
            print("❌ No API key provided")
            return False

        os.environ["GUMROAD_API_KEY"] = api_key

        # Test API
        print("\n📡 Testing API connection...")
        from gumroad_publisher import GumroadPublisher
        publisher = GumroadPublisher()

        if publisher.test_connection():
            print("✅ API connection successful!")

            # Save for future use
            save_local = input("\nSave API key locally? (y/n): ").strip().lower() == 'y'
            if save_local:
                config_dir = Path.home() / ".gumroad"
                config_dir.mkdir(parents=True, exist_ok=True)
                with open(config_dir / "api_key", 'w') as f:
                    f.write(api_key)
                os.chmod(config_dir / "api_key", 0o600)
                print("✅ API key saved (file protected with 0600 permissions)")

            return True
        else:
            print("❌ API connection failed")
            return False


class GumroadProduct:
    """Represent a Gumroad product (agent)"""

    def __init__(self, agent_data: Dict):
        self.agent_data = agent_data
        self.product_data = None

    def to_gumroad_format(self, tier: str = "basic") -> Dict:
        """Convert agent to Gumroad product format"""
        agent = self.agent_data

        name = agent.get("name", "Agent")
        if tier != "basic":
            name += f" ({tier.title()})"

        pricing = agent.get("pricing", {})
        price = pricing.get("monthly", 0) / 100  # Gumroad expects dollars, not cents

        description = self._create_description(agent, tier)

        self.product_data = {
            "name": name,
            "description": description,
            "price": price,
            "currency": "USD",
            "category": agent.get("category", "Tools & Utilities"),
            "short_url": self._generate_slug(agent),
            "tags": self._generate_tags(agent, tier),
            "metadata": {
                "agent_id": agent.get("id"),
                "category": agent.get("category"),
                "tier": tier,
                "template": agent.get("template"),
                "created_at": agent.get("created_at"),
                "features": json.dumps(agent.get("features", {}))
            }
        }

        return self.product_data

    @staticmethod
    def _create_description(agent: Dict, tier: str) -> str:
        """Generate product description"""
        template = agent.get("template", "").replace("_", " ").title()
        category = agent.get("category", "").replace("_", " ").title()
        desc = agent.get("description", "AI agent for various tasks")

        tools = agent.get("tools", [])
        tools_str = ", ".join(tools[:3]) if tools else "Multiple AI capabilities"

        pricing = agent.get("pricing", {})
        monthly = pricing.get("monthly", 0)

        parts = [
            f"**{category} Agent**",
            f"",
            f"Tier: {tier.upper()}",
            f"Price: ${monthly}/month",
            f"",
            f"Description:",
            f"{desc}",
            f"",
            f"**Capabilities:**",
            f"• {tools_str}",
            f"",
            f"**What you get:**",
            f"✓ AI agent for {category}",
            f"✓ {len(tools)} specialized tools",
            f"✓ Monthly updates",
            f"✓ Support & documentation",
            f"",
            f"**Perfect for:** {', '.join(agent.get('target_markets', ['All users'])[:2])}",
        ]

        return "\n".join(parts)

    @staticmethod
    def _generate_slug(agent: Dict) -> str:
        """Generate URL-friendly slug"""
        name = agent.get("name", "agent").lower()
        name = "".join(c if c.isalnum() else "-" for c in name)
        return name.strip("-")[:50]

    @staticmethod
    def _generate_tags(agent: Dict, tier: str) -> str:
        """Generate tags for Gumroad"""
        category = agent.get("category", "").replace("_", "-")
        template = agent.get("template", "").replace("_", "-")
        tags = f"ai-agent,{category},{tier},{template}"
        return tags

    def get_product_data(self) -> Dict:
        """Get formatted product data"""
        return self.product_data or self.to_gumroad_format()


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--setup":
        GumroadConfig.setup_interactive()
    else:
        config = GumroadConfig()
        if config.validate():
            print(f"\n✅ Gumroad configuration ready!")
            print(f"   API URL: {config.api_url}")
            print(f"   Currency: {config.config.get('currency', 'USD')}")
            print(f"   Auto-publish: {config.config.get('publish_immediately', True)}")
        else:
            print("❌ Configuration validation failed")
            sys.exit(1)
