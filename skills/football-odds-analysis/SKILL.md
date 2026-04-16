---
name: football-odds-analysis
description: 足球盘口交易闭环系统 - 采集赔率、分析庄家意图、生成信号、执行下注、追踪盈亏
category: data-science
triggers:
  - 足球盘口监控
  - 赔率分析
  - 庄家意图
  - 价值投注检测
  - 投注信号
  - 投注闭环
---

# 足球盘口交易闭环系统

## 概述

本技能用于构建完整的足球盘口交易闭环：**数据采集 → 分析决策 → 信号生成 → 执行下注 → 结果追踪 → 复盘统计**。

## 闭环流程

```
┌─────────────────────────────────────────────────────────────┐
│  1️⃣ 数据采集 → python -m backend.cli collect               │
│     • 赔率数据采集                                         │
│     • 实时比分更新                                         │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  2️⃣ 分析决策 → 自动计算价值投注                             │
│     • 庄家意图分析                                         │
│     • 公平赔率计算                                         │
│     • 凯利公式仓位                                         │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  3️⃣ 信号生成 → python -m backend.cli signals                │
│     • 买入信号 (edge > 3%)                                  │
│     • 风险评级 (高/中/低)                                   │
│     • 微信推送通知                                         │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  4️⃣ 执行下注 → python -m backend.cli bet <signal_id>        │
│     • 人工确认下注                                         │
│     • 记录投注数据                                         │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  5️⃣ 结果追踪 → 比赛结束后自动结算                           │
│     • 更新比赛结果                                         │
│     • 计算盈亏                                             │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  6️⃣ 复盘统计 → python -m backend.cli perf --days 7         │
│     • 胜率统计                                             │
│     • ROI 计算                                              │
│     • 策略优化建议                                         │
└─────────────────────────────────────────────────────────────┘
```

## 项目结构

```
trading/
├── backend/
│   ├── collectors/
│   │   ├── rapidapi_football.py  # RapidAPI 数据采集
│   │   ├── api_football.py       # API-Football 数据采集
│   │   └── the_odds_api.py       # The Odds API 数据采集
│   ├── analysis/
│   │   ├── value_detector.py     # 价值投注检测
│   │   ├── margin.py             # 去水计算 (公平赔率)
│   │   ├── implied_probability.py # 隐含概率计算
│   │   └── movement_analyzer.py  # 赔率变动分析
│   ├── models/
│   │   ├── betting.py            # 投注数据模型 (信号、记录、表现)
│   │   ├── match.py              # 比赛模型
│   │   ├── team.py               # 球队模型
│   │   └── odds.py               # 赔率模型
│   ├── services/
│   │   ├── signal_generator.py   # 投注信号生成器 🆕
│   │   ├── bet_manager.py        # 投注执行与追踪 🆕
│   │   └── reporting.py          # 报告生成
│   ├── notifications/
│   │   └── formatters.py         # 通知格式化 (含庄家意图分析)
│   └── cli.py                    # CLI 入口 (含投注命令)
├── data/
│   └── odds.db                   # SQLite 数据库
├── migrate_add_betting_tables.py # 数据库迁移脚本 🆕
├── BETTING_WORKFLOW.md           # 完整使用文档 🆕
└── .env                          # API 密钥配置
```

## 核心分析逻辑

### 1. 庄家意图识别规则

| 赔率变化 | 阈值 | 庄家意图 |
|---------|------|---------|
| 主胜上调 | >50% | 庄家极力规避主胜赔付，可能有不利消息 |
| 主胜上调 | >5% | 资金流向客队，庄家平衡风险 |
| 主胜下调 | <-10% | 庄家看好主队，降低赔付 |
| 平局下调 | <-8% | ⚠️ 庄家重点防范平局打出 |
| 平局下调 | <-3% | 平局资金增多，小幅降低风险 |
| 客胜上调 | >20% | 庄家极度不看好客队 |
| 客胜下调 | <-8% | 庄家看好客队，降低赔付风险 |

