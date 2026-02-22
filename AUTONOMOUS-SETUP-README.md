# 🎯 AUTONOMOUS ADAM SETUP

## TL;DR (30 seconds)

```bash
# Terminal 1: Local LLM (free, no API keys)
brew install ollama && ollama serve

# Terminal 2: Run setup + launch
cd ~/alexandria/json-mcp-blower
bash setup_autonomous_adam.sh
cd pinokio-launcher && npm start

# Open: http://localhost:3000
# Click any ADAM-Agent-* app → Done! 🚀
```

**Result**: Unlimited autonomous AI agents, zero API costs, complete privacy.

---

## What You're Getting

| Before | After |
|--------|-------|
| 💰 Pay $0.01-0.10 per request | 🆓 Free (local) |
| 🔐 Data goes to Anthropic/OpenAI/Google | 🔒 Everything stays local |
| ⏳ API rate limits, quota management | ♾️ Unlimited inference |
| 😩 Install API keys everywhere | 🎉 One-time Ollama install |
| 🤔 "Is my API key exposed?" | ✅ No external connections |

---

## Files Created for You

```
json-mcp-blower/
├── pinokio_integration.py              ← Core integration (creates apps)
├── setup_autonomous_adam.sh            ← One-click setup script
├── test_autonomous_setup.py            ← Verification test
├── AUTONOMOUS-ADAM-GUIDE.md            ← Full reference guide
├── AUTONOMOUS-SETUP-README.md          ← This file (quick start)
└── pinokio-launcher/                   ← Desktop app launcher
    ├── main.js
    ├── full.js
    ├── gepeto/                         ← App generator
    └── psp/                            ← Theme framework
```

---

## How It Works (Simple Version)

```
┌─ OLLAMA (http://localhost:11434)
│  ├─ Runs local LLM (Mistral, Llama, etc.)
│  └─ 100% offline, no API keys
│
├─ PINOKIO (http://localhost:3000)
│  ├─ Desktop app launcher
│  └─ Shows all ADAM-Agent-* apps
│
├─ ADAM Agents
│  ├─ ADAM-Agent-Content-Creation
│  ├─ ADAM-Agent-Development
│  ├─ ADAM-Agent-DataAnalysis
│  └─ + N more (auto-generated)
│
└─ JSON-MCP-BLOWER (Multiplier)
   └─ Edit mcp-schema.json → Auto-generate infinite agents
```

---

## Step 1: Install Local LLM

### Option A: Ollama (Easiest - Recommended)

```bash
# Install
brew install ollama

# Start (keep terminal open)
ollama serve

# In another terminal, pull models
ollama pull mistral              # Fast, great quality
ollama pull neural-chat          # Conversational
```

**Done!** Ollama is now running at `http://localhost:11434`

### Option B: llama.cpp (Most Control)

```bash
# Build
git clone https://github.com/ggerganov/llama.cpp && cd llama.cpp && make -j4

# Download model from HuggingFace
# Then start server
./server -m mistral-7b-instruct.Q4_K_M.gguf
```

### Option C: LM Studio (GUI)

- Download from https://lmstudio.ai
- Click "Start server"
- Done!

---

## Step 2: Run Autonomous ADAM Setup

```bash
cd ~/alexandria/json-mcp-blower

# Run the setup (creates all the files + directories)
bash setup_autonomous_adam.sh
```

This will:
- ✅ Create `~/.adam/ADAM-Zero/` directory structure
- ✅ Generate 4 ADAM agents (different niches)
- ✅ Configure them to use Ollama
- ✅ Register them in Pinokio

Output: `~/.adam/ADAM-Zero/QUICKSTART.md` (reference guide)

---

## Step 3: Launch Pinokio

```bash
cd ~/alexandria/json-mcp-blower/pinokio-launcher

# Install dependencies (first time only)
npm install

# Start Pinokio
npm start
```

Pinokio opens automatically at `http://localhost:3000`

You should see:
- ADAM-Agent-Content-Creation
- ADAM-Agent-Development
- ADAM-Agent-DataAnalysis
- ADAM-Agent-Education

---

## Step 4: Launch an Agent

1. Click on any **ADAM-Agent-*** in Pinokio
2. Click the **"Launch Agent"** button (red)
3. Wait ~2 seconds for startup
4. Agent opens at `http://localhost:5000`
5. Start chatting!

