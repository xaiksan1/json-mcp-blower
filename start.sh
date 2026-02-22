#!/bin/bash

# JSON-MCP-BLOWER: Start the Fractal System
# Creates MCPs exponentially, syncs in real-time!

echo ""
echo "╔════════════════════════════════════════════════════════╗"
echo "║     🔥 JSON-MCP-BLOWER: FRACTAL BOOTSTRAP SYSTEM 🔥   ║"
echo "╚════════════════════════════════════════════════════════╝"
echo ""

BLOWER_DIR="/home/ichigo/alexandria/json-mcp-blower"
cd "$BLOWER_DIR" || exit

# Check dependencies
echo "📦 Checking dependencies..."
python3 -c "import watchdog" 2>/dev/null || {
    echo "⚠️  Installing watchdog..."
    pip3 install watchdog
}

echo ""
echo "═══════════════════════════════════════════════════════════"
echo "🚀 STARTING COMPONENTS"
echo "═══════════════════════════════════════════════════════════"
echo ""

# Start JSON Watcher (Terminal 1)
echo "1️⃣  Starting JSON-Watcher (real-time sync)..."
echo "   📡 Watching: $BLOWER_DIR/mcp-schema.json"
python3 json_watcher.py &
WATCHER_PID=$!
sleep 1

echo ""

# Start Bootstrap Loop (Terminal 2)
if [[ "$1" == "--creative" ]]; then
  echo "2️⃣  Starting Creative Swarm Bootstrap..."
  python3 creative_swarm_bootstrap.py &
else
  echo "2️⃣  Starting Generic Bootstrap-Loop (exponential generation)..."
  echo "   (Use --creative to run the creative swarm bootstrap)"
  python3 bootstrap_loop.py &
fi
BOOTSTRAP_PID=$!
sleep 1

echo ""
echo "═══════════════════════════════════════════════════════════"
echo "✅ SYSTEM RUNNING"
echo "═══════════════════════════════════════════════════════════"
echo ""
echo "🎯 What's happening:"
echo "   • A bootstrap loop is generating MCPs"
echo "   • JSON-Watcher is monitoring for changes"
echo "   • Modify mcp-schema.json → All MCPs sync INSTANTLY"
echo ""
echo "📂 Generated MCPs: $BLOWER_DIR/mcps/"
echo "📄 Master Schema: $BLOWER_DIR/mcp-schema.json"
echo ""
echo "💡 Try modifying mcp-schema.json:"
echo "   - Change 'growth_rate' from 2.0 to 3.0"
echo "   - Save the file"
echo "   - Watch the watcher detect the change!"
echo ""
echo "🛑 To stop: Press Ctrl+C"
echo ""

# Wait for both processes
wait $WATCHER_PID $BOOTSTRAP_PID

echo ""
echo "════════════════════════════════════════════════════════"
echo "🎆 BLOWER SYSTEM SHUTDOWN"
echo "════════════════════════════════════════════════════════"
