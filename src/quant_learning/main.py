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
    df["日期"] = pd.to_datetime(df["日期"])
    df = df.dropna(subset=["日期", "收盘"])
    df = df.drop_duplicates(subset=["日期"])
    df = df.sort_values("日期").reset_index(drop=True)
    return df


def calculate_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """计算基础金融指标"""
    df = df.copy()
    df["收益率"] = df["收盘"].pct_change()
    df["MA5"] = df["收盘"].rolling(5).mean()
    df["MA20"] = df["收盘"].rolling(20).mean()
    df["MA60"] = df["收盘"].rolling(60).mean()
    df["波动率20"] = df["收益率"].rolling(20).std()
    df["累计净值"] = (1 + df["收益率"].fillna(0)).cumprod()
    df["历史最高净值"] = df["累计净值"].cummax()
    df["回撤"] = df["累计净值"] / df["历史最高净值"] - 1
    return df


def save_data(df: pd.DataFrame, symbol: str):
    """保存分析结果"""
    path = Path("src/quant_learning/data/processed")
    path.mkdir(parents=True, exist_ok=True)
    df.to_csv(path / f"{symbol}_analysis.csv", index=False, encoding="utf-8-sig")


def plot_data(df: pd.DataFrame):
    """绘制行情图"""
    plt.figure(figsize=(14, 6))
    plt.plot(df["日期"], df["收盘"], label="Close")
    plt.plot(df["日期"], df["MA5"], label="MA5")
    plt.plot(df["日期"], df["MA20"], label="MA20")
    plt.plot(df["日期"], df["MA60"], label="MA60")
    plt.title("ETF Analysis")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.show()


def main():
    symbol = "510300"
    # 获取
    df = fetch_data(symbol)
    # 清洗
    df = clean_data(df)
    # 计算
    df = calculate_indicators(df)
    # 保存
    save_data(df, symbol)
    # 输出分析结果
    print(df.tail())
    print(f"最大回撤：{df['回撤'].min():.2%}")
    # 可视化
    plot_data(df)


if __name__ == "__main__":
    main()
