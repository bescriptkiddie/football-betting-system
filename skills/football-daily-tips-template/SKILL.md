---
name: football-daily-tips-template
description: 生成符合用户模板的每日足球盘口推荐 - 带中文联赛名、详细理由、反馈格式
version: 1.0
tags: [football, betting, daily-tips, template, wechat]
---

# 足球每日推荐模板生成 Skill

## 触发条件

当用户需要生成每日足球盘口推荐时使用此 skill，特别是：
- 用户要求"按照模板生成今日推荐"
- 需要发送带详细理由的投注建议
- 需要中文联赛名 + 北京时间格式
- 需要包含反馈收集格式

## 核心模板格式

```
⚽ 今日推荐 (带详细理由)

🥇 推荐 1 ⭐⭐ 曼联 vs 利兹联

```
时间：今天 03:00 英超
预测：主胜
赔率：1.57
下注：2% 本金
```

**推荐理由**:
1. 赔率 1.57 最低，隐含胜率 64%，庄家看好
2. Edge 10.0%，高价值机会 (10.0% 超额收益)
3. 英超主场优势明显，强队主场胜率高，低风险适合稳健投注

---

🥈 推荐 2 ⭐ 佛罗伦萨 vs 拉齐奥

```
时间：今天 02:45 意甲
预测：主胜
赔率：2.30
下注：1% 本金
```

**推荐理由**:
1. 赔率 2.30 适中，隐含胜率 43%
2. Edge 5.0%，中等价值空间
3. 意甲防守为主，强队小胜居多，⚠️ 中赔风险建议控制注码

==================================================

💡 建议
**稳健方案**: 只投推荐 1（2%）
**理由**: 曼联主场 + 低赔率 + 英超主场优势

==================================================

📝 记得反馈

```
推荐 1: 曼联 vs 利兹联
预测：主胜，赔率 1.57
下注：XXX 元
结果：✅/❌
盈亏：+XXX/-XXX
```

每天我会给你推送带详细理由的推荐，你实盘后反馈结果，我会根据结果优化策略！🎯
```

## 关键实现要点

### 1. 联赛中文翻译映射

```python
league_map = {
    "Premier League": "英超",
    "Serie A": "意甲",
    "La Liga": "西甲",
    "Bundesliga": "德甲",
    "Ligue 1": "法甲",
    "UEFA Champions League": "欧冠",
    "UEFA Europa League": "欧联杯",
    "FA Cup": "足总杯",
}

def translate_league(league_en: str) -> str:
    if not league_en:
        return "其他联赛"
    if league_en in league_map:
        return league_map[league_en]
    # 模糊匹配
    for en, zh in league_map.items():
        if en.lower() in league_en.lower():
            return zh
    return league_en
```

### 2. 理由生成逻辑

**理由 1 - 赔率分析**:
- 低赔 (<2.0): "赔率 X 最低，隐含胜率 X%，庄家看好"
- 中赔 (2.0-3.0): "赔率 X 适中，隐含胜率 X%"
- 高赔 (≥3.0): "赔率 X 较高，隐含胜率 X%"

**理由 2 - 价值空间**:
- Edge ≥10%: "高价值机会 (X% 超额收益)"
- Edge 5-10%: "中等价值空间"
- Edge 3-5%: "基础价值"

**理由 3 - 联赛特点 + 风险**:
```python
league_tips = {
    "英超": "主场优势明显，强队主场胜率高",
    "意甲": "防守为主，强队小胜居多",
    "西甲": "技术流，主场优势重要",
    "德甲": "进攻开放，大球居多",
    "法甲": "实力差距明显，强队稳定",
    "欧冠": "淘汰赛谨慎，防守优先",
}

if risk == "LOW":
    reason = f"{league_tip}，低风险适合稳健投注"
elif risk == "MEDIUM":
    reason = f"{league_tip}，⚠️ 中赔风险建议控制注码"
else:
    reason = "⚠️ 高赔高风险，不建议重注"
```

### 3. 推荐等级标注

```python
medal = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣"]
star_map = {
    "LOW": "⭐⭐",      # 低风险 - 双星
    "MEDIUM": "⭐",    # 中风险 - 单星
    "HIGH": "⚠️",      # 高风险 - 警告
}
```

### 4. 建议方案生成

```python
if low_odds_bets:
    recommendation = "稳健方案：只投推荐 1"
    reason = "低赔率 + 高胜率 + 风险控制"
elif mid_odds_bets:
    recommendation = "平衡方案：推荐 1+2"
    reason = "分散风险 + 价值机会"
else:
    recommendation = "激进方案：小注尝试"
    reason = "高赔率需谨慎，建议观望为主"
```

