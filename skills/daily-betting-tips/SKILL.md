---
name: daily-betting-tips
description: 每日足球赛事预测与下注方案生成 - 从 The-Odds-API 采集数据，生成带详细理由的中文推荐
version: 1.0
tags: [football, betting, odds, the-odds-api, daily-tips]
---

# 每日足球赛事预测技能

## 触发条件

用户需要每日足球比赛预测和下注方案时使用此技能。

## 核心策略

| 策略 | 条件 | 历史 ROI | 优先级 |
|------|------|---------|--------|
| 最佳策略 | 西甲 + 1.0-1.5 赔率 | +4.1% (75 场) | ⭐⭐⭐ |
| 常规推荐 | 赔率 1.5-2.0 | - | ⭐⭐ |
| 观察推荐 | 赔率 2.0-2.5 | - | ⭐ |
| 高风险 | 赔率>2.5 | - | ⚠️ |

## 工作流程

### 1. 数据采集

```python
import httpx
from datetime import datetime, timedelta
import pytz

api_key = "YOUR_API_KEY"  # 从.env 加载
beijing_tz = pytz.timezone('Asia/Shanghai')

# 获取当天日期范围
now_beijing = datetime.now(beijing_tz)
today_start = now_beijing.replace(hour=0, minute=0, second=0, microsecond=0)
today_end = today_start + timedelta(days=1)

# 目标联赛
LEAGUES = {
    "soccer_epl": "英超",
    "soccer_spain_la_liga": "西甲",
    "soccer_germany_bundesliga": "德甲",
    "soccer_italy_serie_a": "意甲",
    "soccer_france_ligue_one": "法甲",
    "soccer_uefa_champs_league": "欧冠"
}

# 采集数据 (关键：使用 regions=eu 获得更准确数据)
all_matches = []
for sport_key, league_name in LEAGUES.items():
    url = f"https://api.the-odds-api.com/v4/sports/{sport_key}/odds"
    params = {
        "apiKey": api_key,
        "regions": "eu",  # 关键：使用 eu 而非 uk
        "markets": "h2h",
        "oddsFormat": "decimal"
    }
    
    response = httpx.get(url, params=params, timeout=30)
    if response.status_code == 200:
        data = response.json()
        for event in data:
            commence_time = event.get('commence_time')
            try:
                dt = datetime.fromisoformat(commence_time.replace('Z', '+00:00'))
                dt_beijing = dt.astimezone(beijing_tz)
                # 只保留当天比赛
                if dt_beijing < today_start or dt_beijing >= today_end:
                    continue
            except:
                continue
            
            # 解析赔率 (关键：正确匹配球队名)
            bookmakers = event.get('bookmakers', [])
            if bookmakers:
                bm = bookmakers[0]
                markets = bm.get('markets', [])
                if markets:
                    outcomes = markets[0].get('outcomes', [])
                    if len(outcomes) >= 3:
                        home_team = event.get('home_team')
                        away_team = event.get('away_team')
                        home_odds = away_odds = draw_odds = None
                        for o in outcomes:
                            if o.get('name') == home_team:
                                home_odds = o.get('price')
                            elif o.get('name') == away_team:
                                away_odds = o.get('price')
                            elif o.get('name') == 'Draw':
                                draw_odds = o.get('price')
                        
                        if all([home_odds, away_odds, draw_odds]):
                            all_matches.append({
                                'league': league_name,
                                'home': translate_team(home_team),
                                'away': translate_team(away_team),
                                'time': dt_beijing,
                                'home_odds': home_odds,
                                'away_odds': away_odds,
                                'draw_odds': draw_odds,
                            })
```

### 2. 球队名翻译

```python
TEAM_TRANSLATIONS = {
    # 英超
    "Manchester United": "曼联", "Leeds United": "利兹联",
    "Liverpool": "利物浦", "Arsenal": "阿森纳", "Chelsea": "切尔西",
    "Manchester City": "曼城", "Tottenham Hotspur": "热刺",
    # 西甲
    "Real Madrid": "皇马", "Barcelona": "巴萨", "Atlético Madrid": "马竞",
    "Sevilla": "塞维利亚", "Real Betis": "贝蒂斯",
    # 德甲
    "Bayern Munich": "拜仁", "Borussia Dortmund": "多特蒙德",
    # 意甲
    "Inter Milan": "国米", "AC Milan": "AC 米兰", "Juventus": "尤文",
    # 法甲
    "Paris Saint Germain": "巴黎", "Marseille": "马赛", "Lyon": "里昂",
}

def translate_team(name):
    return TEAM_TRANSLATIONS.get(name, name)
```

### 3. 分析与推荐生成

