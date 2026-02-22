#!/usr/bin/env python3
"""
CREATIVE-SWARM-BOOTSTRAP: A specialized bootstrap loop for generating a swarm of creative agents.
"""

import json
import time
from pathlib import Path
from creative_agent_factory import CreativeAgentFactory
from datetime import datetime

class CreativeSwarmBootstrap:
    """A loop that generates a swarm of creative agents based on the schema."""

    def __init__(self, schema_path):
        self.schema_path = schema_path
        self.factory = CreativeAgentFactory(schema_path)
        self.iteration = 0
        self.total_mcps = 0

    def load_schema(self):
        """Load current schema"""
        with open(self.schema_path, 'r') as f:
            return json.load(f)

    def save_schema(self):
        """Save schema"""
        self.factory.save_schema()

    def run_creative_swarm_iteration(self):
        """Run one iteration of the creative swarm bootstrap."""
        self.iteration += 1
        schema = self.load_schema()

        swarm_config = schema.get('creative_swarm_config')
        if not swarm_config or not swarm_config.get('enabled'):
            print("Creative swarm generation is not enabled in the schema.")
            return 0

        growth_rate = swarm_config.get('growth_rate', 1.0)
        
        mcps_this_iteration = 0

        print(f"\n{'='*60}")
        print(f"🎨 CREATIVE SWARM BOOTSTRAP ITERATION {self.iteration}")
        print(f"{'='*60}")

        for agent_type in swarm_config.get('agent_types', []):
            initial_count = agent_type.get('count_per_generation', 1)
            specialization = agent_type.get('specialization', 'general')
            
            num_to_generate = int(initial_count * (growth_rate ** (self.iteration - 1)))
            
            print(f"   -> Generating {num_to_generate} agents for specialization: {specialization}")

            for i in range(num_to_generate):
                mcp_name = f"creative_{specialization}_gen{self.iteration}_instance{i}"
                config = {"generation": self.iteration, "specialization": specialization}
                self.factory.generate_creative_mcp(mcp_name, config)
                mcps_this_iteration += 1
                self.total_mcps += 1
        
        self.factory.generation = self.iteration
        self.save_schema()

        print(f"\n✅ Iteration {self.iteration} Complete!")
        print(f"   Creative Agents created this iteration: {mcps_this_iteration}")
        print(f"   Total Creative Agents overall: {self.total_mcps}")

        return mcps_this_iteration

    def run_creative_bootstrap(self):
        """Run the creative bootstrap process based on schema config."""
        schema = self.load_schema()
        swarm_config = schema.get('creative_swarm_config')
        if not swarm_config or not swarm_config.get('enabled'):
            print("Creative swarm generation is not enabled. Exiting.")
            return

        max_iterations = swarm_config.get('max_iterations', 1)

        print("\n" + "="*60)
        print("🚀 CREATIVE SWARM BOOTSTRAP STARTING")
        print("="*60)
        
        start_time = datetime.now()

        for i in range(max_iterations):
            self.run_creative_swarm_iteration()
            time.sleep(0.5)

        elapsed = (datetime.now() - start_time).total_seconds()

        print(f"\n{'='*60}")
        print(f"🎆 CREATIVE SWARM BOOTSTRAP COMPLETE!")
        print(f"{'='*60}")
        print(f"✅ Total Creative Agents: {self.total_mcps}")
        print(f"✅ Iterations: {self.iteration}")
        print(f"✅ Time elapsed: {elapsed:.2f}s")


if __name__ == "__main__":
    schema_path = "/home/ichigo/alexandria/json-mcp-blower/mcp-schema.json"

    print("\n" + "="*60)
    print("🎨 CREATIVE SWARM BOOTSTRAP: BLOWER SYSTEM")
    print("="*60 + "\n")

    loop = CreativeSwarmBootstrap(schema_path)
    loop.run_creative_bootstrap()

    print("\n✨ Creative Swarm generation process finished!")
