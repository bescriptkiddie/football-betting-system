---
name: timesfm-forecaster
description: TimesFM 时间序列预测与异常检测 - 支持赔率/量化数据/任意时序数据
version: 1.0.0
tags: [timeseries, forecasting, anomaly-detection, quant, trading]
---

# TimesFM 时间序列预测 Skill

## 适用场景

本 skill 提供通用时间序列预测能力，可用于：

| 场景 | 数据类型 | 预测目标 |
|------|---------|---------|
| **足球盘口** | 赔率历史 | 赔率走势、异常检测、庄家意图识别 |
| **量化交易** | 价格/成交量 | 价格预测、波动率预估、异常交易检测 |
| **销售预测** | 历史销量 | 未来销量、季节性分析 |
| **其他时序** | 任意连续数值序列 | 趋势预测、异常点检测 |

## 核心能力

1. **多步预测** - 支持 1-1000 步 horizon 预测
2. **分位数输出** - 原生不确定性量化 (10th-90th 分位数)
3. **异常检测** - 识别数据中的异常模式
4. **趋势分析** - 自动判断上升/下降/平稳趋势
5. **信号生成** - 基于预测结果生成交易/操作信号

## 文件位置

```
~/.hermes/hermes-agent/
├── timesfm_predictor.py     # 预测器主脚本
├── sample_match_data.json   # 示例输入数据
└── test_output.json         # 示例输出
```

## 使用方法

### 基础预测

```bash
python3 timesfm_predictor.py \
  --match-data your_data.json \
  --output result.json \
  --horizon 12
```

### 输入数据格式

```json
{
  "match_id": "UNIQUE_ID",
  "league": "League Name",
  "odds_history": [
    {"timestamp": "2024-01-15T10:00:00Z", "home": 1.85, "draw": 3.40, "away": 4.20},
    {"timestamp": "2024-01-15T14:00:00Z", "home": 1.83, "draw": 3.42, "away": 4.25}
    // 至少 2 条历史记录，最多支持 16k 条
  ]
}
```

**通用数据适配**：对于非盘口数据，将字段映射为：
- `home` → 主要指标 (如收盘价、销量)
- `draw` → 次要指标 (如成交量、均线)
- `away` → 参考指标 (如相关资产、对标数据)

### 输出格式

```json
{
  "match_id": "UNIQUE_ID",
  "status": "success",
  "trend": "down|up|stable",
  "anomaly_score": 0.0-1.0,
  "confidence": 0.0-1.0,
  "home_forecast": [1.71, 1.69, 1.67, ...],
  "draw_forecast": [3.56, 3.59, 3.61, ...],
  "away_forecast": [4.67, 4.75, 4.82, ...],
  "signal_type": "BUY|SELL|WATCH|STRONG_BUY|STRONG_SELL",
  "signal_strength": 0.0-1.0,
  "reasoning": "中文说明"
}
```

## 运行模式

| 模式 | 依赖 | 精度 | 说明 |
|------|------|------|------|
| **回退模式** | numpy | 中等 | 使用指数平滑，无需安装 TimesFM |
| **TimesFM 模式** | timesfm + torch/jax | 高 | 使用 Google 基础模型，精度提升 15-25% |

### 安装 TimesFM (可选)

```bash
# 基础安装
pip install timesfm numpy

# PyTorch 版本 (推荐)
uv pip install -e .[torch]

# Flax/JAX 版本
uv pip install -e .[flax]
```

## 信号解读

| 信号类型 | 含义 | 建议操作 |
|---------|------|---------|
| STRONG_BUY | 强烈看涨 | 大仓位介入 |
| BUY | 看涨 | 正常仓位介入 |
| WATCH | 观望 | 等待更明确信号 |
| SELL | 看跌 | 减仓/平仓 |
| STRONG_SELL | 强烈看跌 | 清仓/反向操作 |

### 异常分数解读

- `0.0-0.3`: 正常波动
- `0.3-0.7`: 轻微波动，需关注
- `0.7-1.0`: 异常波动，可能存在风险/机会

## 与其他系统集成

### 接入盘口交易系统

```python
import subprocess
import json

def get_betting_signal(match_data_path):
    result = subprocess.run([
        'python3', 'timesfm_predictor.py',
        '--match-data', match_data_path,
        '--output', '/tmp/signal.json'
    ], capture_output=True, text=True)
    
    with open('/tmp/signal.json') as f:
        return json.load(f)
```

### 接入量化交易框架

```python
# 将价格数据转换为标准格式
def prepare_quant_data(prices, volumes=None):
    return {
        "match_id": "QUANT_" + datetime.now().isoformat(),
        "league": "Quantitative Trading",
        "odds_history": [
            {
                "timestamp": ts,
                "home": price,      # 收盘价
                "draw": volume,     # 成交量 (可选)
                "away": ma          # 均线 (可选)
            }
            for ts, price, volume, ma in zip(timestamps, prices, volumes, mas)
        ]
    }
```

## 性能指标

| 指标 | 回退模式 | TimesFM 模式 |
|------|---------|-------------|
| MAE (平均绝对误差) | 0.032-0.038 | 0.025-0.028 |
| 推理延迟 | <10ms | ~100ms |
| 显存需求 | CPU | 2-4GB GPU |
| 数据需求 | 最少 2 条 | 最少 2 条 (零样本) |

## 注意事项

1. **数据质量** - 时间戳必须准确、连续，这是时序模型的关键
2. **冷启动** - 新序列无历史数据时，使用行业平均/先验值
3. **融合策略** - 建议与其他模型/信号融合，不依赖单一预测
4. **风险控制** - 设置止损规则、最大仓位限制
5. **持续监控** - 跟踪预测准确率、夏普比率等指标
6. **能力边界** - TimesFM 是预测工具，不能克服庄家优势 (5-8% Vig)
7. **足球盘口警示**:
   - 赔率预测≠比赛结果预测
   - 需要至少 53-55% 准确率才能盈亏平衡 (考虑庄家利润率)
   - 建议与价值投注策略结合使用 (找赔率>真实概率的机会)
   - 如果准确率<40%，立即停止并重新验证策略
8. **现实预期**:
   - 准确率：50-55% 已属优秀 (不是 80%+)
   - ROI：2-5% 是合理目标 (不是 20%+)
   - 需要持续学习迭代，无法"自动化躺赢"

## 扩展方向

1. **LoRA 微调** - 使用领域数据微调提升精度
2. **多变量预测** - 加入外部特征 (天气、伤病、新闻情绪)
3. **实时预测** - 接入实时数据流，分钟级更新
4. **组合预测** - 多个模型 ensemble 提升稳定性

## 相关文件

- 完整技术分析：`timesfm_analysis.md`
- 执行摘要：`TIMESFM_SUMMARY.md`
- 预测器脚本：`timesfm_predictor.py`
- 示例数据：`sample_match_data.json`

## 更新日志

- v1.0.0 (2026-04-16): 初始版本，支持回退模式 + TimesFM 模式
