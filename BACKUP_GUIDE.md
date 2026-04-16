# 足球盘口系统 - Git 备份指南

## ✅ 已完成

本地 Git 仓库已创建并提交：
- **位置**: `/Users/pika/Documents/projects/football-betting-system/`
- **提交**: `03bc8d9` - initial commit
- **文件**: 14 个文件，6658 行代码
- **时间**: 2026-04-16

## 📁 包含内容

```
football-betting-system/
├── .gitignore                    # Git 忽略规则
├── README.md                     # 项目说明
├── scripts/
│   └── sync-skills.sh           # 同步脚本（从 Hermes skills 更新）
└── skills/
    ├── timesfm-forecaster/      # TimesFM 预测器 ⭐核心
    │   ├── SKILL.md
    │   └── scripts/
    │       └── timesfm_predictor.py
    ├── football-odds-analysis/  # 盘口分析框架
    ├── football-betting-trading-system/  # 交易闭环系统
    ├── football-trading-automation/      # 自动化交易
    ├── daily-betting-tips/      # 每日推荐生成
    ├── football-daily-tips/     # 每日推荐（简化版）
    ├── football-daily-tips-template/     # 推荐模板
    ├── football-betting-system-enhancement/  # 系统增强
    ├── betting-system-evaluation/  # 系统评估
    └── backtest-verification/   # 回测验证方法
```

## 🔄 后续同步

### 从 Hermes skills 更新

```bash
cd /Users/pika/Documents/projects/football-betting-system
bash scripts/sync-skills.sh
git add .
git commit -m "update: sync latest changes from Hermes skills"
```

### 推送到远程仓库

#### 选项 1: GitHub

```bash
# 1. 在 GitHub 上创建新仓库（私有/公开自选）
# 2. 获取仓库 URL，例如：https://github.com/yourusername/football-betting-system.git

cd /Users/pika/Documents/projects/football-betting-system
git remote add origin https://github.com/yourusername/football-betting-system.git
git branch -M main
git push -u origin main
```

#### 选项 2: Gitee（国内访问更快）

```bash
# 1. 在 Gitee 上创建新仓库
# 2. 获取仓库 URL，例如：https://gitee.com/yourusername/football-betting-system.git

cd /Users/pika/Documents/projects/football-betting-system
git remote add origin https://gitee.com/yourusername/football-betting-system.git
git branch -M main
git push -u origin main
```

#### 选项 3: 仅本地备份（不推送远程）

```bash
# 本地已有完整 git 历史，可以直接使用
# 查看历史：git log
# 查看状态：git status
# 创建新提交：git add . && git commit -m "message"
```

## 📊 Git 常用命令

```bash
# 查看提交历史
git log --oneline

# 查看文件变化
git diff HEAD

# 查看某个文件的修改历史
git log -p skills/timesfm-forecaster/SKILL.md

# 恢复到某个版本
git checkout 03bc8d9  # 回到初始版本

# 创建新分支
git checkout -b feature/new-strategy

# 合并分支
git merge feature/new-strategy
```

## 🔐 安全提示

1. **不要提交敏感信息**：
   - API Keys（已配置在 .gitignore）
   - .env 文件
   - 数据库文件
   - 实盘交易记录

2. **远程仓库建议**：
   - 使用**私有仓库**（包含交易策略）
   - 开启双因素认证
   - 定期备份到多个平台

3. **备份策略**：
   - 本地 git 仓库（已有）
   - 远程私有仓库（GitHub/Gitee）
   - 定期导出压缩包（额外备份）

## 📝 下一步建议

1. **选择远程仓库**：
   - GitHub：国际通用，功能强大
   - Gitee：国内访问快，中文界面
   - 或两者都推送（双重备份）

2. **设置自动同步**（可选）：
   ```bash
   # 添加定时任务，每周五自动备份
   crontab -e
   # 添加：0 9 * * 5 cd /Users/pika/Documents/projects/football-betting-system && bash scripts/sync-skills.sh && git add . && git commit -m "auto: weekly backup" && git push
   ```

3. **继续开发 OKX 项目**：
   - 当前项目已安全备份
   - 可以专注于 OKX 量化系统开发
   - 两个项目可以独立演进

---

**备份完成时间**: 2026-04-16  
**仓库位置**: `/Users/pika/Documents/projects/football-betting-system/`  
**初始提交**: `03bc8d9`
