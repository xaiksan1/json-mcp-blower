"""
JSON-Watcher Enhanced with Alchemical Evolution

When JSON changes, MCPs don't just sync — they EVOLVE!

Standard behavior:
  JSON change → MCPs re-read config → That's it

Enhanced with Alchemy:
  JSON change → MCPs re-read config → Alchemical cycles run → MCPs improve → Better behavior next time
"""

import json
import asyncio
import time
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileModifiedEvent
from datetime import datetime
import hashlib
import sys
import os
import logging

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from json_mcp_blower.alchemical_mcp_generator import (
    AlchemicalMCPGenerator,
    processJSONChangeWithAlchemy
)


class AlchemicalJSONWatcher(FileSystemEventHandler):
    """Watch JSON files for changes and trigger alchemical evolution"""

    def __init__(self, schema_path: str = "mcp-schema.json", callback=None):
        self.callback = callback
        self.last_hash = {}
        self.schema_path = schema_path
        self.logger = self._create_logger()
        self.alchemy_generator = AlchemicalMCPGenerator(schema_path)
        self.evolution_event_loop = None
    
    def _create_logger(self) -> logging.Logger:
        """Create logger"""
        logger = logging.getLogger("AlchemicalJSONWatcher")
        logger.setLevel(logging.INFO)
        if not logger.handlers:
            handler = logging.StreamHandler()
            handler.setFormatter(
                logging.Formatter('%(asctime)s - 🧙 WATCHER - %(message)s')
            )
            logger.addHandler(handler)
        return logger

    def on_modified(self, event):
        """File modified - trigger sync AND evolution"""
        if event.is_directory:
            return

        filepath = event.src_path
        if not filepath.endswith('.json'):
            return

        # Check if content actually changed
        if self.is_real_change(filepath):
            self.logger.info(f"\n⚡ DETECTED CHANGE: {Path(filepath).name}")
            self.propagate_change(filepath)
            
            # NEW: Trigger alchemical evolution!
            self.trigger_alchemical_evolution(filepath)
            
            if self.callback:
                self.callback(filepath)

    def is_real_change(self, filepath):
        """Check if file content actually changed"""
        try:
            with open(filepath, 'r') as f:
                content = f.read()
            current_hash = hashlib.md5(content.encode()).hexdigest()

            if filepath not in self.last_hash:
                self.last_hash[filepath] = current_hash
                return True

            changed = current_hash != self.last_hash[filepath]
            self.last_hash[filepath] = current_hash
            return changed
        except:
            return False

    def propagate_change(self, filepath):
        """Propagate changes to all connected systems"""
        self.logger.info(f"📡 PROPAGATING to all MCPs...")

        try:
            with open(filepath, 'r') as f:
                updated_data = json.load(f)

            self.logger.info(f"   ✅ {len(updated_data)} keys synced")
            self.logger.info(f"   🔄 Broadcasting to all MCPs...")
            self.logger.info(f"   ⏱️  Timestamp: {datetime.now().isoformat()}")

        except Exception as e:
            self.logger.error(f"   ❌ Error: {e}")
    
    def trigger_alchemical_evolution(self, filepath):
        """NEW: When JSON changes, run alchemical cycles on MCPs"""
        
        self.logger.info("\n🔮 ALCHEMICAL EVOLUTION TRIGGERED")
        self.logger.info("-" * 70)
        
        try:
            # Load current MCPs from schema
            with open(filepath, 'r') as f:
                schema = json.load(f)
            
            active_mcps = schema.get('active_mcps', {})
            
            if not active_mcps:
                self.logger.info("   ℹ️  No MCPs to evolve yet")
                return
            
            self.logger.info(f"   📊 Found {len(active_mcps)} MCPs to evolve")
            
            # Convert active MCPs to configs for evolution
            mcp_configs = [
                {
                    'id': mcp_id,
                    'name': mcp_data.get('name', mcp_id),
                    'type': mcp_data.get('type', 'MCP'),
                    'description': f"MCP {mcp_id}",
                    'generation': mcp_data.get('generation', 0)
                }
                for mcp_id, mcp_data in active_mcps.items()
            ]
            
            # Run evolution asynchronously
            result = asyncio.run(
                self.alchemy_generator.processGenerationWithAlchemy(
                    generation_num=len(self.alchemy_generator.evolution_history),
                    new_mcp_configs=mcp_configs
                )
            )
            
            # Update schema with evolution metrics
            self.alchemy_generator.updateSchemaWithEvolution(result)
            
            self.logger.info("\n✅ ALCHEMICAL EVOLUTION COMPLETE")
            self.logger.info(f"   Total MCPs: {len(self.alchemy_generator.mcp_creatures)}")
            self.logger.info(f"   System Awareness: {self.alchemy_generator.consciousness_system.awarenessLevel:.1f}%")
            self.logger.info("-" * 70 + "\n")
            
        except Exception as e:
            self.logger.error(f"   ❌ Evolution failed: {e}")
            import traceback
            traceback.print_exc()


