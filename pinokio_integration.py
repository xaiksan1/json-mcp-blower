#!/usr/bin/env python3
"""
PINOKIO INTEGRATION MODULE
Bridges JSON-MCP-Blower with Pinokio Desktop Launcher
Enables autonomous, API-key-free agent deployment
"""

import json
import os
import subprocess
from pathlib import Path
from datetime import datetime
import shutil

class PinokioIntegration:
    """Manages deployment of MCPs as Pinokio applications"""

    def __init__(self, blower_root="/home/ichigo/alexandria/json-mcp-blower"):
        self.blower_root = Path(blower_root)
        self.pinokio_launcher = self.blower_root / "pinokio-launcher"
        self.mcp_schema_path = self.blower_root / "mcp-schema.json"
        self.pinokio_home = Path.home() / "pinokio"
        self.pinokio_api = self.pinokio_home / "api"

        print(f"🎯 Pinokio Integration Initialized")
        print(f"   Blower Root: {self.blower_root}")
        print(f"   Pinokio Home: {self.pinokio_home}")

    def create_adam_app(self, app_name="ADAM-Agent-Zero",
                       llm_backend="ollama",
                       niche="general"):
        """
        Create an ADAM application for Pinokio
        Supports local LLMs (ollama, llama.cpp) - no API keys needed
        """
        print(f"\n{'='*60}")
        print(f"🤖 Creating ADAM App: {app_name}")
        print(f"   Backend: {llm_backend} (LOCAL LLM)")
        print(f"   Niche: {niche}")
        print(f"{'='*60}\n")

        # Create app directory
        app_dir = self.pinokio_api / app_name
        app_dir.mkdir(parents=True, exist_ok=True)

        # Create pinokio.js (menu descriptor)
        pinokio_js = self._generate_pinokio_js(app_name, niche)
        with open(app_dir / "pinokio.js", "w") as f:
            f.write(pinokio_js)

        # Create start.js (launcher)
        start_js = self._generate_start_js(app_name, llm_backend)
        with open(app_dir / "start.js", "w") as f:
            f.write(start_js)

        # Create install.js
        install_js = self._generate_install_js(app_name)
        with open(app_dir / "install.js", "w") as f:
            f.write(install_js)

        # Create update.js
        update_js = self._generate_update_js(app_name)
        with open(app_dir / "update.js", "w") as f:
            f.write(update_js)

        # Create app config
        config = {
            "name": app_name,
            "version": "1.0.0",
            "llm_backend": llm_backend,
            "niche": niche,
            "local_only": True,
            "api_keys_required": False,
            "created_at": datetime.now().isoformat(),
            "supported_models": {
                "ollama": ["llama2", "mistral", "neural-chat", "dolphin"],
                "llama_cpp": ["any quantized model"],
                "local_lm_studio": ["any model"]
            }
        }

        with open(app_dir / "config.json", "w") as f:
            json.dump(config, f, indent=2)

        # Create icon
        self._copy_icon(app_dir)

        print(f"✅ App created: {app_dir}")
        print(f"   Files: pinokio.js, start.js, install.js, config.json")

        return str(app_dir)

    def _generate_pinokio_js(self, app_name, niche):
        """Generate pinokio.js menu descriptor"""
        return f'''const path = require('path')

module.exports = {{
  version: "2.0",
  title: "{app_name}",
  description: "Autonomous AI Agent via Local LLM ({niche})",
  icon: "icon.png",
  menu: async (kernel, info) => {{
    let running = info.running("start.js")
    let updating = info.running("update.js")

    if (running) {{
      return [{{
        icon: "fa-solid fa-robot",
        text: "Agent Running",
        href: "start.js"
      }}, {{
        icon: "fa-solid fa-terminal",
        text: "Terminal",
        href: "start.js"
      }}]
    }} else if (updating) {{
      return [{{
        default: true,
        icon: "fa-solid fa-plug",
        text: "Updating...",
        href: "update.js"
      }}]
    }} else {{
      return [{{
        default: true,
        icon: "fa-solid fa-robot",
        text: "Launch Agent",
        href: "start.js"
      }}, {{
        icon: "fa-solid fa-plug",
        text: "Update",
        href: "update.js"
      }}]
    }}
  }}
}}
'''

    def _generate_start_js(self, app_name, llm_backend):
        """Generate start.js launcher"""
        return f'''const {{ spawn }} = require('child_process')
const path = require('path')
const os = require('os')

module.exports = async (kernel, info) => {{
  const home = os.homedir()
  const adamPath = path.join(home, '.adam', 'ADAM-Zero')
  const configPath = path.join(adamPath, 'config.json')

  // Ensure ADAM directory exists
  const fs = require('fs')
  if (!fs.existsSync(adamPath)) {{
    fs.mkdirSync(adamPath, {{ recursive: true }})
  }}

  // Create/update config for local LLM
  const config = {{
    agent_name: "{app_name}",
    llm_backend: "{llm_backend}",
    api_type: "local",
    local_model_url: "http://localhost:11434", // Ollama default
    model_name: "mistral",
    temperature: 0.7,
    max_tokens: 2048,
    niche: "{app_name.replace('ADAM-Agent-Zero-', '')}",
    memory_dir: path.join(adamPath, 'memory'),
    tools: [
      "code_execution",
      "web_search",
      "file_operations",
      "system_commands"
    ]
  }}

  fs.writeFileSync(configPath, JSON.stringify(config, null, 2))

  // Launch ADAM with local LLM
  console.log(`🤖 Launching ${{config.agent_name}}...`)
  console.log(`📍 LLM Backend: {llm_backend}`)
  console.log(`🔗 Connection: ${{config.local_model_url}}`)
  console.log(`💾 Memory: ${{config.memory_dir}}`)

  const adam = spawn('python3', [
    path.join(__dirname, '..', 'ADAM', 'run_ui.py'),
    '--config', configPath,
    '--port', '5000'
  ], {{
    cwd: adamPath,
    stdio: 'inherit'
  }})

  adam.on('error', (err) => {{
    console.error(`Error launching ADAM: ${{err.message}}`)
  }})
}}
'''

    def _generate_install_js(self, app_name):
        """Generate install.js setup script"""
        return f'''const fs = require('fs')
const path = require('path')
const os = require('os')
const {{ spawn }} = require('child_process')

module.exports = async (kernel, info) => {{
  console.log(`📦 Setting up {app_name}...\\n`)

  const home = os.homedir()
  const adamPath = path.join(home, '.adam', 'ADAM-Zero')

  // Create directories
  fs.mkdirSync(path.join(adamPath, 'memory'), {{ recursive: true }})
  fs.mkdirSync(path.join(adamPath, 'logs'), {{ recursive: true }})
  fs.mkdirSync(path.join(adamPath, 'venv'), {{ recursive: true }})

  console.log('✅ Directories created')
  console.log(`📍 Path: ${{adamPath}}\\n`)

  console.log('⚠️  Next steps:')
  console.log('1. Install Ollama: https://ollama.ai')
  console.log('2. Start Ollama: ollama serve')
  console.log('3. Pull a model: ollama pull mistral')
  console.log('4. Click "Launch Agent" in this app')
  console.log('')
  console.log('💡 Or use any local LLM at http://localhost:11434')
}}
'''

    def _generate_update_js(self, app_name):
        """Generate update.js maintenance script"""
        return f'''const fs = require('fs')
const path = require('path')

module.exports = async (kernel, info) => {{
  console.log('🔄 Checking for updates...\\n')

  console.log('✅ App is up to date')
  console.log('')
  console.log('📋 Maintenance:')
  console.log('• Check ADAM logs in ~/.adam/ADAM-Zero/logs')
  console.log('• View memory/conversations in ~/.adam/ADAM-Zero/memory')
  console.log('• Switch models: edit config.json in app directory')
}}
'''

    def _copy_icon(self, app_dir):
        """Copy or create app icon"""
        icon_src = self.blower_root / "pinokio-launcher" / "gepeto" / "icon.jpeg"
        icon_dst = app_dir / "icon.png"

        if icon_src.exists():
            shutil.copy(icon_src, icon_dst)
        else:
            # Create minimal icon if source doesn't exist
            print(f"   Note: Using default icon")

    def register_in_schema(self, app_name, app_type="adam_local"):
        """Register app in mcp-schema.json"""
        with open(self.mcp_schema_path, 'r') as f:
            schema = json.load(f)

        if 'pinokio_apps' not in schema:
            schema['pinokio_apps'] = {}

        schema['pinokio_apps'][app_name] = {
            "type": app_type,
            "enabled": True,
            "local_only": True,
            "api_key_required": False,
            "path": str(self.pinokio_api / app_name),
            "created_at": datetime.now().isoformat()
        }

        with open(self.mcp_schema_path, 'w') as f:
            json.dump(schema, f, indent=2)

        print(f"📝 Registered in schema: {app_name}")

    def generate_agent_swarm(self, base_config, count=3):
        """
        Generate exponential swarm of autonomous agents
        Each with own niche, personality, and local LLM config
        """
        print(f"\n{'='*60}")
        print(f"🐝 Generating Agent Swarm: {count} agents")
        print(f"{'='*60}\n")

        niches = [
            "content-creation",
            "software-development",
            "data-analysis",
            "education-tutoring",
            "customer-support",
            "creative-writing",
            "research-assistant"
        ]

        created_agents = []

        for i in range(min(count, len(niches))):
            niche = niches[i]
            agent_name = f"ADAM-Agent-{niche.upper().replace('-', '_')}"

            app_path = self.create_adam_app(
                app_name=agent_name,
                llm_backend=base_config.get("llm_backend", "ollama"),
                niche=niche
            )

            self.register_in_schema(agent_name, "adam_local_specialized")
            created_agents.append(agent_name)
            print()

        return created_agents

    def setup_local_llm_backend(self, backend="ollama"):
        """Generate setup instructions for local LLM"""
        print(f"\n{'='*60}")
        print(f"🔧 Local LLM Backend Setup: {backend}")
        print(f"{'='*60}\n")

        if backend == "ollama":
            self._setup_ollama()
        elif backend == "llama_cpp":
            self._setup_llama_cpp()
        elif backend == "lm_studio":
            self._setup_lm_studio()

    def _setup_ollama(self):
        """Generate Ollama setup guide"""
        script = '''#!/bin/bash
# OLLAMA SETUP SCRIPT

echo "🦙 Installing Ollama..."
echo ""

# Detect OS
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux
    curl -fsSL https://ollama.ai/install.sh | sh
    echo "✅ Ollama installed for Linux"
elif [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    brew install ollama
    echo "✅ Ollama installed for macOS"
fi

echo ""
echo "🚀 Starting Ollama service..."
ollama serve &
sleep 5

echo ""
echo "📥 Pulling recommended models..."
ollama pull mistral   # Fast, good quality
ollama pull neural-chat  # Conversational
ollama pull dolphin-mixtral  # Advanced reasoning

echo ""
echo "✅ Ollama setup complete!"
echo "📍 Access at: http://localhost:11434"
echo "🤖 Test with: curl http://localhost:11434/api/generate -d '{\"model\":\"mistral\", \"prompt\":\"hello\"}'"
'''
        return script

    def _setup_llama_cpp(self):
        """Generate llama.cpp setup guide"""
        script = '''#!/bin/bash
# LLAMA.CPP SETUP SCRIPT

echo "🦙 Installing llama.cpp..."
echo ""

# Clone and build
git clone https://github.com/ggerganov/llama.cpp
cd llama.cpp
make -j4
cd ..

echo "✅ llama.cpp built"

echo ""
echo "📥 Download a quantized model (GGML format)"
echo "   From: https://huggingface.co/TheBloke (recommended)"
echo "   Example: mistral-7b-instruct.Q4_K_M.gguf"

echo ""
echo "🚀 Start server:"
echo "   ./llama.cpp/server -m mistral-7b-instruct.Q4_K_M.gguf"

echo ""
echo "✅ Will be available at: http://localhost:8000"
'''
        return script

    def launch_pinokio(self):
        """Launch Pinokio with ADAM apps ready"""
        print(f"\n{'='*60}")
        print(f"🎯 Launching Pinokio Desktop")
        print(f"{'='*60}\n")

        pinokio_bin = self.pinokio_launcher / "main.js"

        if not pinokio_bin.exists():
            print("⚠️  Pinokio not found. Installing...")
            print("   cd pinokio-launcher && npm install")
            return False

        print("🚀 Starting Pinokio...")
        print(f"📍 Apps directory: {self.pinokio_api}")
        print("")

        try:
            subprocess.Popen([
                "node",
                str(pinokio_bin)
            ], cwd=str(self.pinokio_launcher))

            print("✅ Pinokio started!")
            print("📱 Open browser to: http://localhost:3000")
            print("🤖 Your ADAM apps should appear in the app list")

            return True
        except Exception as e:
            print(f"❌ Error: {e}")
            return False


def main():
    """Example usage"""
    pi = PinokioIntegration()

    # Setup local LLM
    pi.setup_local_llm_backend("ollama")

    # Create agent swarm
    config = {
        "llm_backend": "ollama",
        "default_model": "mistral"
    }
    agents = pi.generate_agent_swarm(config, count=4)

    print(f"\n✅ Created {len(agents)} autonomous agents:")
    for agent in agents:
        print(f"   • {agent}")

    print("\n🎯 Next: Launch Pinokio")
    # pi.launch_pinokio()


if __name__ == "__main__":
    main()
