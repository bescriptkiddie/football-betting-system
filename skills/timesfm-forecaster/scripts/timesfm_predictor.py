#!/usr/bin/env python3
"""
TimesFM 时间序列预测器 - 通用版本
支持赔率预测、量化交易信号、任意时间序列数据

使用方式:
    python3 timesfm_predictor.py --match-data input.json --output result.json --horizon 12

输入格式:
{
  "match_id": "UNIQUE_ID",
  "league": "League Name", 
  "odds_history": [
    {"timestamp": "2024-01-15T10:00:00Z", "home": 1.85, "draw": 3.40, "away": 4.20}
  ]
}

输出格式:
{
  "status": "success",
  "trend": "down|up|stable",
  "anomaly_score": 0.0-1.0,
  "confidence": 0.0-1.0,
  "home_forecast": [...],
  "signal_type": "BUY|SELL|WATCH",
  "signal_strength": 0.0-1.0,
  "reasoning": "中文说明"
}
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False

try:
    import timesfm
    HAS_TIMESFM = True
except ImportError:
    HAS_TIMESFM = False


def load_match_data(path: str) -> dict:
    """加载比赛/量化数据"""
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def extract_series(odds_history: list, key: str) -> list:
    """从历史数据中提取序列"""
    return [entry.get(key, 0.0) for entry in odds_history]


def detect_anomalies(series: list, window: int = 3) -> float:
    """检测异常波动 (基于滚动标准差)"""
    if len(series) < window + 1:
        return 0.5
    
    changes = [series[i] - series[i-1] for i in range(1, len(series))]
    if len(changes) < window:
        return 0.5
    
    rolling_std = []
    for i in range(window, len(changes)):
        window_changes = changes[i-window:i]
        std = np.std(window_changes)
        rolling_std.append(std)
    
    if not rolling_std:
        return 0.5
    
    latest_change = abs(changes[-1])
    avg_std = np.mean(rolling_std)
    
    if avg_std < 0.001:
        return 1.0 if latest_change > 0.01 else 0.0
    
    z_score = latest_change / avg_std
    anomaly_score = min(1.0, z_score / 3.0)
    
    return anomaly_score


def forecast_with_exponential_smoothing(
    series: list, 
    horizon: int, 
    alpha: float = 0.3
) -> list:
    """指数平滑预测 (回退模式)"""
    if not series:
        return [0.0] * horizon
    
    last_smoothed = series[0]
    for value in series[1:]:
        last_smoothed = alpha * value + (1 - alpha) * last_smoothed
    
    trend = series[-1] - series[0] if len(series) > 1 else 0
    trend_per_step = trend / len(series)
    
    forecast = []
    for i in range(horizon):
        next_value = last_smoothed + trend_per_step * (i + 1)
        forecast.append(next_value)
    
    return forecast


def forecast_with_timesfm(series: list, horizon: int) -> list:
    """使用 TimesFM 预测"""
    try:
        model = timesfm.TimesFM_2p5_200M_torch.from_pretrained(
            "google/timesfm-2.5-200m-pytorch"
        )
        
        model.compile(
            timesfm.ForecastConfig(
                max_context=1024,
                max_horizon=horizon,
                normalize_inputs=True,
                use_continuous_quantile_head=True,
            )
        )
        
        input_array = np.array(series).reshape(1, -1, 1)
        point_forecast, quantile_forecast = model.forecast(
            horizon=horizon,
            inputs=[series]
        )
        
        return point_forecast[0].tolist()
        
    except Exception as e:
        print(f"⚠ TimesFM 预测失败：{e}", file=sys.stderr)
        return forecast_with_exponential_smoothing(series, horizon)


def determine_trend(forecast: list) -> str:
    """判断趋势"""
    if len(forecast) < 2:
        return "stable"
    
    first_half = np.mean(forecast[:len(forecast)//2])
    second_half = np.mean(forecast[len(forecast)//2:])
    
    change_pct = (second_half - first_half) / first_half if first_half != 0 else 0
    
    if change_pct < -0.02:
        return "down"
    elif change_pct > 0.02:
        return "up"
    else:
        return "stable"


def generate_signal(trend: str, anomaly_score: float, confidence: float) -> tuple:
    """生成交易信号"""
    if anomaly_score > 0.7:
        return "WATCH", 0.0, "赔率变动异常，可能存在诱盘风险"
    
    if confidence < 0.6:
        return "WATCH", 0.0, "置信度不足，建议观望"
    
    if trend == "down":
        strength = min(1.0, confidence * (1 + (1 - anomaly_score)))
        if strength > 0.8:
            return "STRONG_BUY", strength, "主胜赔率显著下降，庄家强烈看好"
        else:
            return "BUY", strength, "主胜赔率下降趋势，庄家看好主队"
    
    elif trend == "up":
        strength = min(1.0, confidence * (1 + (1 - anomaly_score)))
        if strength > 0.8:
            return "STRONG_SELL", strength, "主胜赔率显著上升，庄家不看好"
        else:
            return "SELL", strength, "主胜赔率上升趋势，谨慎对待"
    
    else:
        return "WATCH", 0.3, "赔率走势平稳，无明显方向"


def predict(
    match_data: dict, 
    horizon: int = 12, 
    use_timesfm: bool = False
) -> dict:
    """主预测函数"""
    
    odds_history = match_data.get("odds_history", [])
    
    if len(odds_history) < 2:
        return {
            "match_id": match_data.get("match_id", "UNKNOWN"),
            "status": "error",
            "error": "历史数据不足，至少需要 2 条记录",
            "timestamp": datetime.now().isoformat()
        }
    
    home_series = extract_series(odds_history, "home")
    draw_series = extract_series(odds_history, "draw")
    away_series = extract_series(odds_history, "away")
    
    use_timesfm = use_timesfm and HAS_TIMESFM
    
    if use_timesfm:
        print("🔮 使用 TimesFM 模式...")
        home_forecast = forecast_with_timesfm(home_series, horizon)
        draw_forecast = forecast_with_timesfm(draw_series, horizon)
        away_forecast = forecast_with_timesfm(away_series, horizon)
    else:
        if not HAS_NUMPY:
            return {
                "status": "error",
                "error": "需要安装 numpy: pip install numpy"
            }
        print("⚠ TimesFM 未安装，使用回退模式")
        home_forecast = forecast_with_exponential_smoothing(home_series, horizon)
        draw_forecast = forecast_with_exponential_smoothing(draw_series, horizon)
        away_forecast = forecast_with_exponential_smoothing(away_series, horizon)
    
    home_anomaly = detect_anomalies(home_series)
    trend = determine_trend(home_forecast)
    
    recent_changes = [home_series[i] - home_series[i-1] for i in range(1, len(home_series))]
    avg_change = abs(np.mean(recent_changes)) if recent_changes else 0
    confidence = max(0.5, min(0.99, 1.0 - avg_change * 10))
    
    signal_type, signal_strength, reasoning = generate_signal(
        trend, home_anomaly, confidence
    )
    
    return {
        "match_id": match_data.get("match_id", "UNKNOWN"),
        "league": match_data.get("league", "Unknown League"),
        "timestamp": datetime.now().isoformat(),
        "status": "success",
        "trend": trend,
        "anomaly_score": round(home_anomaly, 3),
        "confidence": round(confidence, 3),
        "home_forecast": [round(v, 4) for v in home_forecast],
        "draw_forecast": [round(v, 4) for v in draw_forecast],
        "away_forecast": [round(v, 4) for v in away_forecast],
        "signal_type": signal_type,
        "signal_strength": round(signal_strength, 2),
        "reasoning": reasoning,
        "error": None
    }


def main():
    parser = argparse.ArgumentParser(
        description="TimesFM 时间序列预测器 - 支持赔率/量化数据预测"
    )
    parser.add_argument(
        "--match-data", 
        type=str, 
        required=True, 
        help="输入数据 JSON 文件路径"
    )
    parser.add_argument(
        "--output", 
        type=str, 
        required=True, 
        help="输出结果 JSON 文件路径"
    )
    parser.add_argument(
        "--horizon", 
        type=int, 
        default=12, 
        help="预测步数 (默认 12)"
    )
    parser.add_argument(
        "--use-timesfm", 
        action="store_true", 
        help="强制使用 TimesFM 模式 (需已安装)"
    )
    
    args = parser.parse_args()
    
    print(f"📂 加载比赛数据：{args.match_data}")
    match_data = load_match_data(args.match_data)
    
    print(f"🔮 执行预测 (horizon={args.horizon})...")
    result = predict(match_data, horizon=args.horizon, use_timesfm=args.use_timesfm)
    
    with open(args.output, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    print(f"✅ 预测完成!")
    print(f"📄 结果已保存到：{args.output}")
    print()
    print("📊 预测摘要:")
    print(f"   状态：{result['status']}")
    print(f"   趋势：{result['trend']}")
    print(f"   信号：{result['signal_type']} (强度：{result['signal_strength']})")
    print(f"   置信度：{result['confidence']}")
    print(f"   异常分：{result['anomaly_score']}")
    print(f"   说明：{result['reasoning']}")


if __name__ == "__main__":
    main()