---

## Creating More Agents

### Quick Way (Python one-liner)

```bash
cd ~/alexandria/json-mcp-blower

python3 << 'EOF'
from pinokio_integration import PinokioIntegration
pi = PinokioIntegration()
pi.generate_agent_swarm({'llm_backend': 'ollama'}, count=5)
EOF

# Reload Pinokio (F5) to see new agents
```

### Custom Agent

```bash
cd ~/alexandria/json-mcp-blower

python3 << 'EOF'
from pinokio_integration import PinokioIntegration

pi = PinokioIntegration()
pi.create_adam_app(
    app_name="ADAM-Agent-MySpecialty",
    llm_backend="ollama",
    niche="my-custom-niche"
)
EOF
```

---

## Exponential Growth (Advanced)

Use JSON-MCP-Blower to spawn unlimited agents:

```bash
cd ~/alexandria/json-mcp-blower

# Watch mcp-schema.json for changes
./start.sh

# In another terminal, modify mcp-schema.json
# → Agents auto-generate!
# → No restart needed!
```

---

## Troubleshooting

### "Connection refused" / "Cannot connect to localhost:11434"

```
✅ Solution: Start Ollama in another terminal
   ollama serve
```

### "Model not found" / "mistral not found"

```
✅ Solution: Pull the model
   ollama pull mistral
```

### Agent loads slowly

```
✅ Use faster model:
   Edit: ~/pinokio/api/ADAM-Agent-*/config.json
   Change: "default_model": "mistral"  (fast)
   Skip:   "default_model": "dolphin-mixtral"  (slower, more powerful)
```

### Agents not showing in Pinokio

```
✅ Solution:
   1. Reload browser (F5)
   2. Check agents exist: ls ~/pinokio/api/ | grep ADAM
   3. Check Pinokio logs: ~/.pinokio/logs/
```

---

## What Gets Saved

All data stays on **your machine**:

```
~/.adam/ADAM-Zero/
├── memory/              ← All conversations saved here
├── logs/                ← Agent execution logs
└── configs/             ← Configuration files
```

**Privacy guarantee**: No data ever leaves your computer.

---

## Switching Models / Backends

### Change Default Model

```bash
nano ~/pinokio/api/ADAM-Agent-Content-Creation/config.json
# Change: "default_model": "mistral"
# To:     "default_model": "neural-chat"
```

### Switch to Different Backend

Edit `~/.adam/ADAM-Zero/configs/llm_config.json`:

```json
{
  "default_backend": "ollama",     // or: "llama_cpp", "lm_studio"
  "fallback_backends": ["llama_cpp", "lm_studio"]
}
```

### List Available Models (Ollama)

```bash
ollama list
# or
curl http://localhost:11434/api/tags | jq
```

---

## Next Level: Agent Swarms

Want unlimited agents running simultaneously?

```bash
python3 << 'EOF'
from pinokio_integration import PinokioIntegration

pi = PinokioIntegration()

# Create 32 agents (exponential growth)
# Gen 0: 1 agent
# Gen 1: 2 agents
# Gen 2: 4 agents
# Gen 3: 8 agents
# Gen 4: 16 agents
# Total: 31 agents

for generation in range(5):
    count = 2 ** generation
    pi.generate_agent_swarm(
        base_config={"llm_backend": "ollama"},
        count=count
    )

print("✅ Generated 31-agent swarm")
EOF
```

All 31 agents:
- Run independently
- Share same Ollama backend
- Each has unique personality/niche
- Appear in Pinokio UI

---

## Performance Guide

### For Laptops / Limited Resources

```bash
# Use tiny models
ollama pull phi             # 2.7B, very fast
ollama pull mistral:7b-q4   # 7B quantized

# Start 1-2 agents
python3 -c "
from pinokio_integration import PinokioIntegration
pi = PinokioIntegration()
pi.generate_agent_swarm({'llm_backend': 'ollama'}, count=2)
"

# Monitor: top (check CPU/RAM)
```

### For Desktops / Good Hardware

