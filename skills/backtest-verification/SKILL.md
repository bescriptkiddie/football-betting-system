---
name: backtest-verification
description: Systematic verification methodology for quantitative trading backtest results. Distinguish between "code bug" vs "strategy doesn't work" through multi-stage validation.
---

# Backtest Verification Skill

## When to Use

Use this skill when:
- Backtest results are unexpectedly poor (e.g., negative ROI)
- You need to verify if poor results are due to bugs or strategy flaws
- Validating a quantitative trading system before live deployment
- User requests systematic verification ("一步一步验证")

## Core Principle

**先验证数据，再验证策略** (Verify data first, then strategy)

**关键区分**: 是代码 bug 还是策略本身无效？
- 如果是 bug → 修复代码
- 如果是策略问题 → 改进策略，不是修复代码

---

## Verification Stages

### Stage 1: Data Validation (数据验证)

#### 1.1 Data Integrity Check
```python
# Verify CSV files
- Check file count and sizes
- Verify no missing values (odds, scores)
- Count total records per source

# Verify database import
- Compare record counts (CSV vs DB)
- Check data distribution by category
- Verify no data loss in import
```

#### 1.2 Data Quality Validation
```python
# Check odds ranges
- MIN/MAX/AVG for home/draw/away odds
- Expected: 1.0-10.0+, avg ~2.5-3.0

# Check result distribution
- Home win: ~45% (±5%)
- Draw: ~25% (±5%)
- Away win: ~30% (±5%)

# Manual spot check
- Review first 10-20 records
- Verify odds and scores look reasonable
```

**Pass Criteria**:
- No missing critical data (< 1%)
- Odds in reasonable ranges
- Result distribution matches football norms

---

### Stage 2: Backtest Logic Verification (回测逻辑验证)

#### 2.1 Manual Calculation
```python
# Manually calculate 10-20 matches
for each match:
    - Identify lowest odds
    - Determine predicted outcome
    - Compare with actual result
    - Calculate profit/loss
    - Sum to get ROI
```

#### 2.2 Multiple Independent Methods
```python
# Method 1: Python loop
# Method 2: SQL query with CTE
# Method 3: Vectorized numpy calculation

# Compare results:
- Win rate difference should be < 0.1%
- ROI difference should be < 0.1%
```

**Pass Criteria**:
- All methods produce identical results
- Manual calculation matches automated
- No logical bugs found

---

### Stage 3: Strategy Assumption Verification (策略假设验证)

#### 3.1 Check Strategy Logic
```python
# For "odds movement" strategy:
- Verify "early odds" vs "late odds" are actually temporal
- Check if different bookmakers ≠ time series
- Validate percentage change calculations

# For "low odds" strategy:
- Verify odds comparison logic
- Check result matching (H/D/A)
- Validate profit calculation
```

#### 3.2 Identify Data Limitations
```python
# Common issues:
- Different bookmakers ≠ time series
- Closing odds ≠ opening odds
- Average odds ≠ actual available odds
- Missing transaction costs
```

---

### Stage 4: Conclusion & Next Steps (结论与下一步)

#### Document Findings
```markdown
## Verification Results

| Check | Status | Conclusion |
|-------|--------|------------|
| Data Integrity | ✅/❌ | ... |
| Data Quality | ✅/❌ | ... |
| Backtest Logic | ✅/❌ | ... |
| Strategy Assumption | ✅/❌ | ... |

## Key Findings

1. [Fact] Data and code are correct
2. [Fact] Strategy ROI is -X%
3. [Inference] Strategy itself doesn't work (not a bug)

## Recommendations

1. If data/code bug → Fix it
2. If strategy flaw → Improve strategy, don't fix code
3. If data limitation → Get better data or change strategy
```

---

## Common Pitfalls

### ❌ Pitfall 1: Accepting Results Without Verification
**Wrong**: "ROI is -4%, strategy doesn't work"
**Right**: "Let me verify data and logic first"

### ❌ Pitfall 2: Confusing Bookmaker Differences with Time Series
**Wrong**: "B365 odds → Pinnacle odds = odds movement"
**Right**: "These are different companies, not temporal changes"

