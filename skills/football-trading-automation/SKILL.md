---
name: football-trading-automation
description: 足球盘口交易系统自动化闭环实现 - 从手动到 7×24 小时自动运转的完整方案
version: 1.0
created: 2026-04-14
tags: [football, betting, automation, trading-system, closed-loop]
---

# 足球盘口交易系统自动化闭环

## 核心目标

将足球盘口交易系统从手动操作升级为 **7×24 小时自动运转** 的闭环系统，实现：
- 采集 → 分析 → 信号 → 下注 → 跟踪 → 结算 → 反馈 → 优化 全自动化
- 可配置的自动化程度（手动/半自动/全自动）
- 自适应优化机制（基于准确率调整阈值）

## 架构设计

### 8 步闭环流程

```
┌──────────┐     ┌──────────┐     ┌──────────┐
│  1. 采集  │ ──→ │  2. 分析  │ ──→ │  3. 信号  │
│ Collect  │     │ Analyze  │     │  Signal  │
└──────────┘     └──────────┘     └──────────┘
       ↑                                  │
       │                                  ↓
  ┌──────────┐     ┌──────────┐     ┌──────────┐
  │  8. 优化  │ ←── │  7. 反馈  │ ←── │  4. 下注  │
  │ Optimize │     │ Feedback │     │   Bet    │
  └──────────┘     └──────────┘     └──────────┘
       │                                  ↑
       ↓                                  │
  ┌──────────┐     ┌──────────┐          │
  │  数据清洗 │ ──→ │  6. 结算  │ ←────────┘
  │  Clean   │     │ Settle   │
  └──────────┘     └──────────┘
```

### 关键文件结构

```
backend/
├── collectors/
│   ├── scheduler.py           # 主调度器 (集成信号生成 + 自动下注)
│   ├── result_collector.py    # 结果收集 (集成自动通知)
│   └── api_football.py        # API-Football 采集器
├── workflows/
│   ├── closed_loop.py         # 完整闭环工作流
│   ├── generate_signals.py    # 信号生成工作流
│   ├── feedback_sender.py     # 反馈通知发送
│   └── feedback_sender_cli.py # CLI 通知命令
├── services/
│   ├── signal_generator.py    # 信号生成服务
│   ├── bet_manager.py         # 投注管理服务
│   ├── optimizer.py           # 自适应优化服务
│   └── result_tracker.py      # 结果追踪服务
└── config.py                  # 配置 (6 个自动化开关)
```

## 配置开关

### 环境变量 (.env)

```bash
# 自动化开关 (默认关闭，需手动开启)
AUTO_GENERATE_SIGNALS=true    # 采集后自动生成信号
AUTO_PLACE_BETS=true          # 自动执行下注
AUTO_SEND_NOTIFICATIONS=true  # 结算后自动发送微信通知

# 优化器配置
OPTIMIZER_ENABLED=true
OPTIMIZER_MIN_ACCURACY=0.45   # 准确率低于此值 → 提高阈值
OPTIMIZER_MAX_ACCURACY=0.55   # 准确率高于此值 → 降低阈值
OPTIMIZER_MIN_EDGE=0.03       # 最小 edge 阈值
OPTIMIZER_MAX_EDGE=0.05
OPTIMIZER_MIN_KELLY=0.01
OPTIMIZER_MAX_KELLY=0.02
```

### config.py 新增

```python
# 自动化配置 (默认关闭，用户需手动开启)
AUTO_GENERATE_SIGNALS: bool = False
AUTO_PLACE_BETS: bool = False
AUTO_SEND_NOTIFICATIONS: bool = False

# 优化配置
OPTIMIZER_ENABLED: bool = True
OPTIMIZER_MIN_ACCURACY: float = 0.45
OPTIMIZER_MAX_ACCURACY: float = 0.55
OPTIMIZER_MIN_EDGE: float = 0.03
OPTIMIZER_MAX_EDGE: float = 0.05
OPTIMIZER_MIN_KELLY: float = 0.01
OPTIMIZER_MAX_KELLY: float = 0.02
```

