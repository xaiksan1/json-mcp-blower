# ⚡ AUTONOMOUS ADAM - 5 MINUTE START

## The Goal
Get unlimited autonomous AI agents running locally, zero API keys, zero cost.

---

## Terminal 1: Start Local LLM

```bash
brew install ollama
ollama serve
# Keep this running! (don't close terminal)
```

Pulls models (in another terminal while serving):
```bash
ollama pull mistral
```

✅ Done. Ollama is now at `http://localhost:11434`

---

## Terminal 2: Setup + Launch

```bash
cd ~/alexandria/json-mcp-blower
bash setup_autonomous_adam.sh
cd pinokio-launcher && npm start
```

✅ Pinokio opens at `http://localhost:3000`

---

## Terminal 3: Use Agents

**In Pinokio UI** (http://localhost:3000):

1. See "ADAM-Agent-*" apps (Content-Creation, Development, etc.)
2. Click any agent
3. Click "Launch Agent"
4. Wait 2-3 seconds
5. Opens at http://localhost:5000
6. Start chatting!

✅ Agent is running locally, connected to Ollama

---

## Create More Agents (Optional)

```bash
cd ~/alexandria/json-mcp-blower

python3 << 'EOF'
from pinokio_integration import PinokioIntegration
pi = PinokioIntegration()
pi.generate_agent_swarm({'llm_backend': 'ollama'}, count=10)
EOF

# Reload Pinokio (F5) to see new agents
```

✅ 10 new agents created instantly

---

## That's It! 🎉

**You now have**:
- 4+ autonomous agents (from setup)
- 10 more (from generation above)
- Zero API keys
- Zero cost
- All local

**Cost**: $0/month (just electricity)
**Privacy**: 100% local, nothing external

---

## Troubleshooting (If stuck)

```
❌ "Connection refused"
✅ Check if Ollama is running: curl http://localhost:11434/api/tags

❌ "Model not found"
✅ Pull model: ollama pull mistral

❌ Agents not showing
✅ Reload Pinokio: F5 in browser

❌ Agent runs slow
✅ Use faster model: mistral instead of dolphin-mixtral
```

---

## Need Full Docs?

- **AUTONOMOUS-SETUP-README.md** - Detailed setup
- **AUTONOMOUS-ADAM-GUIDE.md** - Complete reference
- **~/.adam/ADAM-Zero/QUICKSTART.md** - After setup

---

**Time to first agent**: ~5 minutes
**Total cost**: $0
**Forever**: Unlimited agents, no payments

Let's go! 🚀
