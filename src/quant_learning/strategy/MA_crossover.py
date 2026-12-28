from pandas import DataFrame


def MA_crossover_strategy(df: DataFrame):
    """
    均线策略

    当短期价格趋势强于长期价格趋势时买入；当短期趋势弱于长期趋势时卖出。
    """
    df = df.copy()
    golden_cross = df["MA5"] > df["MA20"] & df["MA5"].shift(-1) <= df["MA20"].shift(-1)
    dead_cross = df["MA5"] < df["MA20"] & df["MA5"].shift(-1) >= df["MA20"].shift(-1)
    df["signal"] = 0
    df.loc[golden_cross, "signal"] = 1
    df.loc[dead_cross, "signal"] = -1