**Real Example (2026-04-14 verification)**:
- B365 avg odds: 2.71, Pinnacle avg odds: 2.78
- 76.7% of matches had B365 odds < Pinnacle odds
- This is **bookmaker pricing difference**, NOT temporal odds movement
- **Correct approach**: Need same bookmaker's opening vs closing odds, or hourly time-series data

### ❌ Pitfall 3: Not Distinguishing Bug vs Strategy Flaw
**Wrong**: "The code must have a bug" (when strategy is just unprofitable)
**Right**: "Code is correct, strategy itself needs improvement"

### ❌ Pitfall 4: Small Sample Size
**Wrong**: Concluding from < 100 matches
**Right**: Need 1000+ matches for statistical significance

---

## Example Workflow

```python
# 1. Data validation
verify_csv_integrity()  # 1752 matches, 0 missing
verify_database_import()  # Counts match
check_odds_ranges()  # 1.05-16.45, avg 2.72 ✅
check_result_distribution()  # 42%/25%/33% ✅

# 2. Backtest logic verification
manual_calc_10_matches()  # ROI -49.3% (small sample)
sql_calculation()  # ROI -4.0% (1752 matches)
python_calculation()  # ROI -4.0% (1752 matches)
# SQL vs Python difference: 0.00% ✅

# 3. Strategy assumption verification
check_odds_movement_logic()  # ❌ B365≠early, Pinnacle≠late
identify_data_limitation()  # Need temporal odds data

# 4. Conclusion
# - Data: ✅ Valid
# - Code: ✅ No bugs
# - Low odds strategy: ❌ Doesn't work (ROI -4%)
# - Odds movement strategy: ❌ Wrong data definition
```

---

## Output Format

Always provide:
1. **Verification table** with pass/fail status
2. **Key findings** (facts vs inferences clearly distinguished)
- Short-term: Use existing free data + The-Odds-API polling
- Medium-term: Scrape Odds Portal with residential proxies
- Long-term: Purchase professional data if strategy validated

---

## Browser-Based Data Source Verification

When evaluating if a website can provide needed data:

### Verification Checklist

1. **Site Navigation** (5 min)
   - [ ] Can access homepage
   - [ ] Can navigate to target league/competition
   - [ ] Can select historical seasons
   - [ ] Can see match list

2. **Data Availability** (10 min)
   - [ ] Match details visible (teams, date, score)
   - [ ] Odds data visible (1X2, multiple bookmakers)
   - [ ] Historical odds accessible (click into match)
   - [ ] Time-series data present (odds changes over time)

3. **Technical Feasibility** (15 min)
   - [ ] Privacy/cookie popups handled
   - [ ] Ads don't block content
   - [ ] JavaScript rendering works
   - [ ] No hard anti-bot measures (CAPTCHA, etc.)
   - [ ] Page loads reliably (>80% success)

4. **Scraping Assessment** (10 min)
   - [ ] Static HTML or dynamic JS?
   - [ ] API endpoints discoverable?
   - [ ] Rate limits observed?
   - [ ] Residential proxies needed?

### Decision Matrix

| Result | Recommendation |
|--------|---------------|
| All ✅ | Proceed with scraping |
| Mostly ✅, some ⚠️ | Try with workarounds |
| Multiple ❌ | Use alternative source |

**Example (Odds Portal, 2026-04-14)**:
- Site Navigation: ✅
- Data Availability: ⚠️ (some seasons fail to load)
- Technical Feasibility: ⚠️ (privacy popup, ads, anti-detection)
- **Verdict**: ⚠️ Feasible but needs residential proxies

---

## Related Skills

- `systematic-debugging` - For general bug investigation
- `quantitative-trading-module-implementation` - For building trading modules
- `football-betting-trading-system` - For the betting system context

---

## Notes

- Always save verification reports to `verification/` directory
- Use `VERIFICATION_PLAN.md` as the master plan
- Distinguish **已知事实** (known facts) from **推断** (inferences)
- Follow principle: "每次只改变一个变量，让数据说话"

