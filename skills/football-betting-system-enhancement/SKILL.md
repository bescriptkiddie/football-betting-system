---
name: football-betting-system-enhancement
description: 评估和增强足球盘口交易系统 - 8 要素评估框架 + 针对性增强方案
version: 1.0.0
author: Hermes Agent
created: 2026-04-14
---

# Football Betting Trading System Enhancement

当用户需要评估或改进足球盘口交易系统时使用此 skill。提供系统化的评估框架和针对性的增强方案。

## 触发条件

- 用户询问"系统还缺少什么功能"
- 用户要求"优化某个环节"
- 用户想要"评估系统完整性"
- 用户指出"今天没有收到推荐"等问题

## 核心评估框架

### 8 大关键要素 (按重要性排序)

| 要素 | 权重 | 检查项 |
|------|------|--------|
| 1. 资金管理 | 25% | Kelly Criterion、止损机制、最大敞口、单笔上限 |
| 2. 价值投注检测 | 20% | Edge 计算、去水分、多公司对比、最优赔率选择 |
| 3. 风险管理 | 20% | 分散投注、相关性分析、回撤控制 |
| 4. 赔率监控 | 15% | 实时采集、变化追踪、异常警报、历史存储 |
| 5. 数据质量 | 10% | 多数据源、交叉验证、延迟监控、错误处理 |
| 6. 执行系统 | 5% | 自动执行、低延迟、订单路由、对账 |
| 7. 绩效追踪 | 3% | ROI 追踪、胜率分析、策略归因、A/B 测试 |
| 8. 自适应优化 | 2% | 参数优化、准确率追踪、阈值调整 |

### 评估流程

1. **研究行业标准**
```bash
# 搜索专业博彩系统的关键要素
curl -s -X POST "https://api.unifuncs.com/api/web-search/search" \
  -H "Authorization: Bearer $UNIFUNCS_KEY" \
  -d '{"query": "professional sports betting trading system architecture risk management bankroll", "count": 10}'
```

2. **对照系统现状**
- 逐个检查 8 大要素的实现情况
- 标记：✅ 完全符合 / ⚠️ 部分符合 / ❌ 缺失

3. **计算综合评分**
```
总分 = Σ(要素得分 × 权重)
```

4. **识别关键差距**
- P0: 高风险缺失 (如止损、最大敞口)
- P1: 中风险缺失 (如相关性分析、回撤控制)
- P2: 低风险缺失 (如 A/B 测试、延迟监控)

## 增强方案

### 方案 A: 手动下单模式 (用户自己下注)

**优先级**: 数据质量 > 绩效追踪 > 信号推荐

**实施步骤**:

1. **数据质量监控** (70% → 90%)
```python
# backend/services/data_quality_monitor.py
- 延迟监控：记录 API 响应时间
- 交叉验证：检查赔率合理性 (范围 1.01-50、概率和 0.9-1.2、公司差异<50%)
- 异常检测：识别波动>30% 的情况
- 完整性检查：赔率覆盖率统计
```

2. **绩效追踪增强** (70% → 95%)
```python
# backend/services/performance_tracker.py
- ROI 实时追踪
- 胜率分析 (连赢/连输)
- 策略归因 (按 risk_level/edge 分类)
- A/B 测试 (对比不同参数效果)
```

3. **每日策略推荐**
```python
# backend/workflows/daily_tips.py
- 高置信度推荐 (Edge ≥ 10%)
- 价值投注 (Edge 5-10%)
- 微信推送通知
```

**使用方式**:
```bash
# 查看数据质量
python -m backend.cli_quality quality --json

# 查看绩效报告
python -m backend.cli_quality performance --days 30

# 生成今日推荐
python -m backend.workflows.daily_tips --min-edge 0.03
```

### 方案 B: 自动下注模式 (系统自动下注)

**优先级**: 风险管理 > 资金管理 > 执行系统

**实施步骤**:

1. **止损机制** (P0)
```python
MAX_DAILY_LOSS = 0.10  # 日亏损>10% 停止
MAX_CONSECUTIVE_LOSSES = 5  # 连输 5 场停止
```

2. **最大敞口限制** (P0)
```python
MAX_TOTAL_EXPOSURE = 0.20  # 总下注≤20% 资金
MAX_SINGLE_BET = 0.05  # 单场≤5% 资金
```

3. **相关性分析** (P1)
```python
# 避免同时投注高度相关的比赛
# 例如：同一联赛的多场比赛
```

