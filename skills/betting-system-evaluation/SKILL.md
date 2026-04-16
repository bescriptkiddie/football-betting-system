---
name: betting-system-evaluation
description: 评估足球盘口交易系统的完整性 - 8 要素框架 + 行业对标 + 差距分析
version: 1.0
tags: [betting, trading-system, evaluation, risk-management, audit]
---

# 博彩交易系统评估 Skill

## 触发条件

当用户需要评估交易系统的完整性时使用：
- "我的系统还缺什么功能？"
- "和行业标准比怎么样？"
- "系统评估/审计"
- 准备实盘前的风险评估

## 8 大关键要素框架

### 权重分配

| 要素 | 权重 | 说明 |
|------|------|------|
| 1. 资金管理 | 25% | 决定长期生存能力 |
| 2. 价值投注 | 20% | 盈利的唯一来源 |
| 3. 赔率监控 | 15% | 捕捉价值机会 |
| 4. 风险管理 | 20% | 防止破产 |
| 5. 数据质量 | 10% | 垃圾进垃圾出 |
| 6. 执行系统 | 5% | 捕捉机会 |
| 7. 绩效追踪 | 3% | 验证策略 |
| 8. 自适应优化 | 2% | 长期改进 |

### 评估标准

#### 1️⃣ 资金管理 (25%)

**检查项**:
- [ ] Kelly Criterion 实现
- [ ] Fractional Kelly (25-50%)
- [ ] Position Sizing (1-5% 单笔)
- [ ] Stop Loss 机制

**评分**:
- 100%: 全部实现 + 参数可配置
- 80%: Kelly + Fractional Kelly
- 60%: 只有 Kelly
- 40%: 固定比例下注
- 20%: 无系统方法

#### 2️⃣ 价值投注检测 (20%)

**检查项**:
- [ ] Edge Detection
- [ ] Fair Odds Calculation (去水分)
- [ ] Multiple Bookmakers
- [ ] Line Shopping

**评分**:
- 100%: 全部实现
- 80%: Edge + Fair Odds
- 60%: 只有 Edge
- 40%: 简单赔率对比

#### 3️⃣ 赔率监控 (15%)

**检查项**:
- [ ] Real-time Odds
- [ ] Odds Movement Tracking
- [ ] Alert System
- [ ] Historical Database

**评分**:
- 100%: 实时 + 变化追踪 + 警报
- 80%: 实时 + 历史
- 60%: 定期采集
- 40%: 手动采集

#### 4️⃣ 风险管理 (20%)

**检查项**:
- [ ] Diversification (分散投注)
- [ ] Maximum Exposure (最大敞口)
- [ ] Correlation Analysis (相关性)
- [ ] Drawdown Control (回撤控制)

**评分**:
- 100%: 全部实现
- 80%: 分散 + 敞口限制
- 60%: 只有敞口限制
- 40%: 无系统风控
- 20%: 完全无风控

#### 5️⃣ 数据质量 (10%)

**检查项**:
- [ ] Multiple Data Sources
- [ ] Data Validation
- [ ] Latency Monitoring
- [ ] Error Handling

**评分**:
- 100%: 多源 + 验证 + 监控
- 80%: 多源 + 验证
- 60%: 单源 + 验证
- 40%: 单源无验证

#### 6️⃣ 执行系统 (5%)

**检查项**:
- [ ] Automated Execution
- [ ] Low Latency
- [ ] Order Routing
- [ ] Confirmation & Reconciliation

**评分**:
- 100%: 全自动 + 多平台
- 80%: 全自动
- 60%: 半自动
- 40%: 手动执行

#### 7️⃣ 绩效追踪 (3%)

**检查项**:
- [ ] ROI Tracking
- [ ] Win Rate Analysis
- [ ] Strategy Attribution
- [ ] A/B Testing

**评分**:
- 100%: 全部实现
- 80%: ROI + 胜率 + 归因
- 60%: ROI + 胜率
- 40%: 只有 ROI

#### 8️⃣ 自适应优化 (2%)

**检查项**:
- [ ] Machine Learning
- [ ] Parameter Tuning
- [ ] Regime Detection
- [ ] Feedback Loop

**评分**:
- 100%: ML + 自动调参
- 80%: 自动调参
- 60%: 手动调参
- 40%: 无优化

## 评估流程

### Step 1: 代码审查

```python
# 检查资金管理
check_file("signal_generator.py", ["kelly", "stake", "bankroll"])
check_file("bet_manager.py", ["max_stake", "exposure"])

# 检查风险管理
check_file("risk_manager.py", ["stop_loss", "drawdown", "correlation"])

# 检查数据质量
check_file("data_validator.py", ["validate", "verify", "anomaly"])
```

### Step 2: 功能测试

```bash
# 测试信号生成
python -m backend.workflows.generate_signals --test

# 测试数据质量
python -m backend.cli_quality quality --json

# 测试绩效追踪
python -m backend.cli_quality performance --days 30 --json
```