---

## Advanced: Subset Analysis (Finding Profitable Niches)

When overall strategy shows negative ROI, test subsets:

### Pattern: Segment by Category

```python
# 1. By odds range
for odds_range in [(1.0, 1.5), (1.5, 2.0), (2.0, 2.5), (2.5, 3.0)]:
    subset = filter_by_odds(matches, odds_range)
    roi = calculate_roi(subset)
    # Example finding: 1.0-1.5 range had ROI -0.5%, 2.5-3.0 had ROI -9.5%

# 2. By league
for league in ['La Liga', 'Premier League', 'Bundesliga', ...]:
    subset = filter_by_league(matches, league)
    roi = calculate_roi(subset)
    # Example finding: La Liga ROI +0.7%, others -4% to -6%

# 3. By combination
subset = filter_by_league_and_odds(matches, 'La Liga', (1.0, 1.5))
roi = calculate_roi(subset)
# Example finding: La Liga + 1.0-1.5 odds → ROI +4.1% (75 matches)
```

### Interpretation

| Pattern | Implication |
|---------|-------------|
| All subsets negative | Strategy fundamentally flawed |
| Some subsets positive | Market inefficiency in niche |
| Positive subsets small sample | Need more data to verify |
| Positive subsets stable across seasons | Potential edge |

### Validation Requirements

For a positive subset to be considered **real edge** (not luck):
- ✅ Sample size > 100 matches (ideally 300+)
- ✅ Stable across multiple seasons
- ✅ Logical explanation (why this niche?)
- ✅ Survives transaction costs

**Example from 2026-04-14**:
- La Liga + 1.0-1.5 odds: ROI +4.1%, 75 matches, 1 season
- **Status**: ⚠️ Promising but needs validation (more seasons)
- **Next step**: Download 2023-24, 2022-23 data to verify

---

## Data Source Evaluation Framework

When evaluating data sources for backtesting:

| Source | Cost | Data Quality | Temporal Data | Difficulty |
|--------|------|-------------|---------------|------------|
| Odds Portal | Free | ⭐⭐⭐⭐ | ✅ (historical odds) | ⭐⭐⭐ (anti-scraping) |
| The-Odds-API | Free 500/mo | ⭐⭐⭐ | ✅ (if polling) | ⭐ (easy) |
| API-Football | Free 100/day | ⭐⭐ | ❌ (single point) | ⭐ (easy) |
| Football-Data.co.uk | Free | ⭐⭐⭐ | ❌ (closing only) | ⭐ (CSV download) |
| Professional data | $100-500/mo | ⭐⭐⭐⭐⭐ | ✅ (hourly/minute) | ⭐ (easy) |

**Recommendation**:
- Short-term: Use existing free data + The-Odds-API polling
- Medium-term: Scrape Odds Portal with residential proxies
- Long-term: Purchase professional data if strategy validated

---

## Session-Based Backtest Data Extraction

When backtesting recommendations from conversation/session logs (e.g., Hermes Agent sessions, chat logs):

### Why This Matters

**Real Example (2026-04-16)**:
- Initial backtest: "10-15% win rate, 3 days only 1 win"
- Accurate backtest (OpenCode): **40% win rate (2/5), ROI -36.18%**
- **Difference**: Data extraction accuracy

### Extraction Workflow

```python
# Step 1: Identify session files
sessions = find_sessions(
    directory="~/.hermes/sessions/",
    date_range=("2026-04-13", "2026-04-16"),
    pattern="*.json"
)

# Step 2: Extract recommendations
recommendations = []
for session in sessions:
    messages = load_session(session)
    for msg in messages:
        if contains_recommendation(msg):
            rec = extract_recommendation(msg)
            # Required fields:
            # - match (team names)
            # - prediction (H/D/A or specific outcome)
            # - odds (decimal)
            # - stake (% or amount)
            # - timestamp
            recommendations.append(rec)

# Step 3: Find results
for rec in recommendations:
    result = find_match_result(
        match=rec.match,
        date=rec.date,
        source="same session or external API"
    )
    rec.actual_result = result.score
    rec.outcome = determine_outcome(rec.prediction, result)
    rec.profit_loss = calculate_pnl(rec.odds, rec.stake, rec.outcome)

# Step 4: Generate report
report = {
    "total": len(recommendations),
    "won": sum(1 for r in recommendations if r.outcome == "win"),
    "lost": sum(1 for r in recommendations if r.outcome == "lost"),
    "win_rate": won / total,
    "roi": total_pnl / total_staked,
    "by_odds_range": analyze_by_odds_range(recommendations),
    "by_date": analyze_by_date(recommendations),
}
```

