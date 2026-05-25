#!/bin/bash
# ============================================================
# invoice-archiver 一键安装脚本
# 用法: bash install.sh
# ============================================================

set -e

SKILL_FILE="$(cd "$(dirname "$0")" && pwd)/skill.md"
SKILL_NAME="invoice-archiver"

echo "============================================"
echo "  invoice-archiver 安装向导"
echo "============================================"
echo ""

# ── 1. 安装 Python 依赖 ──────────────────────────────────────
echo "[1/3] 安装 Python 依赖..."
pip install pyyaml openpyxl --quiet
echo "  ✅ pyyaml, openpyxl 已就绪"
echo ""

# ── 2. 检测 AI 助手，安装 skill ──────────────────────────────
echo "[2/3] 检测已安装的 AI 助手..."
echo ""

INSTALLED=0

# Claude Code
if [ -d "$HOME/.claude" ]; then
    DEST="$HOME/.claude/skills/${SKILL_NAME}.md"
    cp "$SKILL_FILE" "$DEST"
    echo "  ✅ Claude Code → $DEST"
    INSTALLED=1
fi

# Cursor（使用 .cursorrules 或 system prompt 文件）
if command -v cursor &>/dev/null || [ -d "$HOME/.cursor" ]; then
    DEST="$HOME/.cursor/skills/${SKILL_NAME}.md"
    mkdir -p "$(dirname "$DEST")"
    cp "$SKILL_FILE" "$DEST"
    echo "  ✅ Cursor → $DEST"
    INSTALLED=1
fi

# Continue.dev
if [ -d "$HOME/.continue" ]; then
    DEST="$HOME/.continue/skills/${SKILL_NAME}.md"
    mkdir -p "$(dirname "$DEST")"
    cp "$SKILL_FILE" "$DEST"
    echo "  ✅ Continue.dev → $DEST"
    INSTALLED=1
fi

if [ $INSTALLED -eq 0 ]; then
    echo "  ⚠️  未检测到支持的 AI 助手自动安装路径"
    echo "     请参考 README.md 手动安装（Qwen / Kimi / 通义灵码等）"
fi

echo ""

# ── 3. 引导填写 config.yaml ──────────────────────────────────
echo "[3/3] 配置向导"
CONFIG="$(cd "$(dirname "$0")" && pwd)/config.yaml"
echo "  请用任意文本编辑器打开并填写:"
echo "  $CONFIG"
echo ""
echo "  必填项:"
echo "  - paths.archive      → 你的发票归档目录"
echo "  - email.user         → 邮箱地址（只需从邮箱下载时填）"
echo "  - email.password     → 邮箱授权码（不是登录密码）"
echo ""

if command -v open &>/dev/null; then
    read -p "  是否现在用默认编辑器打开 config.yaml？[y/N] " ans
    if [[ "$ans" =~ ^[Yy]$ ]]; then
        open "$CONFIG"
    fi
fi

echo ""
echo "============================================"
echo "  安装完成！"
echo "  在 AI 对话框中输入「帮我整理发票」即可触发"
echo "============================================"