```python
recommendations = []

for match in all_matches:
    home_odds = match['home_odds']
    away_odds = match['away_odds']
    draw_odds = match['draw_odds']
    
    # 找出最低赔率方
    min_odds = min(home_odds, away_odds, draw_odds)
    if min_odds == home_odds:
        prediction = "主胜"
        fav_team = match['home']
    elif min_odds == away_odds:
        prediction = "客胜"
        fav_team = match['away']
    else:
        prediction = "平局"
        fav_team = None
    
    # 策略匹配检查
    strategy_match = (match['league'] == '西甲' and 1.0 <= min_odds <= 1.5)
    
    # 信心等级
    if min_odds < 1.5:
        confidence = "⭐⭐⭐"
        confidence_desc = "高信心"
    elif min_odds < 2.0:
        confidence = "⭐⭐"
        confidence_desc = "中信心"
    elif min_odds < 2.5:
        confidence = "⭐"
        confidence_desc = "低信心"
    else:
        confidence = "⚠️"
        confidence_desc = "高风险"
    
    # 生成推荐理由
    reasons = []
    implied_prob = 1 / min_odds * 100
    reasons.append(f"赔率分析：{fav_team or prediction} 赔率{min_odds:.2f} 最低，隐含胜率{implied_prob:.0f}%")
    
    if strategy_match:
        reasons.append(f"🎯 **最佳策略**: 西甲 +1.0-1.5 赔率，历史 ROI +4.1%（75 场验证）")
    
    if min_odds < 1.5:
        reasons.append(f"赔率区间：<1.5 超低赔，庄家极度看好，但回报较低")
    elif min_odds < 2.0:
        reasons.append(f"赔率区间：1.5-2.0 低赔，庄家较为看好，性价比适中")
    elif min_odds < 2.5:
        reasons.append(f"赔率区间：2.0-2.5 中赔，势均力敌，风险较高")
    else:
        reasons.append(f"赔率区间：>2.5 高赔，高风险高回报，不建议重注")
    
    # 联赛特点
    league_notes = {
        "英超": "英超节奏快、对抗强，主场优势明显",
        "西甲": "西甲技术流，豪门稳定性强",
        "德甲": "拜仁统治力强，进攻足球",
        "意甲": "意甲防守为主，战术严谨",
        "法甲": "巴黎实力碾压，经常让出深盘",
        "欧冠": "欧冠淘汰赛强队更稳",
    }
    if match['league'] in league_notes:
        reasons.append(f"联赛特点：{league_notes[match['league']]}")
    
    # 风险提示
    risk_notes = []
    if strategy_match:
        risk_notes.append("历史验证有效的策略，但仍需控制风险")
    elif min_odds < 1.5:
        risk_notes.append("低赔率≠稳赢，注意冷门爆冷")
    elif min_odds > 2.0:
        risk_notes.append("赔率较高，建议小注或不投")
    
    recommendations.append({
        'time': match['time'],
        'league': match['league'],
        'match': f"{match['home']} vs {match['away']}",
        'prediction': prediction,
        'odds': min_odds,
        'confidence': confidence,
        'stake': 3 if strategy_match else (3 if min_odds < 1.5 else 2 if min_odds < 2.0 else 1),
        'strategy_match': strategy_match,
        'reasons': reasons,
        'risk_notes': risk_notes,
    })

# 排序：重点推荐优先
recommendations.sort(key=lambda x: (x['strategy_match'], x['odds']))
```

### 4. 输出格式

```markdown
# ⚽ 今日赛事预测 (带详细理由)

**日期**: YYYY-MM-DD (今天)
**生成时间**: HH:MM (北京时间)

---

## 🥇 推荐 1 [信心星级] 球队 A vs 球队 B

```
时间：今天 HH:MM | 联赛
预测：主胜/客胜/平局
赔率：X.XX
下注：X% 本金
```

**推荐理由**:
1. 赔率分析：...
2. 赔率区间：...
3. 联赛特点：...

**风险提示**:
- ...

---

## 💡 建议

**稳健方案**: 只投推荐 1（X%）
**理由**: ...

---

## 📝 记得反馈

```
推荐 1: 比赛名
预测：XX，赔率 X.XX
下注：XXX 元
结果：✅/❌
盈亏：+XXX/-XXX
```
```

## 关键注意事项

### 1. API 参数

- **regions**: 必须使用 `eu` 而非 `uk`（数据更准确）
- **oddsFormat**: `decimal`（小数赔率）
- **markets**: `h2h`（主客平）
- **配额**: 免费 500 次/月，建议每 90 分钟采集一次

### 2. 时间筛选

- 使用北京时间 (Asia/Shanghai)
- 只筛选当天 00:00-23:59 的比赛
- 注意 UTC 到北京时间的转换 (+8 小时)

### 3. 赔率解析

- 必须从同一家博彩公司获取 3 个赔率
- 球队名匹配要用原始英文名
- 平局标识为 "Draw"

### 4. 用户偏好

- 中文球队名
- 只推荐当天比赛
- 每场必须有详细理由
- 标注风险提示
- 实盘反馈格式要清晰

## 常见问题

### Q: 今天没有比赛怎么办？
A: 如实告知用户，说明原因（如：非比赛日、联赛间歇期），并预告下次有比赛的时间。

### Q: 没有符合最佳策略的比赛？
A: 明确告知"今日无西甲 1.0-1.5 赔率比赛"，提供次优选择，建议观望或小额投注。

### Q: 数据与 OpenCode 分析不一致？
A: 检查：
1. regions 参数是否为 `eu`
2. 是否使用了缓存数据
3. 时间筛选逻辑是否正确

## 相关文件

- `/Users/pika/codespace/trading/backend/collectors/the_odds_collector.py` - 采集脚本
- `/Users/pika/codespace/trading/THE_ODDS_COLLECTOR_GUIDE.md` - 配置指南
- `~/Library/LaunchAgents/com.the-odds.collector.plist` - 定时任务

## 成功标准

- ✅ 只推荐当天比赛
- ✅ 中文球队名
- ✅ 每场有详细理由
- ✅ 标注最佳策略（如有）
- ✅ 风险提示清晰
- ✅ 反馈格式明确