### 2. 综合判断模式

| 模式 | 信号 | 解读 |
|------|------|------|
| 平局 + 客胜 | 平局↓ + 客胜↑↑ | 平局概率高，客队可能爆冷不胜 |
| 主胜 + 平局 | 主胜↑↑ + 平局↓ | 主队可能不利，平局是首选 |
| 客胜 + 主胜 | 客胜↓ + 主胜↑ | 客队优势明显，可能客胜 |

### 3. 价值投注计算

```python
# 1. 用参考公司 (Pinnacle) 赔率计算公平赔率
fair_odds = remove_margin_multiplicative(reference_odds)
fair_probs = [odds_to_probability(o) for o in fair_odds]

# 2. 计算 edge (优势)
edge = bookmaker_odds / fair_odds - 1

# 3. 凯利公式计算建议仓位
kelly = kelly_criterion(bookmaker_odds, fair_prob)

# edge > 2% 视为价值投注机会
```

## 使用方式

### CLI 命令

```bash
cd /Users/pika/codespace/trading
source .venv/bin/activate

# ===== 数据采集与分析 =====
# 执行一次采集闭环
python -m backend.cli collect --json

# 生成报告
python -m backend.cli report --json

# 发送通知 (干跑)
python -m backend.cli notify --dry-run

# 采集 + 分析 + 通知
python -m backend.cli run --dry-run

# ===== 投注信号与执行 🆕 =====
# 查看待处理的投注信号
python -m backend.cli signals

# 下注 (使用建议仓位)
python -m backend.cli bet <signal_id>

# 下注 (自定义仓位)
python -m backend.cli bet <signal_id> --stake 500

# 查看投注记录
python -m backend.cli bets
python -m backend.cli bets --active  # 只看活跃投注

# 策略表现统计
python -m backend.cli perf --days 7    # 最近 7 天
python -m backend.cli perf --days 30   # 最近 30 天
```

### 数据库迁移

首次使用投注功能需要运行迁移：

```bash
python migrate_add_betting_tables.py
```

创建以下表：
- `betting_signals`: 投注信号
- `bets`: 投注记录
- `strategy_performance`: 策略表现统计

### 通知格式

通知包含:
- 🎰 标题：足球盘口监控 - 庄家意图分析
- 🕐 时间：东八区 (北京时间)
- 📈 盘口异动 & 庄家意图分析
- 🔹 联赛 + 中文队名
- 📊 赔率变化方向 (↑↓箭头)
- 💡 庄家意图解读
- 💰 价值投注机会 (如有)
- ⚠️ 风险提示

### 投注信号格式 🆕

```
🚨 投注信号
比赛：英超 | 水晶宫 vs 纽卡斯尔联
方向：客胜
公司：Bet365
赔率：2.50 (公平：2.75)
优势：10.0%
凯利：5.00%
建议仓位：¥500 (5.00%)
风险：🟡 MEDIUM
置信度：67%
有效期：2026-04-12 17:00

⚠️ 回复 '确认 1' 下注，或'忽略'跳过
```

### 信号生成参数

在 `backend/services/signal_generator.py` 中可调整：

```python
# 最小 edge 阈值 (默认 3%)
min_edge: float = 0.03

# 最小凯利值 (默认 1%)
min_kelly: float = 0.01

# 总资金 (默认 10000)
total_bankroll: float = 10000.0

# 风险等级划分
def calculate_risk_level(edge: float, kelly: float) -> RiskLevel:
    if edge > 0.10 or kelly > 0.05:
        return RiskLevel.HIGH    # 高风险高回报
    elif edge > 0.05 or kelly > 0.02:
        return RiskLevel.MEDIUM  # 中等风险
    else:
        return RiskLevel.LOW     # 低风险稳健
```

## 配置要求

### 环境变量 (.env)