## 实现步骤

### 步骤 1: 增强调度器 (scheduler.py)

在 `run_collection()` 中添加自动生成信号和自动下注逻辑：

```python
async def run_collection(
    focus_mode: bool = True,
    auto_generate_signals: bool = False,
    auto_place_bets: bool = False,
):
    # ... 采集代码 ...
    
    # 步骤 3: 自动生成信号 (如果配置开启)
    if auto_generate_signals or settings.AUTO_GENERATE_SIGNALS:
        logger.info("Auto-generating betting signals...")
        try:
            from backend.workflows.generate_signals import (
                analyze_and_generate_signals,
                save_signals_to_db,
                execute_signals,
            )
            
            async with async_session() as session:
                # 生成信号
                signals = await analyze_and_generate_signals(
                    session,
                    min_edge=settings.OPTIMIZER_MIN_EDGE,
                    min_kelly=settings.OPTIMIZER_MIN_KELLY,
                    total_bankroll=10000.0,
                )
                
                if signals:
                    saved_signals = await save_signals_to_db(session, signals)
                    summary["signals_generated"] = len(saved_signals)
                    
                    # 步骤 4: 自动下注 (如果配置开启)
                    if auto_place_bets or settings.AUTO_PLACE_BETS:
                        exec_results = await execute_signals(session, auto=True)
                        executed_count = len([
                            r for r in exec_results 
                            if r.get("status") == "executed"
                        ])
                        summary["bets_executed"] = executed_count
        except Exception as e:
            logger.exception(f"Failed to generate/execute signals: {e}")
```

### 步骤 2: 增强结果收集器 (result_collector.py)

在 `update_results_from_api()` 中添加自动通知：

```python
async def update_results_from_api(
    days_back: int = 3,
    auto_send_notifications: bool = False,
) -> dict:
    # ... 更新结果代码 ...
    
    # 自动发送反馈通知 (如果配置开启)
    if auto_send_notifications or settings.AUTO_SEND_NOTIFICATIONS:
        logger.info("Auto-sending feedback notification...")
        try:
            from backend.workflows.feedback_sender import send_settlement_notification
            
            notification_result = await send_settlement_notification(
                settled_bets=summary["settled_bets"],
                total_profit=summary["total_profit"],
                dry_run=False,
            )
            
            summary["notification_sent"] = notification_result.get("sent", False)
        except Exception as e:
            logger.exception(f"Failed to send feedback notification: {e}")
```

### 步骤 3: 创建优化器 (optimizer.py)

实现基于准确率的自适应阈值调整：

```python
class OptimizerService:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def calculate_signal_accuracy(self, days: int = 30) -> float:
        """计算过去 N 天的信号准确率"""
        from backend.models.betting import Bet
        
        cutoff = datetime.utcnow() - timedelta(days=days)
        
        # 统计已结算投注
        settled_stmt = select(func.count(Bet.id)).where(
            Bet.status == "SETTLED",
            Bet.settled_at >= cutoff
        )
        total_settled = (await self.session.execute(settled_stmt)).scalar() or 0
        
        if total_settled == 0:
            return 0.0
        
        # 统计赢的投注
        won_stmt = select(func.count(Bet.id)).where(
            Bet.status == "SETTLED",
            Bet.result == "WON",
            Bet.settled_at >= cutoff
        )
        won_count = (await self.session.execute(won_stmt)).scalar() or 0
        
        return won_count / total_settled
    
    async def calculate_optimized_thresholds(self, accuracy: float) -> dict:
        """基于准确率计算优化后的阈值"""
        current = await self.get_current_thresholds()
        optimized = current.copy()
        
        # 准确率低于阈值 → 提高标准 (更严格)
        if accuracy < settings.OPTIMIZER_MIN_ACCURACY:
            edge_increase = min(0.02, current["min_edge"] * 0.5)
            optimized["min_edge"] = min(
                current["min_edge"] + edge_increase,
                settings.OPTIMIZER_MAX_EDGE
            )
        
        # 准确率高于阈值 → 降低标准 (更宽松)
        elif accuracy > settings.OPTIMIZER_MAX_ACCURACY:
            edge_decrease = min(0.01, current["min_edge"] * 0.3)
            optimized["min_edge"] = max(
                current["min_edge"] - edge_decrease,
                settings.OPTIMIZER_MIN_EDGE
            )
        
        return optimized
```

