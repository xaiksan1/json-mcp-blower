#!/usr/bin/env python3
"""
Quick verification test for autonomous ADAM setup
Checks all components are in place
"""

import os
import json
import sys
from pathlib import Path

def test_structure():
    """Verify directory structure"""
    print("\n" + "="*60)
    print("🔍 CHECKING AUTONOMOUS ADAM SETUP")
    print("="*60 + "\n")

    blower_root = Path("/home/ichigo/alexandria/json-mcp-blower")
    checks = {
        "pinokio-launcher exists": (blower_root / "pinokio-launcher").exists(),
        "pinokio_integration.py exists": (blower_root / "pinokio_integration.py").exists(),
        "setup_autonomous_adam.sh exists": (blower_root / "setup_autonomous_adam.sh").exists(),
        "mcp-schema.json exists": (blower_root / "mcp-schema.json").exists(),
        "AUTONOMOUS-ADAM-GUIDE.md exists": (blower_root / "AUTONOMOUS-ADAM-GUIDE.md").exists(),
    }

    all_good = True
    for check_name, result in checks.items():
        status = "✅" if result else "❌"
        print(f"{status} {check_name}")
        all_good = all_good and result

    return all_good

def test_pinokio():
    """Verify Pinokio structure"""
    print("\n" + "-"*60)
    print("📦 PINOKIO COMPONENTS")
    print("-"*60 + "\n")

    pinokio_dir = Path("/home/ichigo/alexandria/json-mcp-blower/pinokio-launcher")

    files = [
        ("main.js", "Entry point"),
        ("full.js", "Desktop UI"),
        ("package.json", "Dependencies"),
        ("gepeto", "App generator (directory)"),
        ("psp", "Theme framework (directory)"),
    ]

    all_good = True
    for filename, description in files:
        path = pinokio_dir / filename
        exists = path.exists()
        status = "✅" if exists else "❌"
        print(f"{status} {filename:20} - {description}")
        all_good = all_good and exists

    return all_good

def test_python_module():
    """Test if pinokio_integration can be imported"""
    print("\n" + "-"*60)
    print("🐍 PYTHON MODULE")
    print("-"*60 + "\n")

    try:
        import sys
        sys.path.insert(0, "/home/ichigo/alexandria/json-mcp-blower")
        from pinokio_integration import PinokioIntegration

        print("✅ pinokio_integration.py imports successfully")
        print("✅ PinokioIntegration class available")

        # Try instantiating
        pi = PinokioIntegration()
        print("✅ PinokioIntegration() instantiates")
        print(f"   Pinokio home: {pi.pinokio_home}")

        return True
    except Exception as e:
        print(f"❌ Failed to import: {e}")
        return False

def test_dependencies():
    """Check if required tools are available"""
    print("\n" + "-"*60)
    print("🔧 REQUIRED TOOLS")
    print("-"*60 + "\n")

    tools = {
        "python3": "Python 3",
        "node": "Node.js",
        "npm": "NPM",
    }

    all_good = True
    for cmd, name in tools.items():
        ret = os.system(f"which {cmd} > /dev/null 2>&1")
        exists = ret == 0
        status = "✅" if exists else "❌"
        print(f"{status} {name:20} ({cmd})")
        all_good = all_good and exists

    return all_good

def test_mcp_schema():
    """Check mcp-schema.json structure"""
    print("\n" + "-"*60)
    print("📋 MCP SCHEMA")
    print("-"*60 + "\n")

    schema_path = Path("/home/ichigo/alexandria/json-mcp-blower/mcp-schema.json")

    if not schema_path.exists():
        print("❌ mcp-schema.json not found")
        return False

    try:
        with open(schema_path, 'r') as f:
            schema = json.load(f)

        required_keys = ["mcp_registry", "mcp_templates", "fractal_config"]
        all_good = True

        for key in required_keys:
            exists = key in schema
            status = "✅" if exists else "❌"
            print(f"{status} {key}")
            all_good = all_good and exists

        if "pinokio_apps" in schema:
            print(f"✅ pinokio_apps (count: {len(schema['pinokio_apps'])})")
        else:
            print(f"ℹ️  pinokio_apps not yet initialized")

        return all_good

    except json.JSONDecodeError:
        print("❌ mcp-schema.json is not valid JSON")
        return False

def get_next_steps():
    """Print setup instructions"""
    print("\n" + "="*60)
    print("🚀 NEXT STEPS")
    print("="*60 + "\n")

    print("1️⃣  Install & Start Ollama (Local LLM):")
    print("   brew install ollama  (or visit ollama.ai)")
    print("   ollama serve")
    print("")

    print("2️⃣  Run the setup script:")
    print("   cd ~/alexandria/json-mcp-blower")
    print("   bash setup_autonomous_adam.sh")
    print("")

    print("3️⃣  Launch Pinokio:")
    print("   cd ~/alexandria/json-mcp-blower/pinokio-launcher")
    print("   npm start")
    print("")

    print("4️⃣  Open in browser:")
    print("   http://localhost:3000")
    print("")

    print("5️⃣  Click ADAM-Agent-* apps to launch agents")
    print("")

def main():
    results = {
        "Directory Structure": test_structure(),
        "Pinokio Components": test_pinokio(),
        "Python Module": test_python_module(),
        "Required Tools": test_dependencies(),
        "MCP Schema": test_mcp_schema(),
    }

    # Summary
    print("\n" + "="*60)
    print("📊 SUMMARY")
    print("="*60 + "\n")

    all_passed = True
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")
        all_passed = all_passed and result

    # Instructions
    get_next_steps()

    # Final status
    print("="*60)
    if all_passed:
        print("🎉 ALL CHECKS PASSED - Ready to use!")
    else:
        print("⚠️  Some checks failed - see above for details")
    print("="*60 + "\n")

    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