### Step 3: 差距分析

对每个要素:
1. 列出行业标准
2. 对比当前实现
3. 识别缺失功能
4. 评估风险等级 (P0/P1/P2)

### Step 4: 生成报告

```markdown
# 系统评估报告

## 综合评分：XX/100

## 各要素得分
| 要素 | 得分 | 状态 |
|------|------|------|
| 资金管理 | 80% | ✅ |
| 价值投注 | 100% | ✅ |
| 风险管理 | 40% | ⚠️ P0 |

## 关键差距 (P0)
1. 止损机制 - 连续亏损时不会停止
2. 最大敞口 - 可能过度集中风险

## 建议
1. 立即实现 P0 功能
2. 模拟盘测试 30 天
3. 验证准确率>50% 后再实盘
```

## 风险等级定义

### P0 - 高风险 (必须修复)
- 可能导致破产
- 数据可靠性问题
- 核心功能缺失

### P1 - 中风险 (建议修复)
- 影响盈利能力
- 效率问题
- 用户体验问题

### P2 - 低风险 (可选优化)
- 锦上添花功能
- 长期改进
- 性能优化

## 输出模板

```
📊 系统评估报告

综合评分：76.6/100 ⭐⭐⭐⭐

✅ 优势要素:
- 价值投注检测 (100%)
- 赔率监控 (100%)
- 自适应优化 (75%)

⚠️ 差距要素:
- 风险管理 (40%) - P0
- 执行系统 (60%) - P1
- 数据质量 (70%) - P1

🚨 P0 差距:
1. 止损机制 - 连续亏损时不会自动停止
2. 最大敞口限制 - 可能过度集中风险
3. 相关性分析 - 可能同时投注相关比赛

💡 建议:
1. 立即实现 P0 风控功能
2. 模拟盘测试至少 30 天
3. 验证策略准确率>50%
4. 再考虑开启实盘

⚠️ 风险提示：博彩有风险，投注需谨慎
```

## 相关文件

- `/Users/pika/codespace/trading/docs/system_evaluation.md` - 评估报告模板
- `/Users/pika/codespace/trading/backend/services/data_quality_monitor.py` - 数据质量
- `/Users/pika/codespace/trading/backend/services/performance_tracker.py` - 绩效追踪
- `/Users/pika/codespace/trading/backend/services/optimizer.py` - 自适应优化

## 关键洞察：为什么跟随赔率变动会输

### 赔率的本质
```
赔率 ≠ 真实概率
赔率 = 1 / (真实概率 × (1 - 庄家利润率))
庄家利润率 (Vig) = 5-8%
```

### 数学现实
| 公平概率 | 公平赔率 | 实际赔率 | 隐含概率 |
|---------|---------|---------|---------|
| 主胜 50% | 2.00 | 1.90 | 52.6% |
| 平局 30% | 3.33 | 3.20 | 31.3% |
| 客胜 20% | 5.00 | 4.50 | 22.2% |
| **总计** | **100%** | - | **106.1%** ⚠️ |

**结论：你需要至少 53-55% 的胜率才能盈亏平衡**

### 赔率变动的陷阱
```
错误逻辑："赔率从 2.0 降到 1.8 → 庄家看好 → 跟注"
实际情况：
1. 赔率变动反映投注量分布，不是庄家预测
2. 庄家在平衡风险，不是表达观点
3. 后期变动可能是"诱盘"
4. 你看到赔率时，最佳价值可能已消失
```

### La Liga 案例启示
- 整体低赔率策略：ROI **-4%** ❌
- La Liga +1.0-1.5 赔率：ROI **+4.1%** ✅（75 场，80% 胜率）
- **洞察**：不是"跟随赔率"有效，而是"特定联赛 + 特定盘口"组合有效
- **风险**：80% 胜率在小样本下可能回归均值

### 现实预期
| 指标 | 不切实际 | 现实目标 |
|------|---------|---------|
| 准确率 | 80%+ | 50-55% |
| ROI | 20%+ | 2-5% |
| 模式 | 自动化躺赢 | 持续学习迭代 |

### TimesFM 能力边界
**能解决**:
- ✅ 赔率时序模式识别
- ✅ 异常赔率检测
- ✅ 概率输出（不确定性量化）

**不能解决**:
- ❌ 庄家优势
- ❌ 内部信息获取
- ❌ 识别诱盘

---

## 注意事项

1. **不要高估系统**: 模拟盘结果≠实盘结果
2. **样本量要求**: 至少 30 天/100 场投注
3. **风控优先**: P0 功能不实现不开实盘
4. **持续监控**: 每周重新评估一次
5. **价值投注**: 唯一可持续的盈利方式（找赔率>真实概率的机会）
6. **数学门槛**: 胜率<53% 长期必输（庄家利润率 5-8%）
7. **暂停实盘**: 如果准确率<40%，立即停止并重新验证策略