```bash
# Use better models
ollama pull dolphin-mixtral  # 8x7B, powerful
ollama pull llama2:13b       # 13B unquantized

# Start more agents (8-16)
python3 -c "
from pinokio_integration import PinokioIntegration
pi = PinokioIntegration()
pi.generate_agent_swarm({'llm_backend': 'ollama'}, count=8)
"
```

### For GPU Systems

```bash
# Use unquantized models (fastest with GPU)
ollama pull llama2:70b       # 70B unquantized (requires GPU)

# Set CUDA env vars if needed
export CUDA_VISIBLE_DEVICES=0  # Use first GPU
```

---

## Architecture Overview

### Data Flow

```
User → Pinokio UI
         ↓
Agent (ADAM) Receives message
         ↓
Calls Ollama API (local)
         ↓
Ollama infers (runs on your machine)
         ↓
Agent generates response
         ↓
Saves to ~/.adam/ADAM-Zero/memory/
         ↓
Display in browser
```

**Key Point**: No external APIs, no vendor lock-in, all local.

### Agent Lifecycle

```
1. Launch → Pinokio calls ~/pinokio/api/ADAM-Agent-*/start.js
2. Startup → Loads config, connects to Ollama
3. Memory → Loads previous conversations
4. Chat → User sends message
5. Inference → Ollama processes locally
6. Response → Returns answer
7. Save → Saves to memory
8. Repeat → Ready for next message
```

---

## Cost Comparison

### Per Month (Typical Usage)

| Provider | Cost/Month | Setup | Privacy |
|----------|-----------|-------|---------|
| OpenAI (GPT-4) | $100-500 | API key | ❌ Cloud |
| Anthropic (Claude) | $200-1000 | API key | ❌ Cloud |
| Google (Gemini) | $100-300 | API key | ❌ Cloud |
| **Ollama (Local)** | **$0** | One install | **✅ Local** |

**Savings**: $100-1000/month with more privacy!

---

## Security Notes

### What's Transmitted

- ❌ Nothing (completely local)
- All inference happens on your machine
- All data stored on your machine
- No network calls to external services

### Compare to API-Based

- ❌ API keys stored (risky)
- ❌ Data sent to vendor
- ❌ Conversations logged remotely
- ❌ Vulnerable to breaches

### Your System

- ✅ Keys never created
- ✅ Nothing leaves machine
- ✅ Complete data control
- ✅ No external breach risk

---

## Advanced: Custom Agents

Create agents with custom personalities/behaviors:

```bash
# Edit agent config
nano ~/pinokio/api/ADAM-Agent-YourNiche/config.json

{
  "name": "ADAM-Agent-YourNiche",
  "llm_backend": "ollama",
  "default_model": "mistral",
  "niche": "your-niche",
  "system_prompt": "You are...",
  "temperature": 0.7,
  "max_tokens": 2048
}
```

Restart agent to apply changes.

---

## Getting Help

### Quick Reference
- **AUTONOMOUS-ADAM-GUIDE.md** - Full guide (read this!)
- **QUICKSTART.md** in ~/.adam/ADAM-Zero/
- **ADAM docs**: ~/alexandria/ADAM/CLAUDE.md
- **JSON-MCP-Blower**: ~/alexandria/json-mcp-blower/README.md

### Still Stuck?

Check:
1. Is Ollama running? `curl http://localhost:11434/api/tags`
2. Are agents created? `ls ~/pinokio/api/ | grep ADAM`
3. Check logs: `~/.adam/ADAM-Zero/logs/`

---

## The Philosophy

**Before**:
- Dependent on vendors
- High costs
- Privacy concerns
- Rate limit anxiety

**After**:
- Independent (self-hosted)
- Zero marginal cost
- Complete privacy
- Unlimited scale

**The key insight**: Local LLMs are now good enough. Why pay?

---

## 🎉 You're Done!

**You now have**:
- ✅ Autonomous AI agents (4+ created)
- ✅ Zero API costs
- ✅ 100% local inference
- ✅ Unlimited exponential scaling
- ✅ Complete privacy

**Next**:
1. ✅ Follow steps above
2. ✅ Start using agents
3. ✅ Create more when needed
4. ✅ Scale to 100+ agents when ready

Welcome to the future of independent AI computing! 🚀

---

**Version**: 1.0 | **Status**: Production Ready | **Cost**: $0
