# 足球盘口量化交易系统

> **Football Betting Quantitative Trading System**

基于 TimesFM 时序预测模型的足球盘口分析与交易决策系统。

---

## 📁 项目结构

```
football-betting-system/
├── skills/
│   ├── timesfm-forecaster/           # TimesFM 预测器（核心）
│   ├── football-odds-analysis/       # 盘口分析框架
│   ├── football-betting-trading-system/  # 交易闭环系统
│   ├── football-trading-automation/  # 自动化交易
│   ├── daily-betting-tips/           # 每日推荐生成
│   ├── football-daily-tips/          # 每日推荐（简化版）
│   ├── football-daily-tips-template/ # 推荐模板
│   ├── football-betting-system-enhancement/  # 系统增强
│   ├── betting-system-evaluation/    # 系统评估框架
│   └── backtest-verification/        # 回测验证方法
├── references/
│   ├── elon-musk-skill/              # 参考项目（第一性原理设计方法）
│   └── okx-quant-system/             # OKX 量化系统（新方向）
└── README.md
```

---

## 🎯 核心功能

### 1. TimesFM 预测器
- **位置**: `skills/timesfm-forecaster/`
- **功能**: 基于 Google TimesFM 模型的时序预测
- **支持**: 赔率预测、异常检测、趋势分析
- **脚本**: `scripts/timesfm_predictor.py`

### 2. 盘口分析框架
- **位置**: `skills/football-odds-analysis/`
- **功能**: 足球盘口数据采集、分析、庄家意图识别
- **数据源**: API-Football、The-Odds-API

### 3. 交易闭环系统
- **位置**: `skills/football-betting-trading-system/`
- **功能**: 从数据采集→分析→信号→下注→追踪的完整闭环
- **特点**: Agent-First 设计，支持多 agent 协作

### 4. 自动化交易
- **位置**: `skills/football-trading-automation/`
- **功能**: 7×24 小时自动运转的交易系统
- **聚焦**: 世界杯、五大联赛、重要赛事

---

## 📊 历史回测结果

基于 1752 场比赛的回测发现：

| 策略 | 场次 | 胜率 | ROI |
|------|------|------|-----|
| 低赔率策略 | 1752 | - | -4% |
| La Liga +1.0-1.5 赔率子策略 | 75 | 80% | +4.1% |

**结论**: 需要更多数据验证，聚焦重要赛事。

---

## 🚀 快速开始

### 1. 使用 TimesFM 预测器

```bash
cd ~/.hermes/skills/data-science/timesfm-forecaster
python scripts/timesfm_predictor.py --input your_data.csv --output predictions.json
```

### 2. 生成每日推荐

```bash
cd ~/.hermes/skills/data-science/daily-betting-tips
python generate_tips.py --date 2026-04-16
```

### 3. 回测验证

参考 `skills/backtest-verification/SKILL.md` 中的系统验证方法。

---

## 🛠️ 技术栈

- **预测模型**: Google TimesFM
- **数据采集**: API-Football, The-Odds-API
- **回测框架**: 自研（支持逐场回测）
- **自动化**: Cron jobs + Hermes Agent
- **通知**: WeChat/Telegram

---

## 📝 设计原则

### Agent-First
1. 所有功能 CLI 化 + JSON 输出（机器可读）
2. 支持多 agent 协作（collector/analyst/bettor/tracker/backtester）
3. 明确需求："让别的 agent 都可以接入我"

### 聚焦重要赛事
- 过滤低级别联赛
- 聚焦：世界杯、欧冠、五大联赛
- 重要球队：Real Madrid, Barcelona, Manchester, Liverpool 等

### 策略核心
- 跟随赔率变动趋势（庄家意图识别）
- 低赔率 + 重要联赛子策略
- 持续验证与优化

---

## ⚠️ 风险提示

1. **本系统仅供学习研究**，实盘下注需自行承担风险
2. **TimesFM 是预测工具**，不能保证 100% 准确
3. **历史回测不代表未来表现**
4. **请遵守当地法律法规**，理性购彩

---

## 🔗 相关项目

- **OKX 量化系统**: `references/okx-quant-system/` - 加密货币量化交易（新方向）
- **Elon Musk Skill**: `references/elon-musk-skill/` - 第一性原理设计方法参考

---

## 📄 License

MIT License

---

**版本**: v1.0.0  
**创建时间**: 2026-04-16  
**维护者**: Hermes Agent
