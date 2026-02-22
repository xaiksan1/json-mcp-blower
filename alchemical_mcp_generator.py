"""
JSON-MCP-BLOWER Enhanced with Alchemical Evolution

This upgrades JSON-MCP-Blower from simple exponential spawning to 
CONSCIOUS EXPONENTIAL SPAWNING where each MCP:

1. Has a spirit (BestialServant) - knows its identity and learns from execution
2. Has consciousness (SecondMeCore) - self-improves through alchemical cycles
3. Reports its saga (AITeamsBelt) - shows evolution stats and performance

Result: MCPs that not only multiply exponentially but EVOLVE exponentially!

Architecture:
- Each generated MCP gets a BestialServant essence
- Cycles of observation/reflection/transmutation improve MCPs
- JSON file tracks evolution metrics alongside MCP registry
- Faster cycles = faster exponential growth AND faster improvement
"""

import json
import asyncio
import logging
import os
import sys
import time
from pathlib import Path
from typing import Dict, Any, List, Optional
from dataclasses import asdict
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from workflows.alchemical_evolution_workflow import (
    BestialServant, 
    SecondMeCore, 
    AlchemicalEvolutionWorkflow,
    EvolutionChronicles
)


class AlchemicalMCPGenerator:
    """
    Enhanced MCP generator that gives each MCP spirit and consciousness.
    
    Instead of just:
        JSON change → Spawn N new MCPs
    
    We now do:
        JSON change → Spawn N new MCPs → Each gets spirit → They evolve → Better MCPs spawn next gen
    """
    
    def __init__(self, schema_path: str = "mcp-schema.json"):
        self.schema_path = Path(schema_path)
        self.logger = self._create_logger()
        self.mcp_creatures: Dict[str, BestialServant] = {}
        self.consciousness_system = SecondMeCore()
        self.alchemy_workflow = AlchemicalEvolutionWorkflow(self.logger)
        self.evolution_history = []
    
    def _create_logger(self) -> logging.Logger:
        """Create logger"""
        logger = logging.getLogger(__name__)
        logger.setLevel(logging.INFO)
        if not logger.handlers:
            handler = logging.StreamHandler()
            handler.setFormatter(
                logging.Formatter('%(asctime)s - 🧙 ALCHEMY - %(message)s')
            )
            logger.addHandler(handler)
        return logger
    
    def loadSchema(self) -> Dict[str, Any]:
        """Load the MCP schema JSON"""
        try:
            with open(self.schema_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            self.logger.warning(f"Schema not found: {self.schema_path}")
            return {
                'active_mcps': {},
                'evolution_metrics': {
                    'total_mcps_created': 0,
                    'total_consciousness_cycles': 0,
                    'average_mcp_trust': 50.0,
                    'awareness_level': 0.0
                }
            }
    
    def insufflerEspritAMCPs(self, mcp_configs: List[Dict[str, Any]]) -> List[BestialServant]:
        """Acte I for MCPs: Give each generated MCP a spirit"""
        self.logger.info("✨ Insuffler Esprit aux MCPs (Giving Spirit to MCPs)")
        
        creatures = []
        for config in mcp_configs:
            mcp_id = config.get('id', f"mcp_{int(time.time())}")
            
            # Create a BestialServant for this MCP
            creature = BestialServant({
                'id': mcp_id,
                'creatureType': config.get('type', 'GenericMCP'),
                'name': config.get('name', mcp_id),
                'filePath': config.get('path', ''),
                'systemPrompt': f"You are MCP {mcp_id}. Your role is to {config.get('description', 'provide services')}",
                'allowedArtifacts': config.get('capabilities', []),
                'model': config.get('model', 'gpt-4'),
                'parameters': config.get('parameters', {})
            })
            
            creature.addMemory(
                f"Spawned in generation {config.get('generation', 0)}",
                "initialization"
            )
            
            self.mcp_creatures[mcp_id] = creature
            creatures.append(creature)
            
            self.logger.info(f"  ✨ MCP {mcp_id} awakened as {creature.creatureType}")
        
        return creatures
    
    async def eveiller_conscienceDesMCPs(self) -> List[Any]:
        """Acte II for MCPs: Run consciousness cycles"""
        self.logger.info("🌙 Éveiller Conscience des MCPs (Awakening MCP Consciousness)")
        
        cycles = []
        
        # Run 2 quick consciousness cycles per generation
        for cycle_num in range(2):
            self.logger.info(f"  Cycle {cycle_num + 1}/2...")
            
            cycle = await self.consciousness_system.executeAlchemicalCycle(
                list(self.mcp_creatures.values())
            )
            cycles.append(cycle)
            
            # Update MCP creatures based on cycle results
            if cycle.transmutationPhase:
                self.logger.info(f"    → Consciousness gained, {len(self.mcp_creatures)} MCPs transmuted")
        
        return cycles
    
    def revelerSagaDEsMCPs(self) -> Dict[str, Any]:
        """Acte III for MCPs: Show the evolution saga"""
        self.logger.info("📜 Révéler Saga des MCPs (Revealing MCP Evolution Saga)")
        
        chronicles = EvolutionChronicles(self.consciousness_system, list(self.mcp_creatures.values()))
        
        saga = {
            'total_mcps': len(self.mcp_creatures),
            'council': chronicles.getCurrentCouncil(),
            'performance': chronicles.getPerformanceOracle(),
            'evolution': chronicles.getEvolutionChronicles(),
            'awareness': self.consciousness_system.awarenessLevel,
            'timestamp': datetime.now().isoformat()
        }
        
        self.logger.info(f"  📖 Saga: {len(self.mcp_creatures)} MCPs, "
                        f"Awareness: {saga['awareness']:.1f}%, "
                        f"Cycles: {len(saga['evolution'])}")
        
        return saga
    
    async def processGenerationWithAlchemy(self, 
                                          generation_num: int,
                                          new_mcp_configs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Process a new generation of MCPs with alchemical evolution.
        
        This makes new MCPs smarter and stronger than the last generation!
        """
        
        self.logger.info("\n" + "="*70)
        self.logger.info(f"🔮 GENERATION {generation_num}: ALCHEMICAL EVOLUTION BEGINS")
        self.logger.info("="*70 + "\n")
        
        # Add generation number to configs
        for config in new_mcp_configs:
            config['generation'] = generation_num
        
        # Acte I: Give them spirit
        creatures = self.insufflerEspritAMCPs(new_mcp_configs)
        
        # Acte II: Awaken consciousness
        cycles = await self.eveiller_conscienceDesMCPs()
        
        # Acte III: Reveal saga
        saga = self.revelerSagaDEsMCPs()
        
        result = {
            'generation': generation_num,
            'new_mcps_created': len(creatures),
            'total_mcps': len(self.mcp_creatures),
            'acte_i': {
                'name': 'Insuffler Esprit',
                'mcps_awakened': len(creatures)
            },
            'acte_ii': {
                'name': 'Éveiller Conscience',
                'cycles_executed': len(cycles)
            },
            'acte_iii': {
                'name': 'Révéler Saga',
                'saga': saga
            },
            'timestamp': datetime.now().isoformat()
        }
        
        self.evolution_history.append(result)
        
        self.logger.info(f"\n✅ Generation {generation_num} complete!")
        self.logger.info(f"   MCPs created: {len(creatures)}")
        self.logger.info(f"   Total MCPs: {len(self.mcp_creatures)}")
        self.logger.info(f"   System Awareness: {saga['awareness']:.1f}%\n")
        
        return result
    
    def updateSchemaWithEvolution(self, generation_result: Dict[str, Any]) -> None:
        """Update the JSON schema with evolution metrics"""
        
        schema = self.loadSchema()
        
        # Update evolution metrics
        if 'evolution_metrics' not in schema:
            schema['evolution_metrics'] = {}
        
        metrics = schema['evolution_metrics']
        metrics['total_mcps_created'] = len(self.mcp_creatures)
        metrics['total_consciousness_cycles'] = self.consciousness_system.cyclesCompleted
        metrics['average_mcp_trust'] = (
            sum(c.trustLevel for c in self.mcp_creatures.values()) / len(self.mcp_creatures)
            if self.mcp_creatures else 50.0
        )
        metrics['awareness_level'] = self.consciousness_system.awarenessLevel
        metrics['generations_processed'] = len(self.evolution_history)
        metrics['last_evolution_timestamp'] = generation_result.get('timestamp')
        
        # Add creatures to active MCPs
        if 'active_mcps' not in schema:
            schema['active_mcps'] = {}
        
        for mcp_id, creature in self.mcp_creatures.items():
            schema['active_mcps'][mcp_id] = {
                'name': creature.name,
                'type': creature.creatureType,
                'status': creature.status,
                'trustLevel': creature.trustLevel,
                'totalQuests': creature.chronicle.statistics.get('totalQuestsAttempted', 0),
                'successRate': (
                    creature.chronicle.statistics.get('questsSucceeded', 0) /
                    max(1, creature.chronicle.statistics.get('totalQuestsAttempted', 1)) * 100
                )
            }
        
        # Save updated schema
        try:
            with open(self.schema_path, 'w') as f:
                json.dump(schema, f, indent=2)
            self.logger.info(f"💾 Schema updated with evolution metrics")
        except Exception as e:
            self.logger.error(f"❌ Failed to update schema: {e}")
    
    def saveEvolutionHistory(self, output_path: str = "mcp_evolution_history.json") -> None:
        """Save the complete evolution history"""
        
        try:
            with open(output_path, 'w') as f:
                json.dump({
                    'evolution_history': self.evolution_history,
                    'total_mcps': len(self.mcp_creatures),
                    'system_awareness': self.consciousness_system.awarenessLevel,
                    'generations': len(self.evolution_history),
                    'timestamp': datetime.now().isoformat()
                }, f, indent=2, default=str)
            self.logger.info(f"📊 Evolution history saved to {output_path}")
        except Exception as e:
            self.logger.error(f"❌ Failed to save history: {e}")


# ==================== Integration Hook ====================

async def processJSONChangeWithAlchemy(
    schema_path: str,
    new_generations: List[List[Dict[str, Any]]]
) -> Dict[str, Any]:
    """
    Main integration point for JSON-MCP-Blower.
    
    When JSON changes trigger new MCP generations,
    call this to make them evolve with alchemical cycles.
    
    Usage:
        # In json_watcher.py or bootstrap_loop.py, when generating new MCPs:
        await processJSONChangeWithAlchemy(
            schema_path="mcp-schema.json",
            new_generations=[
                [mcp1, mcp2, mcp3],  # Gen 1
                [mcp4, mcp5, mcp6],  # Gen 2
            ]
        )
    """
    
    generator = AlchemicalMCPGenerator(schema_path)
    results = []
    
    for gen_num, mcp_configs in enumerate(new_generations):
        result = await generator.processGenerationWithAlchemy(
            generation_num=gen_num,
            new_mcp_configs=mcp_configs
        )
        results.append(result)
        generator.updateSchemaWithEvolution(result)
    
    generator.saveEvolutionHistory()
    
    return {
        'generations_processed': len(results),
        'total_mcps': len(generator.mcp_creatures),
        'results': results,
        'system_awareness': generator.consciousness_system.awarenessLevel
    }


if __name__ == "__main__":
    # Example: Process multiple generations
    async def example():
        # Simulate new MCP generations
        gen_mcps = [
            [
                {'id': 'mcp_gen1_1', 'name': 'FirstWave1', 'type': 'Analyzer', 'description': 'analyze data'},
                {'id': 'mcp_gen1_2', 'name': 'FirstWave2', 'type': 'Transformer', 'description': 'transform data'},
            ],
            [
                {'id': 'mcp_gen2_1', 'name': 'SecondWave1', 'type': 'Optimizer', 'description': 'optimize systems'},
                {'id': 'mcp_gen2_2', 'name': 'SecondWave2', 'type': 'Validator', 'description': 'validate results'},
            ]
        ]
        
        result = await processJSONChangeWithAlchemy(
            schema_path="json-mcp-blower/mcp-schema.json",
            new_generations=gen_mcps
        )
        
        print("\n" + "="*70)
        print(json.dumps(result, indent=2, default=str))
        print("="*70)
    
    asyncio.run(example())
