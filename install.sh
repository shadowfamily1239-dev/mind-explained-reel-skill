#!/usr/bin/env bash
set -euo pipefail

REPO_URL="https://github.com/shadowfamily1239-dev/mind-explained-reel-skill.git"
SKILL_NAME="mind-explained-reel"
MODE="global"
INSTALL_DEPS="false"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --workspace) MODE="workspace"; shift ;;
    --global) MODE="global"; shift ;;
    --install-deps) INSTALL_DEPS="true"; shift ;;
    -h|--help)
      echo "Usage: install.sh [--global | --workspace] [--install-deps]"
      echo "  --global        Install into ~/.gemini/config/skills/${SKILL_NAME} (default)"
      echo "  --workspace     Install into ./.agents/skills/${SKILL_NAME}"
      echo "  --install-deps  Also install Python packages (playwright, numpy, edge-tts) & Chromium"
      exit 0
      ;;
    *) echo "Unknown option: $1"; exit 1 ;;
  esac
done

if [[ "$MODE" == "workspace" ]]; then
  TARGET_DIR="$(pwd)/.agents/skills/${SKILL_NAME}"
else
  TARGET_DIR="${HOME}/.gemini/config/skills/${SKILL_NAME}"
fi

echo "Installing ${SKILL_NAME} skill into: ${TARGET_DIR}"
mkdir -p "$(dirname "$TARGET_DIR")"

if [[ -d "${TARGET_DIR}/.git" ]]; then
  echo "Existing installation found — updating..."
  git -C "$TARGET_DIR" pull --ff-only
else
  rm -rf "$TARGET_DIR"
  git clone --depth 1 "$REPO_URL" "$TARGET_DIR"
fi

chmod +x "${TARGET_DIR}/scripts/"*.py "${TARGET_DIR}/install.sh"

if [[ "$INSTALL_DEPS" == "true" ]]; then
  echo "Installing Python dependencies..."
  python3 -m pip install --quiet -r "${TARGET_DIR}/requirements.txt"
  python3 -m playwright install chromium
fi

echo ""
echo "Installed '${SKILL_NAME}' successfully!"
echo "Skill location: ${TARGET_DIR}/SKILL.md"
echo ""
echo "Next steps:"
echo "  1. Ensure ffmpeg + fonts (Bebas Neue, Roboto, Noto Sans) are installed."
echo "  2. (Optional) Drop your own licensed track at ${TARGET_DIR}/assets/default_bgm.mp3"
echo "  3. Ask Antigravity: \"Use mind-explained-reel to create a psychology Reel...\""
