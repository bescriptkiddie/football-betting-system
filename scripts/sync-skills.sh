#!/bin/bash

# 足球盘口系统 - 备份脚本
# 用于从 Hermes skills 同步最新文件到 git 仓库

set -e

SRC_BASE="/Users/pika/.hermes/skills/data-science"
DST_BASE="/Users/pika/Documents/projects/football-betting-system/skills"

SKILLS=(
    "timesfm-forecaster"
    "football-odds-analysis"
    "football-betting-trading-system"
    "football-trading-automation"
    "daily-betting-tips"
    "football-daily-tips"
    "football-daily-tips-template"
    "football-betting-system-enhancement"
    "betting-system-evaluation"
    "backtest-verification"
)

echo "🔄 开始同步技能文件..."

for skill in "${SKILLS[@]}"; do
    mkdir -p "$DST_BASE/$skill"
    
    # 复制 SKILL.md
    if [ -f "$SRC_BASE/$skill/SKILL.md" ]; then
        cp "$SRC_BASE/$skill/SKILL.md" "$DST_BASE/$skill/"
        echo "✅ $skill/SKILL.md"
    fi
    
    # 复制 scripts 目录（如果有）
    if [ -d "$SRC_BASE/$skill/scripts" ]; then
        cp -R "$SRC_BASE/$skill/scripts" "$DST_BASE/$skill/"
        echo "✅ $skill/scripts/"
    fi
    
    # 复制 references 目录（如果有）
    if [ -d "$SRC_BASE/$skill/references" ]; then
        cp -R "$SRC_BASE/$skill/references" "$DST_BASE/$skill/"
        echo "✅ $skill/references/"
    fi
done

echo ""
echo "✅ 同步完成！"
echo ""
echo "下一步:"
echo "  cd /Users/pika/Documents/projects/football-betting-system"
echo "  git add ."
echo "  git commit -m 'backup: sync skills from Hermes'"
echo "  git push"
