from pandas import DataFrame


def time_series_momentum_strategy(df: DataFrame):
    """
    时间序列动量策略

    过去一段时间表现较好的资产，未来一段时间可能继续保持相对强势。
    """
    df = df.copy()
    df["signal"] = 0
    df.loc[df["momentum_20"] > 0, "signal"] = 1


def cross_section_momentum_strategy(
    df: DataFrame,
    range: int,
    period: int,
    pick_amount: int,
):
    """
    横截面动量策略

    同时比较x只 ETF，选择过去y日收益率最高的z只
    """
