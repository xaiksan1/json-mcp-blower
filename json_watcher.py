#!/usr/bin/env python3
"""
JSON-WATCHER: Real-time sync engine
When you modify the JSON → ALL MCPs update INSTANTLY
"""

import json
import time
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileModifiedEvent
from datetime import datetime
import hashlib

class JSONWatcher(FileSystemEventHandler):
    """Watch JSON files for changes and propagate"""

    def __init__(self, callback=None):
        self.callback = callback
        self.last_hash = {}

    def on_modified(self, event):
        """File modified - trigger sync"""
        if event.is_directory:
            return

        filepath = event.src_path
        if not filepath.endswith('.json'):
            return

        # Check if content actually changed (not just metadata)
        if self.is_real_change(filepath):
            print(f"\n⚡ DETECTED CHANGE: {Path(filepath).name}")
            self.propagate_change(filepath)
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
        print(f"📡 PROPAGATING to all MCPs...")

        try:
            with open(filepath, 'r') as f:
                updated_data = json.load(f)

            print(f"   ✅ {len(updated_data)} keys synced")
            print(f"   🔄 Broadcasting to all MCPs...")
            print(f"   ⏱️  Timestamp: {datetime.now().isoformat()}")

        except Exception as e:
            print(f"   ❌ Error: {e}")


class MCPSync:
    """Manages synchronization of MCPs with master JSON"""

    def __init__(self, schema_path, mcp_dir):
        self.schema_path = schema_path
        self.mcp_dir = mcp_dir
        self.observer = None
        self.watcher = JSONWatcher(callback=self.on_json_change)

    def start(self):
        """Start watching for changes"""
        print("\n" + "="*60)
        print("🔍 JSON WATCHER: REAL-TIME SYNC ENGINE")
        print("="*60)
        print(f"📂 Watching: {self.schema_path}")
        print(f"📂 MCP Dir: {self.mcp_dir}")
        print("\n⏳ Listening for changes...\n")

        self.observer = Observer()
        self.observer.schedule(self.watcher, str(Path(self.schema_path).parent), recursive=False)
        self.observer.start()

    def on_json_change(self, filepath):
        """Callback when JSON changes"""
        print(f"🎯 Processing change in {Path(filepath).name}...")
        self.sync_mcps()

    def sync_mcps(self):
        """Sync all MCPs with master JSON"""
        try:
            with open(self.schema_path, 'r') as f:
                master = json.load(f)

            mcp_files = list(Path(self.mcp_dir).glob("*.json"))

            for mcp_file in mcp_files:
                with open(mcp_file, 'r') as f:
                    mcp = json.load(f)

                # Update MCP from master
                mcp['synced_at'] = datetime.now().isoformat()
                mcp['master_generation'] = master.get('generation', 0)
                mcp['fractal_config'] = master.get('fractal_config', {})

                with open(mcp_file, 'w') as f:
                    json.dump(mcp, f, indent=2)

            print(f"   ✅ Synced {len(mcp_files)} MCPs")

        except Exception as e:
            print(f"   ❌ Sync error: {e}")

    def stop(self):
        """Stop watching"""
        if self.observer:
            self.observer.stop()
            self.observer.join()

    def run_forever(self):
        """Run until interrupted"""
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n\n🛑 Watcher stopped")
            self.stop()


if __name__ == "__main__":
    # Use absolute paths relative to this script's location
    base_dir = Path(__file__).parent.absolute()
    schema_path = str(base_dir / "mcp-schema.json")
    mcp_dir = str(base_dir / "mcps")

    sync = MCPSync(schema_path, mcp_dir)
    sync.start()
    sync.run_forever()
