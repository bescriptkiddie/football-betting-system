---
name: football-daily-tips
description: 生成每日足球赛事推荐 - 结合 OpenCode 数据精度 + Hermes 实盘跟踪优势
category: data-science
triggers:
  - 用户请求"今日比赛推荐"
  - 用户请求"生成盘口推荐"
  - 定时推送 (如用户开启)
---

## 每日足球推荐生成流程

### 1. 数据采集

```bash
# 使用 regions=eu 获取欧洲区比赛（更全面）
curl "https://api.the-odds-api.com/v4/sports/soccer/odds" \
  "?regions=eu&markets=h2c&dateFormat=iso" \
  "?apiKey=$THE_ODDS_API_KEY"
```

**关键参数**:
- `regions=eu` - 欧洲区（比 uk 更全面）
- `markets=h2c` - 胜平负 + 亚盘
- 筛选日期：精确匹配 UTC 日期，转换为北京时间 (UTC+8)

---

### 2. 数据过滤

```python
# 只保留重要赛事（五大联赛 + 欧冠）
IMPORTANT_LEAGUES = [
    "English Premier League",
    "Spanish La Liga",
    "Italian Serie A",
    "German Bundesliga",
    "French Ligue 1",
    "UEFA Champions League"
]

# 筛选当天比赛（北京时间）
def is_today_utc(utc_time):
    beijing_time = utc_to_beijing(utc_time)
    return beijing_time.date() == datetime.now(Beijing).date()
```

---

### 3. 赔率分析

```python
def analyze_odds(match):
    bookmakers = match['bookmakers']  # 如 24 家
    odds = [b['prices'][0]['odds'] for b in bookmakers]
    
    # 核心指标
    min_odds = min(odds)  # 最低赔率（庄家最看好）
    avg_odds = sum(odds) / len(odds)
    odds_spread = max(odds) - min(odds)  # 赔率差异（价值空间）
    implied_prob = 1 / min_odds  # 隐含胜率
    
    # 数据可信度
    confidence = "高" if len(bookmakers) >= 20 else "中" if len(bookmakers) >= 10 else "低"
    
    return {
        'min_odds': min_odds,
        'implied_prob': implied_prob,
        'bookmaker_count': len(bookmakers),
        'odds_spread': odds_spread,
        'confidence': confidence
    }
```

---

### 4. 推荐生成

**信心评估**:
| 赔率区间 | 隐含胜率 | 信心等级 | 下注比例 |
|---------|---------|---------|---------|
| 1.0-1.5 | 67%-100% | ⭐⭐⭐⭐ | 3-5% |
| 1.5-2.0 | 50%-67% | ⭐⭐⭐ | 2-3% |
| 2.0-3.0 | 33%-50% | ⭐⭐ | 1-2% |
| 3.0+ | <33% | ⭐ | 0.5-1% |

**策略匹配**:
- 西甲 + 赔率 1.0-1.5 → 历史 ROI +4.1% (75 场) → ⭐⭐⭐⭐⭐
- 其他联赛低赔 → 跟随庄家 → ⭐⭐⭐
- 中高赔率 → 谨慎推荐 → ⭐⭐

---

### 5. 输出模板

```markdown
## ⚽ 今日推荐 (带详细理由)

### 🥇 推荐 1 ⭐⭐ [球队 A] vs [球队 B]

```
时间：今天 HH:MM [联赛]
预测：[主胜/平/客胜]
赔率：X.XX
下注：X% 本金
```

**推荐理由**:
1. 赔率 X.XX 最低，隐含胜率 XX%，庄家看好
2. [赔率区间分析]
3. [联赛特点/历史数据]

**数据可信度**: ✅ XX 家博彩公司
**价值空间**: X.XX (最高 - 最低赔率差)
```

---

### 6. 实盘跟踪

**记录格式**:
```
推荐 X: [球队 A] vs [球队 B]
预测：XX，赔率 X.XX
下注：XXX 元
结果：✅/❌
比分：X-X
盈亏：+XXX/-XXX 元
```

**策略优化**:
- 每周统计胜率/ROI
- 识别高效子策略（如西甲 1.0-1.5）
- 调整信心评估阈值

---

##  pitfalls

1. **日期筛选**: UTC vs 北京时间转换错误 → 混入非当天比赛
2. **区域参数**: regions=uk 遗漏比赛 → 必须用 regions=eu
3. **赔率处理**: 只用平均赔率 → 需显示公司数量和差异
4. **仓位建议**: 过于激进 (5-8%) → 建议保守 (0.5-3%)
5. **球队名称**: 英文队名 → 需翻译为中文

---

## 验证步骤

1. ✅ 检查 API 返回的比赛日期（UTC）
2. ✅ 转换为北京时间筛选
3. ✅ 验证博彩公司数量 >= 10
4. ✅ 赔率差异 > 0.1 才有价值空间
5. ✅ 中文队名翻译准确

---

## 参考

- OpenCode 数据分析模式（多家对比 + 亚盘）
- Hermes 实盘跟踪系统（结果反馈 + 策略迭代）
- 历史回测：La Liga +1.0-1.5 赔率 ROI +4.1%