## 使用方式

### CLI 命令
```bash
cd /Users/pika/codespace/trading
source .venv/bin/activate

# 生成今日推荐
python -m backend.cli_tips

# 调整 Edge 阈值
python -m backend.cli_tips --min-edge 0.05

# 输出 JSON
python -m backend.cli_tips --json
```

### 直接调用
```python
from backend.workflows.daily_tips_template import generate_daily_tips

result = await generate_daily_tips(
    min_edge=0.03,
    total_bankroll=10000.0,
)

print(result["message_text"])
```

### 定时任务
```bash
# 每天 10:00 自动推送
0 10 * * * cd /Users/pika/codespace/trading && \
    source .venv/bin/activate && \
    python -m backend.cron.daily_tips
```

## 数据库要求

需要以下表结构:
- `betting_signals`: 投注信号 (id, match_id, direction, odds, edge, kelly_fraction, suggested_stake, risk_level, status)
- `matches`: 比赛 (id, home_team_id, away_team_id, commence_time, stage)
- `teams`: 球队 (id, name)

查询示例:
```sql
SELECT 
    bs.id, bs.match_id, bs.direction, bs.odds, bs.edge,
    bs.kelly_fraction, bs.suggested_stake, bs.risk_level,
    ht.name as home_team, at.name as away_team,
    strftime('%H:%M', m.commence_time) as match_time,
    COALESCE(m.stage, '其他联赛') as league_name
FROM betting_signals bs
JOIN matches m ON bs.match_id = m.id
JOIN teams ht ON m.home_team_id = ht.id
JOIN teams at ON m.away_team_id = at.id
WHERE DATE(bs.created_at) >= DATE(:today, '-1 day')
AND bs.status = 'PENDING'
ORDER BY bs.edge DESC, bs.suggested_stake DESC
```

## 反馈收集

用户下注后需要收集:
```
推荐 1: 曼联 vs 利兹联
预测：主胜，赔率 1.57
下注：XXX 元
结果：✅/❌
盈亏：+XXX/-XXX
```

系统根据反馈:
1. 记录准确率
2. 计算 ROI
3. 策略归因分析
4. A/B 测试优化

## 注意事项

1. **联赛信息缺失处理**: 如果 matches.stage 为 NULL，需要手动更新:
   ```sql
   UPDATE matches SET stage = 'Premier League' WHERE id = 1;
   ```
2. **数据库 schema**: 没有 leagues 表，使用 matches.stage 字段 (英文)，需要翻译映射
3. **北京时间转换**: commence_time 需要转换为 CST 时区
4. **Edge 阈值**: 默认 3%，可根据历史准确率调整
5. **风险控制**: 单场≤5%，单日≤20%，连输 5 场暂停

## 实战经验

### 典型结果跟踪格式

```
📊 今日结果汇总

✅ 已结算比赛:
- Crystal Palace 0-0 Newcastle (英超) → 推荐客胜 ❌ 输 -¥100
- Fiorentina 1-0 Lazio (意甲) → 推荐平局 ⏳ 待结算

💰 投注汇总:
- 总投注：5 条
- ✅ 赢：0 条 | ❌ 输：1 条 | ⏳ 待结算：4 条
- 胜率：0.0% (0/1)
- 总盈亏：-¥100 (已结算) + ¥472 (待结算)
```

### 策略优化循环

1. 生成推荐 → 2. 用户下注 → 3. 反馈结果 → 4. 记录准确率 → 5. 调整阈值

```python
# 准确率 < 45%: 提高 Edge 阈值到 5%
# 准确率 45-55%: 保持当前阈值
# 准确率 > 55%: 降低 Edge 阈值到 2.5%
```

### 数据质量监控集成

生成推荐前检查数据质量:
```bash
python -m backend.cli_quality quality --json | jq '.anomalies.count'
# 如果 > 0，今天数据有问题，谨慎推荐
```

### 绩效追踪集成

定期查看策略表现:
```bash
# 策略归因
python -m backend.cli_quality performance --strategy

# A/B 测试 (高 Edge vs 低 Edge)
python -m backend.cli_quality performance --ab-test "Edge 测试"
```

## 相关文件

- `/Users/pika/codespace/trading/backend/workflows/daily_tips_template.py` - 主模板
- `/Users/pika/codespace/trading/backend/cli_tips.py` - CLI 命令
- `/Users/pika/codespace/trading/backend/cron/daily_tips.py` - 定时任务
- `/Users/pika/codespace/trading/docs/DAILY_TIPS_GUIDE.md` - 使用指南