```bash
# 数据库
DATABASE_URL=sqlite+aiosqlite:///./data/odds.db

# RapidAPI (主数据源)
RAPIDAPI_KEY=your_key
RAPIDAPI_HOST=free-api-live-football-data.p.rapidapi.com

# 可选：参考数据源 (用于价值投注检测)
API_FOOTBALL_KEY=your_key
THE_ODDS_API_KEY=your_key

# 通知设置
HERMES_WECHAT_CONTACT=contact_id
HERMES_NOTIFY_ENABLED=true
HERMES_NOTIFY_MAX_ALERTS=5
HERMES_NOTIFY_MAX_VALUE_BETS=5
```

### 数据库表结构

#### 基础表
- `matches`: 比赛信息 (id, home_team_id, away_team_id, commence_time, status)
- `teams`: 球队信息 (id, name, name_zh)
- `bookmakers`: 博彩公司 (id, key, name, is_reference)
- `odds_snapshots`: 赔率快照 (match_id, bookmaker_id, market_type, home/draw/away_odds)
- `predictions`: 预测记录 (match_id, is_value_bet, edge, kelly_fraction)

#### 投注相关表 🆕
- `betting_signals`: 投注信号
  - id, match_id, signal_type (BUY/SELL), direction (home/draw/away)
  - odds, fair_odds, edge, kelly_fraction, suggested_stake
  - risk_level (LOW/MEDIUM/HIGH), confidence, status, expires_at
- `bets`: 投注记录
  - id, signal_id, match_id, direction, bookmaker, odds, stake
  - potential_return, status (PENDING/WON/LOST/VOID)
  - actual_return, profit_loss, placed_at, settled_at
- `strategy_performance`: 策略表现统计
  - date, total_bets, won_bets, lost_bets, win_rate
  - total_staked, total_returned, profit_loss, roi

## 重要注意事项 ⚠️

### 数据与结论的区分

**已知事实** (基于回测数据):
- 低赔率策略在 2024-25 赛季 ROI -3.98% (1752 场样本)
- La Liga 表现最好，ROI +0.7% (接近盈亏平衡)
- 赔率变化策略表现更差，ROI -11.5% 到 -23.5%

**推断/推测** (待验证):
- ⚠️ "市场高度有效" — 基于单一赛季数据，需更多验证
- ⚠️ "需要更复杂策略" — 假设，可能有简单策略未被发现
- ⚠️ "La Liga 市场效率略低" — 可能是统计噪音

**沟通原则**:
- 明确区分"数据显示"vs"我认为"
- 不确定时说"需要更多数据验证"
- 避免把推测说成确定性结论

### 风险提示

1. **历史表现不代表未来** - 2024-25 赛季结果不能保证后续表现
2. **样本量限制** - 1752 场看似多，但统计显著性仍有限
3. **数据质量** - CSV 数据可能有错误或缺失
4. **实际执行差异** - 回测假设理想执行，实际下注可能有滑点

### 建议态度

- 🎯 **娱乐为主** - 把投注当作娱乐，控制损失
- 📊 **小仓位测试** - 实盘前先用模拟盘/小仓位验证
- 📈 **持续学习** - 市场在变化，策略需要不断调整
- ⚖️ **风险管理** - 设置止损线，避免大额损失

### API 限流 (429)
- RapidAPI 免费额度有限，遇到 429 需等待配额恢复
- 建议采集间隔：30 分钟以上

### 无法计算价值投注
- 需要至少两家博彩公司数据
- 一家作为参考公司 (如 Pinnacle) 计算公平赔率
- 另一家用于对比检测 edge

### 中文队名映射
- 在 `backend/notifications/formatters.py` 中维护 `TEAM_NAME_ZH` 字典
- 新球队需要手动添加映射

## 回测方法论与发现 🆕

### 历史数据获取

**推荐数据源：football-data.co.uk** (免费 CSV 下载)

