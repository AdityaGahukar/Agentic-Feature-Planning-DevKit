#!/usr/bin/env bash
#
# Feature Planning DevKit — Quick Installer Script
# Installs the feature-planner skill, Copilot agents, and portable core into your active project.
#
# Usage:
#   curl -fsSL https://raw.githubusercontent.com/AdityaGahukar/Agentic-Feature-Planning-DevKit/main/install.sh | bash
#   OR with Copilot agent setup:
#   ./install.sh --copilot
#

set -e

TARGET_DIR=".agents/skills/feature-planner"
INSTALL_COPILOT=false

for arg in "$@"; do
    case $arg in
        --copilot)
            INSTALL_COPILOT=true
            shift
            ;;
    esac
done

echo "📦 Installing Agentic Feature Planning DevKit..."

# Detect if running from local repo or remote curl
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" 2>/dev/null && pwd || echo "")"

mkdir -p "$TARGET_DIR"

if [ -n "$SCRIPT_DIR" ] && [ -d "$SCRIPT_DIR/core" ]; then
    echo "📂 Copying from local DevKit workspace: $SCRIPT_DIR"
    cp -r "$SCRIPT_DIR/adapters/antigravity/"* "$TARGET_DIR/"
    cp -r "$SCRIPT_DIR/core" "$TARGET_DIR/"
    if [ "$INSTALL_COPILOT" = true ] || [ -d ".github" ]; then
        echo "🤖 Setting up GitHub Copilot custom agents (.github/agents/)..."
        mkdir -p .github/agents
        cp "$SCRIPT_DIR/adapters/copilot/"*.agent.md .github/agents/
    fi
else
    echo "🌐 Downloading latest release from GitHub..."
    TMP_DIR=$(mktemp -d)
    git clone --depth 1 -b release https://github.com/AdityaGahukar/Agentic-Feature-Planning-DevKit.git "$TMP_DIR/devkit" 2>/dev/null
    cp -r "$TMP_DIR/devkit/adapters/antigravity/"* "$TARGET_DIR/"
    cp -r "$TMP_DIR/devkit/core" "$TARGET_DIR/"
    if [ "$INSTALL_COPILOT" = true ] || [ -d ".github" ]; then
        echo "🤖 Setting up GitHub Copilot custom agents (.github/agents/)..."
        mkdir -p .github/agents
        cp "$TMP_DIR/devkit/adapters/copilot/"*.agent.md .github/agents/
    fi
    rm -rf "$TMP_DIR"
fi

echo "✅ DevKit successfully installed to $TARGET_DIR"
if [ "$INSTALL_COPILOT" = true ] || [ -d ".github/agents" ]; then
    echo "✅ GitHub Copilot custom agents installed to .github/agents/"
fi
echo ""
echo "🚀 Next steps:"
echo "  • In Antigravity: Type 'Plan feature: <statement>'"
echo "  • In GitHub Copilot: Type '@feature-planner Plan feature: <statement>'"
echo "  • Find generated plans in .devkit/plans/<feature-slug>/"