### Key Extraction Patterns

#### Pattern 1: Structured Recommendation Format
```markdown
# Look for patterns like:
"推荐 1: 曼联 vs 利兹联"
"预测：主胜"
"赔率：1.63"
"下注：2% 本金"
```

#### Pattern 2: Result Feedback Format
```markdown
# Look for patterns like:
"实际比分：1-2"
"结果：❌ 输"
"盈亏：-2.00%"
```

#### Pattern 3: Table Format
```markdown
# Look for markdown tables:
| 比赛 | 预测 | 赔率 | 下注 | 比分 | 结果 |
|------|------|------|------|------|------|
| 曼联 vs 利兹联 | 主胜 | 1.63 | 2% | 1-2 | ❌ |
```

### Accuracy Checklist

Before trusting backtest results:

- [ ] **Match names exactly match** (no fuzzy matching errors)
- [ ] **Odds are from correct bookmaker** (or average if specified)
- [ ] **Prediction type matches result type** (H/D/A correctly mapped)
- [ ] **Stake amounts are realistic** (0.5-5% typical)
- [ ] **Results are from actual matches** (not hypothetical)
- [ ] **No duplicate entries** (same match recommended twice)
- [ ] **Date/time is correct** (recommendation before kickoff)

### Common Pitfalls

#### ❌ Pitfall 1: Incomplete Data Extraction
```
Wrong: Only extracting "recommended matches"
Right: Also extracting "actual results" from same sessions
```

#### ❌ Pitfall 2: Wrong Result Matching
```
Wrong: Assuming "Fiorentina vs Lazio" on 04-13 = same as 04-14
Right: Verify exact date and kickoff time
```

#### ❌ Pitfall 3: Not Distinguishing Pending vs Settled
```
Wrong: Counting unsettled matches as losses
Right: Mark as "pending" until result confirmed
```

#### ❌ Pitfall 4: Quick & Dirty Extraction
```
Wrong: Manually reading sessions and copying numbers
Right: Use systematic script (delegate to agent if needed)
```

**Real Example**:
- My first backtest: ~10 minutes, manual extraction → "10-15% win rate"
- OpenCode backtest: ~7 minutes, systematic extraction → **40% win rate**
- **Lesson**: 10-minute "quick" backtest was 3x wrong

### When to Delegate

Delegate to another agent when:
- Session files > 100 (too many to scan manually)
- Need cross-referencing with external data (match results API)
- Require structured JSON output for further analysis
- Time-critical (parallel processing faster)

```python
# Example delegation prompt
delegate_task(
    goal="Extract betting recommendations from session logs and match with results",
    context="Sessions in ~/.hermes/sessions/*.json, date range 04-13 to 04-16",
    toolsets=["terminal", "file"],
    # Key requirements:
    # - Accurate match name extraction
    # - Proper prediction/result matching
    # - Distinguish settled vs pending
    # - Output structured JSON + Markdown report
)
```

### Output Format

Always produce:

1. **Summary Report** (`backtest_report.md`):
   - Core metrics (win rate, ROI, total bets)
   - Daily breakdown
   - Strategy breakdown (by odds range, league, etc.)
   - Detailed match-by-match table

2. **Raw Data** (`backtest_data.json`):
   - All recommendations with full metadata
   - Pending matches list
   - Statistics object
   - Machine-readable for further analysis

---

## Related Skills

- `systematic-debugging` - For general bug investigation
- `quantitative-trading-module-implementation` - For building trading modules
- `football-betting-trading-system` - For the betting system context