```bash
# 下载链接 (2024-25 赛季)
E0.csv: https://www.football-data.co.uk/mmz4281/2425/E0.csv  # 英超
SP1.csv: https://www.football-data.co.uk/mmz4281/2425/SP1.csv  # 西甲
I1.csv: https://www.football-data.co.uk/mmz4281/2425/I1.csv  # 意甲
D1.csv: https://www.football-data.co.uk/mmz4281/2425/D1.csv  # 德甲
F1.csv: https://www.football-data.co.uk/mmz4281/2425/F1.csv  # 法甲
```

**导入脚本示例：**

```python
import csv, sqlite3
from datetime import datetime

conn = sqlite3.connect('data/odds.db')
cur = conn.cursor()

# 创建历史数据表
cur.execute('''
    CREATE TABLE IF NOT EXISTS historical_matches (
        id INTEGER PRIMARY KEY,
        league TEXT, date TEXT, home_team TEXT, away_team TEXT,
        home_score INTEGER, away_score INTEGER, result TEXT,
        avg_home_odds REAL, avg_draw_odds REAL, avg_away_odds REAL
    )
''')

# 解析 CSV 并导入 (注意日期格式 DD/MM/YYYY)
```

### 回测策略与结果 (2024-25 赛季，1752 场)

| 策略 | 逻辑 | 胜率 | ROI | 结论 |
|------|------|------|-----|------|
| **低赔率策略** | 下注赔率最低方 | 53.6% | **-3.98%** | ❌ 亏损 |
| **赔率变化 (>3%)** | 跟随赔率大幅下降 | 20.0% | **-11.5%** | ❌ 亏损 |
| **赔率变化 (>5%)** | 跟随赔率大幅下降 | 14.3% | **-23.5%** | ❌ 亏损 |
| **反向策略** | 下注赔率上升方 | 41.9% | **N/A** | ❌ 亏损 |
| **La Liga + 1.0-1.5** | 西甲 + 低赔区间 | 80.0% | **+4.1%** | ✅ **盈利** |

### 按联赛分析 (低赔率策略)

| 联赛 | 场次 | 胜率 | ROI | 利润 |
|------|------|------|-----|------|
| La Liga | 380 | 55.0% | **+0.7%** | ⚠️ 接近盈亏平衡 |
| Premier League | 380 | 54.2% | -3.8% | -1,445 |
| Ligue 1 | 306 | 53.9% | -4.7% | -1,440 |
| Serie A | 380 | 52.6% | -6.2% | -2,341 |
| Bundesliga | 306 | 52.0% | -6.6% | -2,014 |

### 关键发现

1. **市场高度有效** - 简单策略无法获得超额收益
   - 庄家赔率已包含所有公开信息
   - 胜率>50% 但仍亏损 (赔率定价准确)

2. **La Liga 表现最佳** - ROI 接近盈亏平衡
   - 可能市场效率略低
   - 值得进一步研究

3. **赔率变化无预测价值** - 跟随赔率变动策略表现更差
   - PSH→Avg、B365→PS 等组合均失败
   - 赔率调整不蕴含超额信息

4. **需要更复杂策略** - 简单规则无法盈利
   - 可能需要基本面分析
   - 或寻找市场定价错误场景

5. **组合策略有效** - La Liga + 1.0-1.5 赔率区间 ROI +4.1%
   - 过滤小联赛和低级别比赛
   - 只投大热门 (赔率 1.0-1.5)
   - 需要更多赛季验证稳定性

### 回测指标计算

```python
# 胜率
win_rate = wins / total_bets * 100

# ROI (投资回报率)
roi = (total_return - total_stake) / total_stake * 100

# 最大回撤
peak = initial_bankroll
max_drawdown = 0
for bankroll in bankroll_history:
    if bankroll > peak:
        peak = bankroll
    drawdown = (peak - bankroll) / peak * 100
    max_drawdown = max(max_drawdown, drawdown)

# 夏普比率 (年化)
import numpy as np
daily_returns = [profit / stake for each bet]
sharpe = (np.mean(daily_returns) / np.std(daily_returns)) * np.sqrt(365)
```

