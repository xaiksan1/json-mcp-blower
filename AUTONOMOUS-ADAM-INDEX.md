# 📚 Autonomous ADAM Documentation Index

## 🚀 Start Here (Choose Your Style)

| Style | File | Time | Best For |
|-------|------|------|----------|
| **⚡ Ultra-Quick** | [AUTONOMOUS-QUICKSTART.md](AUTONOMOUS-QUICKSTART.md) | 5 min | Just want it working |
| **📋 Step-by-Step** | [AUTONOMOUS-SETUP-README.md](AUTONOMOUS-SETUP-README.md) | 15 min | Want details |
| **📖 Complete Reference** | [AUTONOMOUS-ADAM-GUIDE.md](AUTONOMOUS-ADAM-GUIDE.md) | 45 min | Want to understand everything |
| **🔍 Verify Setup** | `python3 test_autonomous_setup.py` | 1 min | Check if ready |

---

## 📂 Files Created

### Core Integration
```
pinokio_integration.py              ← Main module (creates ADAM apps)
  Functions:
  • create_adam_app()               ← Create single agent
  • generate_agent_swarm()          ← Create N agents
  • setup_local_llm_backend()       ← Configure LLM
  • register_in_schema()            ← Register in MCP system
  • launch_pinokio()                ← Start desktop UI
```

### Installation & Verification
```
setup_autonomous_adam.sh            ← One-command setup
  • Checks Python/Node/npm
  • Creates ~/.adam directories
  • Generates initial agents
  • Creates config files
  • Prints quickstart guide

test_autonomous_setup.py            ← Verification script
  • Checks all components
  • Tests Python module import
  • Verifies directory structure
  • Lists next steps
```

### Documentation
```
AUTONOMOUS-QUICKSTART.md            ← 5-minute quick start
AUTONOMOUS-SETUP-README.md          ← Detailed setup guide
AUTONOMOUS-ADAM-GUIDE.md            ← Complete reference
AUTONOMOUS-ADAM-INDEX.md            ← This file

After setup:
~/.adam/ADAM-Zero/QUICKSTART.md     ← Auto-generated quick reference
```

### Desktop Application
```
pinokio-launcher/                   ← Electron desktop app
  ├── main.js                       ← Entry point
  ├── full.js                       ← Desktop UI
  ├── package.json                  ← Dependencies
  ├── gepeto/                       ← App generator
  └── psp/                          ← Theme framework
```

---

## 🎯 Workflow by Use Case

### Just Want It Working (5 min)

```bash
# 1. Install LLM
brew install ollama && ollama serve

# 2. Setup + Launch
cd ~/alexandria/json-mcp-blower
bash setup_autonomous_adam.sh
cd pinokio-launcher && npm start

# 3. Click agents in Pinokio UI
# Done! ✅
```

→ Read: [AUTONOMOUS-QUICKSTART.md](AUTONOMOUS-QUICKSTART.md)

---

### Want to Understand the System (45 min)

```bash
# 1. Read intro
cat AUTONOMOUS-SETUP-README.md

# 2. Run verification
python3 test_autonomous_setup.py

# 3. Setup
bash setup_autonomous_adam.sh

# 4. Read full guide
cat AUTONOMOUS-ADAM-GUIDE.md

# 5. Explore code
less pinokio_integration.py
```

→ Read: [AUTONOMOUS-ADAM-GUIDE.md](AUTONOMOUS-ADAM-GUIDE.md)

---

### Want to Create Custom Agents

```bash
# 1. Create agent
python3 << 'EOF'
from pinokio_integration import PinokioIntegration
pi = PinokioIntegration()
pi.create_adam_app(
    app_name="ADAM-Agent-MyNiche",
    llm_backend="ollama",
    niche="my-specialty"
)
EOF

# 2. Customize config
nano ~/pinokio/api/ADAM-Agent-MyNiche/config.json

# 3. Launch
# (appears in Pinokio automatically)
```

