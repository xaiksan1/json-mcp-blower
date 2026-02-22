#!/usr/bin/env python3
"""
MCP-FACTORY: Generates MCPs dynamically from JSON
The heart of the Blower system!
"""

import json
import os
from pathlib import Path
from datetime import datetime
import hashlib

class MCPFactory:
    """Factory that creates MCPs from JSON definitions"""

    def __init__(self, schema_path):
        self.schema_path = schema_path
        self.schema = self.load_schema()
        self.mcp_dir = Path(schema_path).parent / "mcps"
        self.mcp_dir.mkdir(exist_ok=True)
        self.generation = 0

    def load_schema(self):
        """Load master schema"""
        with open(self.schema_path, 'r') as f:
            return json.load(f)

    def save_schema(self):
        """Save updated schema"""
        with open(self.schema_path, 'w') as f:
            json.dump(self.schema, f, indent=2)

    def generate_mcp(self, name: str, mcp_type: str, config: dict) -> str:
        """Generate new MCP from template"""
        print(f"🔨 Generating MCP: {name} (type: {mcp_type})")

        template = self.schema['mcp_templates'].get(f'{mcp_type}_mcp', {})

        mcp_def = {
            "name": name,
            "type": mcp_type,
            "created_at": datetime.now().isoformat(),
            "config": config,
            "tools": template.get('tools', {}),
            "generation": self.generation,
            "hash": hashlib.md5(f"{name}{self.generation}".encode()).hexdigest()[:8]
        }

        # Write MCP
        mcp_file = self.mcp_dir / f"{name}.json"
        with open(mcp_file, 'w') as f:
            json.dump(mcp_def, f, indent=2)

        # Register in schema
        self.schema['active_mcps'][name] = {
            "name": name,
            "enabled": True,
            "type": mcp_type,
            "synced": True,
            "file": str(mcp_file)
        }

        print(f"✅ Created: {name} → {mcp_file}")
        return name

    def fractal_bootstrap(self, initial_count: int = 3, iterations: int = 5):
        """Start exponential fractal generation"""
        print("\n" + "="*60)
        print("🔥 FRACTAL BOOTSTRAP INITIATED")
        print("="*60)

        growth_rate = self.schema['fractal_config']['growth_rate']
        current_generation = 0
        total_mcps = 0

        for gen in range(iterations):
            current_generation = gen
            mcps_this_gen = int(initial_count * (growth_rate ** gen))
            total_mcps += mcps_this_gen

            print(f"\n📊 Generation {gen}: {mcps_this_gen} MCPs")
            print(f"   Running total: {total_mcps}")
            print(f"   Formula: {initial_count} * ({growth_rate}^{gen}) = {mcps_this_gen}")

            # Generate MCPs for this generation
            for i in range(mcps_this_gen):
                mcp_name = f"mcp_gen{gen}_instance{i}"
                mcp_types = ['generic_mcp', 'data_mcp', 'generator_mcp']
                mcp_type = mcp_types[i % len(mcp_types)]

                self.generate_mcp(mcp_name, mcp_type, {"generation": gen})

            self.generation = gen + 1
            self.save_schema()

            print(f"   ✅ Generation {gen} complete. Total MCPs: {total_mcps}")

        print("\n" + "="*60)
        print(f"🎆 BOOTSTRAP COMPLETE!")
        print(f"   Total Generations: {current_generation + 1}")
        print(f"   Total MCPs Created: {total_mcps}")
        print(f"   Exponential Growth: {initial_count} → {total_mcps}")
        print("="*60)

        return total_mcps

    def list_mcps(self):
        """List all generated MCPs"""
        mcps = list(self.mcp_dir.glob("*.json"))
        print(f"\n📋 Active MCPs: {len(mcps)}")
        for mcp_file in sorted(mcps):
            with open(mcp_file, 'r') as f:
                mcp = json.load(f)
                print(f"   • {mcp['name']} (gen: {mcp.get('generation', '?')})")

    def sync_all_mcps(self):
        """Sync all MCPs with master schema"""
        print("\n🔄 Syncing all MCPs...")
        mcps_synced = 0

        for mcp_file in self.mcp_dir.glob("*.json"):
            with open(mcp_file, 'r') as f:
                mcp = json.load(f)

            # Update sync status
            mcp['synced_at'] = datetime.now().isoformat()
            mcp['master_hash'] = self.schema_path

            with open(mcp_file, 'w') as f:
                json.dump(mcp, f, indent=2)

            mcps_synced += 1

        print(f"✅ Synced {mcps_synced} MCPs")
        return mcps_synced

    def get_stats(self):
        """Get generation statistics"""
        mcps = list(self.mcp_dir.glob("*.json"))
        generations = {}

        for mcp_file in mcps:
            with open(mcp_file, 'r') as f:
                mcp = json.load(f)
                gen = mcp.get('generation', 'unknown')
                generations[gen] = generations.get(gen, 0) + 1

        return {
            "total_mcps": len(mcps),
            "generations": generations,
            "current_generation": self.generation
        }


if __name__ == "__main__":
    schema_path = "/home/ichigo/alexandria/ADAM/json-mcp-blower/mcp-schema.json"

    print("\n" + "="*60)
    print("🏎️ MCP-FACTORY: BLOWER SYSTEM")
    print("="*60 + "\n")

    factory = MCPFactory(schema_path)

    # Fractal bootstrap!
    factory.fractal_bootstrap(initial_count=3, iterations=5)

    # List what we created
    factory.list_mcps()

    # Sync everything
    factory.sync_all_mcps()

    # Show stats
    stats = factory.get_stats()
    print(f"\n📊 STATS:")
    print(f"   Total MCPs: {stats['total_mcps']}")
    print(f"   Generations: {stats['generations']}")
    print(f"   Current Generation: {stats['current_generation']}")

    print("\n✨ Blower system ready!")