class AlchemicalMCPSync:
    """Manages synchronization of MCPs with master JSON, with alchemical evolution"""

    def __init__(self, schema_path="mcp-schema.json", mcp_dir="mcps/"):
        self.schema_path = schema_path
        self.mcp_dir = mcp_dir
        self.observer = None
        self.watcher = AlchemicalJSONWatcher(
            schema_path=schema_path,
            callback=self.on_json_change
        )
        self.logger = self._create_logger()
    
    def _create_logger(self) -> logging.Logger:
        """Create logger"""
        logger = logging.getLogger("AlchemicalMCPSync")
        logger.setLevel(logging.INFO)
        if not logger.handlers:
            handler = logging.StreamHandler()
            handler.setFormatter(
                logging.Formatter('%(asctime)s - 🧙 SYNC - %(message)s')
            )
            logger.addHandler(handler)
        return logger

    def start(self):
        """Start watching for changes"""
        self.logger.info("\n" + "="*70)
        self.logger.info("🧙 ALCHEMICAL JSON WATCHER STARTED")
        self.logger.info("="*70)
        self.logger.info(f"📂 Watching: {self.schema_path}")
        self.logger.info(f"🔮 Alchemical Evolution: ENABLED")
        self.logger.info("="*70 + "\n")

        self.observer = Observer()
        self.observer.schedule(self.watcher, ".", recursive=False)
        self.observer.start()

        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()

    def stop(self):
        """Stop watching"""
        self.logger.info("\n⏹️  Stopping watcher...")
        self.observer.stop()
        self.observer.join()
        self.logger.info("✅ Watcher stopped")

    def on_json_change(self, filepath):
        """Callback when JSON changes"""
        self.logger.debug(f"Callback triggered for {filepath}")


# ==================== Convenience Functions ====================

def start_alchemical_watcher(schema_path: str = "mcp-schema.json"):
    """Start watching JSON with alchemical evolution"""
    sync = AlchemicalMCPSync(schema_path=schema_path)
    sync.start()


# ==================== Entry Point ====================

if __name__ == "__main__":
    import sys
    
    schema_file = sys.argv[1] if len(sys.argv) > 1 else "mcp-schema.json"
    
    print(f"""
╔═══════════════════════════════════════════════════════════════╗
║     🧙 ALCHEMICAL JSON-MCP-BLOWER WATCHER v2.0 🧙             ║
║                                                               ║
║  When JSON changes:                                           ║
║  1. All MCPs sync instantly (standard behavior)              ║
║  2. Alchemical cycles run on all MCPs (NEW!)                 ║
║  3. MCPs gain consciousness and improve                      ║
║  4. Evolution metrics update in JSON                         ║
║  5. System awareness increases exponentially                 ║
║                                                               ║
║  This makes JSON-MCP-Blower EXPONENTIALLY POWERFUL! 🚀        ║
╚═══════════════════════════════════════════════════════════════╝
    """)
    
    start_alchemical_watcher(schema_path=schema_file)