### 回测注意事项

1. **避免前视偏差** - 只用赛前可获取的数据
2. **考虑交易成本** - 实际下注可能有手续费
3. **样本量要求** - 至少 100 场才有统计意义
4. **多赛季验证** - 单赛季结果可能是运气

---

## 系统性验证方法论 🆕

### 验证原则

1. **先验证数据，再验证策略** - 确保数据质量
2. **先简单后复杂** - 从基准测试开始
3. **每次只改变一个变量** - 隔离因果关系
4. **记录所有测试结果** - 包括失败的
5. **不预设立场，让数据说话** - 避免确认偏误

### 验证步骤

#### 第一阶段：数据验证
- [ ] 检查数据完整性（缺失率 < 1%）
- [ ] 验证赔率范围合理性（1.0-10.0+）
- [ ] 验证结果分布（主胜 45±5%、平局 25±5%、客胜 30±5%）
- [ ] 手动抽查验证（前 10-20 场）
- [ ] 对比多种计算方法（SQL vs Python）

#### 第二阶段：策略验证
- [ ] 基准测试（随机下注，期望 ROI 约 -5%）
- [ ] 策略细分测试（按赔率区间、联赛、时间段）
- [ ] 参数敏感性测试（不同阈值、下注金额）
- [ ] 对比不同计算方法

#### 第三阶段：改进策略
- [ ] 价值投注策略（估计真实概率）
- [ ] 组合策略（多因子融合）
- [ ] 特定场景策略（保级队、杯赛等）

#### 第四阶段：实盘验证
- [ ] 模拟盘（实时信号 + 虚拟下注）
- [ ] 绩效追踪（记录每个信号准确率）
- [ ] 参数调优（根据实盘数据调整）

### 验证报告模板

```markdown
# 第 X 阶段验证报告

**日期**: YYYY-MM-DD  
**状态**: ✅ 完成 / ⚠️ 部分完成 / ❌ 失败

## 验证结果

| 验证项 | 结果 | 结论 |
|--------|------|------|
| 数据完整性 | ✅ | 描述 |
| 回测逻辑 | ✅ | 描述 |
| 策略表现 | ❌ | 描述 |

## 关键发现

1. 发现 1
2. 发现 2

## 下一步建议

1. 建议 1
2. 建议 2
```

---

## The-Odds-API 集成指南 🆕

### 概述

The-Odds-API 提供实时和历史赔率数据，免费额度 500 次/月，适合积累时序数据。

### 采集策略

**最优频率计算**：
- 免费额度：500 次/月
- 平均每天：500 / 30 ≈ 16.7 次
- 采集间隔：24 * 60 / 16.7 ≈ 86 分钟
- **推荐**: 每 90 分钟采集一次（约 480 次/月）

### 配置步骤

#### 1. 申请 API Key
```
访问：https://the-odds-api.com/
点击 "Get Free API Key"
填写邮箱获取 key
```

#### 2. 配置环境变量
```bash
# 编辑 /Users/pika/codespace/trading/backend/.env
THE_ODDS_API_KEY=your_api_key_here
```

#### 3. 测试采集
```bash
cd /Users/pika/codespace/trading
python backend/collectors/the_odds_collector.py --api-key YOUR_API_KEY
```

#### 4. 启动定时任务（macOS）
```bash
# 创建 LaunchAgent
cat > ~/Library/LaunchAgents/com.the-odds.collector.plist << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.the-odds.collector</string>
    <key>ProgramArguments</key>
    <array>
        <string>/bin/bash</string>
        <string>/Users/pika/codespace/trading/the-odds-collector.sh</string>
    </array>
    <key>StartInterval</key>
    <integer>5400</integer>  <!-- 90 分钟 -->
    <key>RunAtLoad</key>
    <true/>
</dict>
</plist>
EOF

# 加载任务
launchctl load ~/Library/LaunchAgents/com.the-odds.collector.plist
```

### 采集脚本结构