### 步骤 4: 创建反馈发送器 (feedback_sender.py)

生成并发送每日报告：

```python
async def send_daily_report(
    contact: Optional[str] = None,
    dry_run: bool = False,
    days: int = 1,
) -> dict:
    """生成并发送每日闭环执行报告"""
    from backend.db.engine import async_session
    from backend.models.betting import Bet, BettingSignal
    
    async with async_session() as session:
        # 统计各项数据
        cutoff = datetime.utcnow() - timedelta(days=days)
        
        # 信号统计
        signal_stmt = select(func.count(BettingSignal.id)).where(
            BettingSignal.created_at >= cutoff
        )
        total_signals = (await session.execute(signal_stmt)).scalar() or 0
        
        # 投注统计
        bet_stmt = select(func.count(Bet.id)).where(
            Bet.placed_at >= cutoff
        )
        total_bets = (await session.execute(bet_stmt)).scalar() or 0
        
        # 盈亏统计
        profit_stmt = select(func.sum(Bet.profit_loss)).where(
            Bet.status.in_(["WON", "LOST"]),
            Bet.settled_at >= cutoff
        )
        total_profit = (await session.execute(profit_stmt)).scalar() or 0.0
        
        # 生成报告消息
        message_text = f"""⚽ 足球盘口交易闭环报告
生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} (北京时间)
统计周期：过去 {days} 天

==================================================
📊 执行概览
==================================================
🔹 采集场次：{total_signals} 场
🔹 生成信号：{total_signals} 条
🔹 执行下注：{total_bets} 条

==================================================
💰 盈亏统计
==================================================
总盈亏：¥{total_profit:+.0f}

==================================================
⚠️ 风险提示：博彩有风险，投注需谨慎"""
        
        # 发送通知
        if not dry_run and settings.AUTO_SEND_NOTIFICATIONS:
            result = await send_wechat_message(
                contact=contact or settings.WECHAT_CONTACT,
                message=message_text,
            )
            return {"sent": True, "message_text": message_text, **result}
        else:
            return {"sent": False, "reason": "dry_run", "message_text": message_text}
```

## 三种运行模式

### 模式 1: 手动模式 (默认)
```bash
# 只采集数据
python -m backend.cli collect

# 手动生成信号
python -m backend.workflows.generate_signals --match-ids 489 490

# 手动执行下注
python -m backend.workflows.generate_signals --execute --auto

# 手动更新结果
python -m backend.cli result --auto
```

### 模式 2: 半自动
```bash
export AUTO_GENERATE_SIGNALS=true
python -m backend.cli collect
# → 采集后自动生成信号，但不自动下注
```

### 模式 3: 全自动 ⭐
```bash
export AUTO_GENERATE_SIGNALS=true
export AUTO_PLACE_BETS=true
export AUTO_SEND_NOTIFICATIONS=true
python -m backend.cli collect
# → 完整闭环自动执行
```

## 定时任务配置

