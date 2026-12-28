from pathlib import Path

import akshare as ak
import matplotlib.pyplot as plt
import pandas as pd


def fetch_data(symbol: str) -> pd.DataFrame:
    """获取 ETF 历史行情"""
    df = ak.fund_etf_hist_em(
        symbol=symbol,
        period="daily",
        start_date="20250101",
        end_date="20261220",
        adjust="qfq",
    )
    return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """清洗行情数据"""
    df = df.copy()
    df = df.rename(
        columns={
            "日期": "date",
            "开盘": "open",
            "收盘": "close",
            "最高": "high",
            "最低": "low",
            "成交量": "volume",
            "成交额": "amount",
            "振幅": "amplitude",
            "涨跌幅": "change_percent",
            "涨跌额": "change",
            "换手率": "turnover_rate",
        }
    )
    df["date"] = pd.to_datetime(df["date"])
    df = df.dropna(subset=["date", "close"])
    df = df.drop_duplicates(subset=["date"])
    df = df.sort_values("date").reset_index(drop=True)
    return df


def calculate_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """计算基础金融指标"""
    df = df.copy()
    df["returns"] = df["close"].pct_change()
    df["MA5"] = df["close"].rolling(5).mean()
    df["MA20"] = df["close"].rolling(20).mean()
    df["MA60"] = df["close"].rolling(60).mean()
    df["volatility_20"] = df["returns"].rolling(20).std()
    df["cumulative_nav"] = (1 + df["returns"].fillna(0)).cumprod()
    df["historical_peak_nav"] = df["cumulative_nav"].cummax()
    df["drawdown"] = df["cumulative_nav"] / df["historical_peak_nav"] - 1
    # adjust=False 表示严格使用递推式计算，不允许加权平均
    df["EMA12"] = df["close"].ewm(span=12, adjust=False).mean()
    df["EMA26"] = df["close"].ewm(span=26, adjust=False).mean()
    df["DIF"] = df["EMA12"] - df["EMA26"]
    df["DEA"] = df["DIF"].ewm(span=9, adjust=False).mean()
    df["MACD"] = 2 * (df["DIF"] - df["DEA"])
    df["momentum_20"] = df["close"] / df["close"].shift(20) - 1
    delta = df["close"].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    avg_loss = loss.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    rs = avg_gain / avg_loss
    df["RSI"] = 100 - (100 / (1 + rs))
    return df


def save_data(df: pd.DataFrame, symbol: str):
    """保存分析结果"""
    path = Path("src/quant_learning/data/processed")
    path.mkdir(parents=True, exist_ok=True)
    df.to_csv(path / f"{symbol}_analysis.csv", index=False, encoding="utf-8-sig")


def plot_data(df: pd.DataFrame):
    """绘制行情图"""
    plt.rcParams["font.sans-serif"] = ["SimHei"]
    plt.rcParams["axes.unicode_minus"] = False
    plt.figure(figsize=(14, 6))
    plt.plot(df["date"], df["close"], label="Close")
    plt.plot(df["date"], df["MA5"], label="MA5")
    plt.plot(df["date"], df["MA20"], label="MA20")
    plt.plot(df["date"], df["MA60"], label="MA60")
    plt.title("ETF Analysis")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.show()


# def etf_trend_strategy(df: pd.DataFrame):
#     """MA+MACD+RSI组合策略"""
#     buy_condition = (
#         (df["MA5"] > df["MA20"])
#         & (df["DIF"] > df["DEA"])
#         & (df["RSI"] > 50 & df["RSI"] < 70)
#     )
#     sell_condition = (df["MA5"] < df["MA20"]) | (df["DIF"] < df["DEA"])
#     df["signal"] = 0
#     df.loc[buy_condition, "signal"] = 1
#     df.loc[sell_condition, "signal"] = -1


# def main():
#     symbol = "510300"
#     # 获取
#     df = fetch_data(symbol)
#     # 清洗
#     df = clean_data(df)
#     # 计算
#     df = calculate_indicators(df)
#     # 保存
#     save_data(df, symbol)
#     # 输出分析结果
#     print(df.tail())
#     print(f"最大回撤：{df['回撤'].min():.2%}")
#     # 可视化
#     plot_data(df)


# if __name__ == "__main__":
#     main()