```python
# backend/collectors/the_odds_collector.py
SPORTS = [
    "soccer_epl",              # 英超
    "soccer_spain_la_liga",    # 西甲
    "soccer_germany_bundesliga",  # 德甲
    "soccer_italy_serie_a",    # 意甲
    "soccer_france_ligue_one", # 法甲
    "soccer_uefa_champs_league", # 欧冠
]

# 每 90 分钟采集所有联赛
# 保存到 odds.db 数据库
```

### 数据用途

1. **时序赔率分析** - 跟踪赔率随时间变化
2. **多家博彩公司对比** - 寻找定价差异
3. **价值投注检测** - 对比赛事赔率与公平赔率
4. **策略回测** - 用积累的数据验证新策略

### 预期效果

**1 个月后**：
- 采集次数：约 480 次
- 覆盖联赛：6 个主流联赛
- 每场比赛：多个时间点赔率记录
- 数据量：可用于赔率变化策略回测

---

## 相关文件

- `backend/notifications/formatters.py`: 通知格式化 + 庄家意图分析
- `backend/analysis/value_detector.py`: 价值投注检测算法
- `backend/analysis/margin.py`: 去水计算 (公平赔率)
- `backend/services/reporting.py`: 报告生成服务
- `backend/collectors/the_odds_collector.py`: The-Odds-API 采集脚本 🆕
- `the-odds-collector.sh`: 定时采集 Shell 脚本 🆕
- `THE_ODDS_COLLECTOR_GUIDE.md`: 配置指南 🆕
- `verification/phase1_report.md`: 第一阶段验证报告 🆕
- `next_steps.md`: 下一步行动计划 🆕
- [x] 投注信号生成
- [x] 投注记录管理
- [x] 策略表现统计
- [x] 中文通知 (北京时间 + 中文队名 + 联赛)
- [x] 历史数据回测框架 (football-data.co.uk)

### 短期优化
- [ ] 添加 Pinnacle 数据源 (参考赔率)
- [ ] 提高采集频率 (赛前 30 分钟每 5 分钟)
- [ ] 微信确认下注功能
- [ ] 球队状态数据 (近 5 场 + H2H)
- [ ] **价值投注策略深度测试** (基于公平赔率)

### 中期优化
- [ ] 赔率变化曲线图
- [ ] 自定义关注列表
- [ ] 比赛结果自动更新
- [ ] 投注自动结算
- [ ] **特定场景策略** (保级队、杯赛、德比等)

### 长期优化
- [ ] 自动下注 (对接交易所 API 如 Betfair)
- [ ] 实时比分 + 滚球策略
- [ ] 机器学习模型优化
- [ ] 多策略回测框架
- [ ] **基本面数据集成** (伤病、阵容、状态)

### 策略研究方向 🆕

基于回测结果，建议探索：

1. **价值投注深度优化**
   - 更准确的公平赔率计算
   - 多公司赔率对比
   - 寻找市场定价错误

2. **特定场景策略**
   - 只测试 La Liga (表现最好)
   - 特定赔率区间 (如 1.5-2.5)
   - 特定时间段 (赛季末、周中等)

3. **组合策略**
   - 低赔率 + 特定联赛过滤
   - 赔率变化 + 基本面确认
   - 多策略分散风险

4. **资金管理优化**
   - 动态凯利比例
   - 止损机制
   - 仓位上限控制

5. **La Liga + 1.0-1.5 策略验证** ⭐ 优先级最高
   - 当前发现：ROI +4.1%，胜率 80%，75 场样本
   - 下一步：下载 2023-24、2022-23 赛季验证
   - 目标：3 个赛季都盈利 → 策略有效

## 相关文件

- `backend/notifications/formatters.py`: 通知格式化 + 庄家意图分析
- `backend/analysis/value_detector.py`: 价值投注检测算法
- `backend/analysis/margin.py`: 去水计算 (公平赔率)
- `backend/services/reporting.py`: 报告生成服务
