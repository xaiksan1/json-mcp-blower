#!/bin/bash

################################################################################
# AUTONOMOUS ADAM SETUP
# Configure ADAM + Pinokio + Local LLM (zero API keys required)
################################################################################

set -e

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
ADAM_DIR="$SCRIPT_DIR/../ADAM"
PINOKIO_DIR="$SCRIPT_DIR/pinokio-launcher"
BLOWER_DIR="$SCRIPT_DIR"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║         AUTONOMOUS ADAM + PINOKIO + LOCAL LLM SETUP            ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Step 1: Check Python
echo -e "${YELLOW}[1/7]${NC} Checking Python..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python3 not found${NC}"
    exit 1
fi
PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo -e "${GREEN}✅ Python $PYTHON_VERSION found${NC}"

# Step 2: Check Node.js
echo -e "${YELLOW}[2/7]${NC} Checking Node.js..."
if ! command -v node &> /dev/null; then
    echo -e "${RED}❌ Node.js not found${NC}"
    echo "   Install from: https://nodejs.org"
    exit 1
fi
NODE_VERSION=$(node --version)
echo -e "${GREEN}✅ $NODE_VERSION found${NC}"

# Step 3: Install Pinokio dependencies
echo -e "${YELLOW}[3/7]${NC} Setting up Pinokio..."
if [ -d "$PINOKIO_DIR" ]; then
    cd "$PINOKIO_DIR"
    if [ ! -d "node_modules" ]; then
        echo "   Installing dependencies..."
        npm install --silent
    fi
    cd "$SCRIPT_DIR"
    echo -e "${GREEN}✅ Pinokio ready${NC}"
else
    echo -e "${RED}❌ Pinokio directory not found at $PINOKIO_DIR${NC}"
    exit 1
fi

# Step 4: Create ~/.adam directory structure
echo -e "${YELLOW}[4/7]${NC} Setting up ADAM home..."
ADAM_HOME="$HOME/.adam"
mkdir -p "$ADAM_HOME/ADAM-Zero/memory"
mkdir -p "$ADAM_HOME/ADAM-Zero/logs"
mkdir -p "$ADAM_HOME/ADAM-Zero/configs"
echo -e "${GREEN}✅ ADAM directories created at $ADAM_HOME${NC}"

# Step 5: Create LLM backend configuration
echo -e "${YELLOW}[5/7]${NC} Configuring local LLM backend..."

LLM_CONFIG="$ADAM_HOME/ADAM-Zero/configs/llm_config.json"
cat > "$LLM_CONFIG" << 'EOF'
{
  "backends": {
    "ollama": {
      "enabled": true,
      "base_url": "http://localhost:11434",
      "models": ["mistral", "neural-chat", "dolphin-mixtral"],
      "default_model": "mistral",
      "description": "Fast, local LLM via Ollama. Install: brew install ollama (or visit ollama.ai)"
    },
    "llama_cpp": {
      "enabled": false,
      "binary_path": "./llama.cpp/server",
      "models": ["quantized_models"],
      "default_model": "mistral-7b-instruct.Q4_K_M.gguf",
      "port": 8000,
      "description": "Locally compiled llama.cpp (requires build)"
    },
    "lm_studio": {
      "enabled": false,
      "base_url": "http://localhost:1234",
      "description": "GUI-based LLM Studio (windows/mac/linux)"
    }
  },
  "default_backend": "ollama",
  "fallback_backends": ["llama_cpp", "lm_studio"],
  "notes": "No API keys required! All models run locally on your machine."
}
EOF

echo -e "${GREEN}✅ LLM configuration created${NC}"
echo "   Config: $LLM_CONFIG"

# Step 6: Generate Pinokio agent apps
echo -e "${YELLOW}[6/7]${NC} Generating autonomous agents..."

python3 << 'PYTHON_SCRIPT'
import sys
sys.path.insert(0, '.')

from pinokio_integration import PinokioIntegration

pi = PinokioIntegration()

# Create diverse agent swarm
agents = pi.generate_agent_swarm(
    base_config={"llm_backend": "ollama"},
    count=4
)