### Cron 配置
```bash
# 每 30 分钟采集一次
*/30 * * * * cd /Users/pika/codespace/trading && \
    source .venv/bin/activate && \
    export AUTO_GENERATE_SIGNALS=true && \
    export AUTO_PLACE_BETS=true && \
    python -m backend.cli collect --json >> ~/.hermes/cron/collect.log 2>&1

# 每天 00:00 执行优化
0 0 * * * cd /Users/pika/codespace/trading && \
    source .venv/bin/activate && \
    python -m backend.services.optimizer --run-daily >> ~/.hermes/cron/optimize.log 2>&1

# 每天 23:00 发送每日报告
0 23 * * * cd /Users/pika/codespace/trading && \
    source .venv/bin/activate && \
    python -m backend.workflows.feedback_sender_cli --days 1 \
    >> ~/.hermes/cron/report.log 2>&1
```

## 测试验证

### 测试 1: 采集 + 自动生成信号
```bash
export AUTO_GENERATE_SIGNALS=true
python -m backend.cli collect --json | jq '.signals_generated'
# 期望输出：> 0
```

### 测试 2: 完整闭环
```bash
export AUTO_GENERATE_SIGNALS=true
export AUTO_PLACE_BETS=true
python -m backend.cli collect --json | jq '{
  signals: .signals_generated,
  bets: .bets_executed
}'
```

### 测试 3: 优化器
```bash
python -c "
import asyncio
from backend.services.optimizer import OptimizerService
from backend.db.engine import async_session

async def test():
    async with async_session() as session:
        opt = OptimizerService(session)
        accuracy = await opt.calculate_signal_accuracy(days=30)
        print(f'准确率：{accuracy:.2%}')
        
        thresholds = await opt.get_current_thresholds()
        print(f'当前阈值：{thresholds}')
        
        optimized = await opt.calculate_optimized_thresholds(accuracy)
        print(f'优化后阈值：{optimized}')

asyncio.run(test())
"
```

## 关键发现与陷阱

### 发现 1: 配置优先级
```
命令行参数 > 环境变量 > config.py 默认值
```
在函数签名中同时支持参数和配置：
```python
async def run_collection(
    focus_mode: bool = True,
    auto_generate_signals: bool = False,  # 参数
):
    # 使用参数或配置中的值
    if auto_generate_signals or settings.AUTO_GENERATE_SIGNALS:
        # ...
```

### 发现 2: 信号生成需要完整赔率数据
信号生成依赖于 `odds_snapshots` 表中有完整的 home/draw/away 赔率：
```python
WHERE os.home_odds IS NOT NULL
AND os.draw_odds IS NOT NULL
AND os.away_odds IS NOT NULL
```
如果赔率数据不完整，信号生成会返回空结果。

### 发现 3: 优化器需要足够的历史数据
- 准确率计算基于已结算投注
- 建议至少 30 天数据或 50+ 已结算投注
- 初期数据不足时不会调整阈值

### 陷阱 1: 默认关闭所有自动化
**原因**: 用户需要先验证策略稳定性，再开启自动下注
**解决**: config.py 中所有自动化开关默认为 False

### 陷阱 2: 微信通知需要正确的联系人配置
**问题**: 通知发送失败但无错误提示
**解决**: 在 feedback_sender.py 中添加 dry_run 模式和详细日志

### 陷阱 3: 定时任务日志管理
**问题**: cron 任务输出丢失，难以排查问题
**解决**: 重定向到日志文件并配置日志轮转

## 验收标准

- [x] 执行 `collect` 后自动生成信号并可选自动下注
- [x] 执行 `result --auto` 后自动结算并发送微信通知
- [x] 配置文件中有明确的开关控制自动化程度
- [x] 所有新增代码有 logging 日志输出
- [x] 不破坏现有功能（向后兼容）
- [x] 支持三种运行模式（手动/半自动/全自动）

## 相关文件

- `/backend/collectors/scheduler.py` - 主调度器
- `/backend/collectors/result_collector.py` - 结果收集器
- `/backend/workflows/generate_signals.py` - 信号生成工作流
- `/backend/workflows/feedback_sender.py` - 反馈发送器
- `/backend/services/optimizer.py` - 优化器服务
- `/backend/config.py` - 配置定义
- `/docs/AUTOMATION_COMPLETE.md` - 完整使用文档