4. **回撤控制** (P1)
```python
# 如果近 7 天 ROI < -10%，降低下注比例
```

## 关键文件结构

```
backend/services/
├── data_quality_monitor.py    # 数据质量监控
├── performance_tracker.py     # 绩效追踪
├── optimizer.py               # 自适应优化
└── signal_generator.py        # 信号生成

backend/workflows/
├── daily_tips.py              # 每日策略推荐
├── generate_signals.py        # 信号生成工作流
├── feedback_sender.py         # 反馈通知
└── closed_loop.py             # 完整闭环

backend/cli_quality.py         # 数据质量与绩效 CLI
```

## 数据库迁移

```sql
-- 数据质量日志
CREATE TABLE data_quality_logs (
    id INTEGER PRIMARY KEY,
    timestamp DATETIME,
    source TEXT,
    latency_ms REAL,
    endpoint TEXT,
    success BOOLEAN
);

-- A/B 测试
CREATE TABLE ab_tests (
    id INTEGER PRIMARY KEY,
    name TEXT UNIQUE,
    group_a_condition TEXT,
    group_b_condition TEXT
);

-- 策略快照
CREATE TABLE strategy_snapshots (
    id INTEGER PRIMARY KEY,
    snapshot_date DATE,
    strategy_type TEXT,
    roi REAL,
    win_rate REAL
);
```

## 验收标准

### 数据质量 (90%+)
- ✅ 延迟监控：记录每次 API 调用
- ✅ 交叉验证：通过率>90%
- ✅ 异常检测：准确率>80%

### 绩效追踪 (95%+)
- ✅ ROI 追踪：实时更新
- ✅ 策略归因：按风险等级分类
- ✅ A/B 测试：可对比不同参数

### 每日推荐
- ✅ 自动生成：每天早上推送
- ✅ 高置信度：Edge ≥ 10%
- ✅ 中文输出 + 北京时间

## 常见陷阱

1. **不要硬编码联赛表** - 数据库可能没有 leagues 表，用 teams 即可
2. **微信通知需要异常处理** - 模块不存在时降级为纯文本输出
3. **Edge 阈值要可配置** - 不同用户风险偏好不同
4. **绩效统计要排除 pending** - 只计算已结算的投注

## 测试验证

```bash
# 1. 数据质量
python -m backend.cli_quality quality --json | jq '.anomalies.count'
# 期望：< 5

# 2. 绩效报告
python -m backend.cli_quality performance --days 30 --json | jq '.metrics.roi'
# 期望：有数值

# 3. 每日推荐
python -m backend.workflows.daily_tips --min-edge 0.03
# 期望：生成推荐文本

# 4. 导入测试
python -c "from backend.services.data_quality_monitor import DataQualityMonitor; print('✅')"
python -c "from backend.services.performance_tracker import PerformanceTracker; print('✅')"
```

## 输出模板

### 数据质量报告
```
============================================================
📊 数据质量报告
============================================================
生成时间：2026-04-14 15:30:00
统计周期：过去 24 小时

⏱️ 延迟指标
  平均：245ms | 最大：1,230ms | P95: 890ms

📈 数据完整性
  比赛：15/18 (83.3%)

✅ 交叉验证
  检查：10 场 | 失败：1 场 | 通过率：90.0%

⚠️ 异常检测
  发现：2 个异常
============================================================
```

### 绩效追踪报告
```
============================================================
📈 绩效追踪报告
============================================================
统计周期：过去 30 天

💰 盈亏统计
  总投注：5 条 (0 赢 1 输 4 pending)
  总下注：¥572
  净利润：¥-100
  ROI: -17.5%

🎯 胜率分析
  胜率：0.0%
  平均赔率：2.95

📊 风险指标
  最大回撤：0.0%
  当前连胜：0 场
  当前连败：1 场
============================================================
```

### 每日策略推荐
```
⚽ 足球盘口策略推荐
📅 日期：2026-04-14 (北京时间)
📊 信号数量：1 条

🔥 高置信度推荐 (Edge ≥ 10%)
1. Crystal Palace vs Newcastle United
   时间：15:00
   推荐：客胜
   赔率：2.0 | Edge: 10.0%
   建议：¥100 (🟡)

📈 汇总统计
   总下注建议：¥100
   平均 Edge: 10.0%
   高置信度：1 条
```

## 相关技能

- `football-betting-trading-system` - 完整交易系统实现
- `football-odds-analysis` - 赔率分析方法
- `quantitative-trading-module-implementation` - 量化交易模块实现