→ Read section: "Customization" in [AUTONOMOUS-ADAM-GUIDE.md](AUTONOMOUS-ADAM-GUIDE.md#-customization)

---

### Want Exponential Growth (100+ agents)

```bash
# 1. Run setup
bash setup_autonomous_adam.sh

# 2. Generate swarms
python3 << 'EOF'
from pinokio_integration import PinokioIntegration
pi = PinokioIntegration()
for gen in range(5):
    pi.generate_agent_swarm(
        base_config={"llm_backend": "ollama"},
        count=2**gen
    )
EOF

# 3. Use JSON-MCP-Blower to auto-generate
./start.sh
# Edit mcp-schema.json → agents auto-spawn
```

→ Read: [README.md](README.md) (JSON-MCP-Blower docs)

---

## 🔧 Common Tasks

### Check if Setup is Complete

```bash
python3 test_autonomous_setup.py
```

Expected output: `🎉 ALL CHECKS PASSED`

### Start Everything

```bash
# Terminal 1: LLM
ollama serve

# Terminal 2: Setup + UI
cd ~/alexandria/json-mcp-blower
bash setup_autonomous_adam.sh  # (first time only)
cd pinokio-launcher && npm start

# Terminal 3: Use agents
# Open http://localhost:3000
```

### Create More Agents

```bash
cd ~/alexandria/json-mcp-blower
python3 << 'EOF'
from pinokio_integration import PinokioIntegration
pi = PinokioIntegration()
pi.generate_agent_swarm({'llm_backend': 'ollama'}, count=5)
EOF

# Reload Pinokio (F5) to see them
```

### Switch LLM Backends

Edit `~/.adam/ADAM-Zero/configs/llm_config.json`:
```json
{
  "default_backend": "ollama",    // Change to llama_cpp or lm_studio
  "fallback_backends": ["llama_cpp", "lm_studio"]
}
```

### Change Default Model

Edit `~/pinokio/api/ADAM-Agent-*/config.json`:
```json
{
  "default_model": "mistral"   // Change to neural-chat, dolphin-mixtral, etc.
}
```

### View Agent Logs

```bash
tail -f ~/.adam/ADAM-Zero/logs/*.log
```

### View Conversations

```bash
ls ~/.adam/ADAM-Zero/memory/
```

---

## 📊 Architecture Diagram

```
                    ┌─────────────────┐
                    │   OLLAMA        │
                    │ (Local LLM)     │
                    │ :11434          │
                    └────────┬────────┘
                             │
                    ┌────────v────────┐
                    │  PINOKIO        │
                    │ (Desktop UI)    │
                    │ :3000           │
                    └────────┬────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
    ┌───v────┐          ┌────v────┐          ┌───v────┐
    │ ADAM   │          │  ADAM   │          │  ADAM  │
    │ Agent1 │          │ Agent2  │     ...  │ AgentN │
    │ :5000  │          │ :5001   │          │ :5000N │
    └────────┘          └────────┘          └────────┘
        │                   │                    │
        └───────────────────┼────────────────────┘
                            │
                    ┌───────v────────┐
                    │ ~/.adam/        │
                    │ Memory & Logs   │
                    └────────────────┘
```

Each agent:
- Runs independently
- Connects to Ollama
- Stores memory locally
- Appears in Pinokio UI

---

## 🧠 Key Concepts

### What is Pinokio?

Electron-based desktop app launcher that:
- Shows available apps as clickable tiles
- Runs scripts in isolated directories
- Manages dependencies (npm, pip, conda)
- Provides simple menu system
- One-click install/launch/update

Think: **App Store for command-line scripts**

### What is ADAM?

Agent Zero framework (customizable agentic framework) that:
- Runs AI agents with persistent memory
- Has access to tools (code execution, web search, etc.)
- Stores conversations locally
- Supports any LLM backend
- Completely self-hosted

Think: **ChatGPT but running on your computer**

### What is JSON-MCP-Blower?

Exponential bootstrap system that:
- Reads `mcp-schema.json` for agent configs
- Auto-generates MCPs (agents) from templates
- Watches for changes (real-time sync)
- Implements fractal growth
- Enables infinite agent multiplication

Think: **Factory that creates AI agents exponentially**

### What is Ollama?

Local LLM server that:
- Runs language models on your machine
- Supports many models (Mistral, Llama, etc.)
- No internet required (offline)
- No API keys needed
- Free (costs nothing)

Think: **Private, free ChatGPT server**

---

## 🚨 Troubleshooting Guide

| Problem | Solution | Details |
|---------|----------|---------|
| "Connection refused :11434" | Start Ollama: `ollama serve` | Keep terminal open |
| "Model not found: mistral" | Install model: `ollama pull mistral` | One-time setup |
| Agents not showing in Pinokio | Reload browser (F5) | Cache issue |
| Agent runs very slow | Use smaller model | Switch from dolphin to mistral |
| Port already in use | Change port in start.js | Edit config.json |
| Setup script fails | Check Python version | Need 3.8+ |

Full troubleshooting: [AUTONOMOUS-ADAM-GUIDE.md#-troubleshooting](AUTONOMOUS-ADAM-GUIDE.md#-troubleshooting)

---

## 📈 Performance Targets

| Machine | Recommended | Inference Time |
|---------|------------|-----------------|
| **Laptop** (8GB RAM) | 1-2 agents, Mistral | 5-10 sec per message |
| **Desktop** (16GB RAM) | 4-8 agents, Mistral | 2-5 sec per message |
| **Workstation** (32GB+ RAM) | 16+ agents, Dolphin | < 2 sec per message |
| **GPU System** | Unlimited, Llama70B | < 1 sec per message |

---

## 🎓 Learning Path

1. **Start**: [AUTONOMOUS-QUICKSTART.md](AUTONOMOUS-QUICKSTART.md) (5 min)
2. **Setup**: Run `bash setup_autonomous_adam.sh` (2 min)
3. **Use**: Launch agents in Pinokio (ongoing)
4. **Understand**: [AUTONOMOUS-SETUP-README.md](AUTONOMOUS-SETUP-README.md) (15 min)
5. **Deep Dive**: [AUTONOMOUS-ADAM-GUIDE.md](AUTONOMOUS-ADAM-GUIDE.md) (45 min)
6. **Advanced**: Read `pinokio_integration.py` (code level)
7. **Scale**: Generate agent swarms (100+ agents)

---

## 🔗 Related Documentation

Inside Alexandria:
- **ADAM Full Docs**: `~/alexandria/ADAM/CLAUDE.md`
- **JSON-MCP-Blower**: `~/alexandria/json-mcp-blower/README.md`
- **Root Guide**: `~/alexandria/CLAUDE.md`
- **Filmmaker**: `~/alexandria/filmmaker/README.md`

External:
- **Ollama**: https://ollama.ai
- **Agent Zero**: https://github.com/agent0ai/agent-zero
- **Pinokio**: https://pinokio.computer

---

## 📞 Support

### Quick Questions?

- Check [AUTONOMOUS-QUICKSTART.md](AUTONOMOUS-QUICKSTART.md) (common answers)
- Run `python3 test_autonomous_setup.py` (check status)

### Detailed Help?

- Read [AUTONOMOUS-SETUP-README.md](AUTONOMOUS-SETUP-README.md) (troubleshooting section)
- Search [AUTONOMOUS-ADAM-GUIDE.md](AUTONOMOUS-ADAM-GUIDE.md) (Ctrl+F)

### Still Stuck?

- Check `~/.adam/ADAM-Zero/logs/` for error messages
- Check `~/.pinokio/browser-console-*.log` for browser errors
- Read ADAM docs: `~/alexandria/ADAM/CLAUDE.md`

---

## ✨ What You've Got

After following this guide:

✅ **Unlimited AI Agents**
- Each with unique personality
- Running completely locally
- Zero API costs
- Complete privacy

✅ **Desktop UI**
- Click to launch agents
- Beautiful interface (Pinokio)
- One-command install

✅ **Exponential Growth**
- Auto-generate 100+ agents
- No manual work
- Edit config → agents spawn

✅ **Complete Independence**
- No external APIs needed
- No vendor lock-in
- Works offline
- Forever free

---

## 🎉 You're Ready!

Pick a file and start:

1. **5 min**: [AUTONOMOUS-QUICKSTART.md](AUTONOMOUS-QUICKSTART.md)
2. **15 min**: [AUTONOMOUS-SETUP-README.md](AUTONOMOUS-SETUP-README.md)
3. **45 min**: [AUTONOMOUS-ADAM-GUIDE.md](AUTONOMOUS-ADAM-GUIDE.md)

Then:
```bash
cd ~/alexandria/json-mcp-blower
bash setup_autonomous_adam.sh
cd pinokio-launcher && npm start
```

Open: http://localhost:3000

Click agents. Done! 🚀

---

**Version**: 1.0 | **Status**: Complete | **Cost**: $0