print(f"\n✅ Generated {len(agents)} autonomous agents")
for agent in agents:
    print(f"   • {agent}")

PYTHON_SCRIPT

echo -e "${GREEN}✅ Agents created${NC}"

# Step 7: Create quick-start guide
echo -e "${YELLOW}[7/7]${NC} Creating documentation..."

QUICKSTART="$ADAM_HOME/ADAM-Zero/QUICKSTART.md"
cat > "$QUICKSTART" << 'EOF'
# 🤖 Autonomous ADAM Setup - Quick Start

## What You Have
- **Pinokio**: Desktop app launcher (zero setup)
- **ADAM**: Agent Zero framework (local only)
- **Ollama**: Fast local LLM (free, no API keys)
- **Infinite Agents**: Auto-spawn agents via JSON-MCP-Blower

## Step 1: Start Ollama (Terminal 1)
```bash
# Install if needed
brew install ollama  # macOS
# or visit https://ollama.ai for Linux/Windows

# Start server
ollama serve

# In another terminal, pull models:
ollama pull mistral
ollama pull neural-chat
```

## Step 2: Launch Pinokio (Terminal 2)
```bash
cd ~/alexandria/json-mcp-blower/pinokio-launcher
npm start
# Opens http://localhost:3000
```

## Step 3: Start an Agent
- Look for "ADAM-Agent-*" apps in Pinokio
- Click "Launch Agent"
- Agent connects to Ollama automatically
- Access at http://localhost:5000

## Step 4: Create More Agents (Optional)
```bash
cd ~/alexandria/json-mcp-blower
python3 -c "
from pinokio_integration import PinokioIntegration
pi = PinokioIntegration()
pi.generate_agent_swarm({'llm_backend': 'ollama'}, count=5)
"
```

## Configuration
Edit `~/.adam/ADAM-Zero/configs/llm_config.json` to:
- Switch backends (ollama → llama.cpp → lm_studio)
- Change default models
- Adjust performance settings

## 💡 Tips
- **Faster inference**: Use smaller models (mistral instead of dolphin)
- **More power**: Use more models in parallel (different agents = different models)
- **Custom agents**: Edit Pinokio app configs in `~/pinokio/api/ADAM-Agent-*`

## 🚨 Troubleshooting
```
❌ "Connection refused" → Start ollama serve
❌ "Model not found" → ollama pull mistral
❌ "Port 5000 in use" → Edit start.js, change port
```

## 📊 Next: Exponential Growth
Once comfortable, use JSON-MCP-Blower to spawn unlimited agents:
```bash
cd ~/alexandria/json-mcp-blower
./start.sh  # Watches mcp-schema.json for changes
# Modify mcp-schema.json → Agents auto-generate!
```

---
**Status**: ✅ Completely autonomous, zero API costs, local only
**Support**: Read ~/alexandria/ADAM/CLAUDE.md for full ADAM docs
EOF

echo -e "${GREEN}✅ Quick start guide created${NC}"
echo "   Location: $QUICKSTART"

# Final summary
echo ""
echo -e "${BLUE}╔════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║                    🎉 SETUP COMPLETE 🎉                        ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════════╝${NC}"
echo ""

echo -e "${GREEN}📋 Next Steps:${NC}"
echo ""
echo "1️⃣  Start Ollama (Local LLM):"
echo -e "   ${YELLOW}ollama serve${NC}"
echo ""
echo "2️⃣  Launch Pinokio Desktop:"
echo -e "   ${YELLOW}cd $PINOKIO_DIR && npm start${NC}"
echo ""
echo "3️⃣  Open Pinokio:"
echo -e "   ${YELLOW}http://localhost:3000${NC}"
echo ""
echo "4️⃣  Click on ADAM-Agent-* apps to launch agents"
echo ""
echo -e "${BLUE}💡 All agents run LOCALLY - no API keys, no costs, complete privacy!${NC}"
echo ""
echo -e "${YELLOW}📚 Full Guide:${NC} $QUICKSTART"
echo ""
