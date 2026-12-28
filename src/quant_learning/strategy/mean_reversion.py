from pandas import DataFrame


def mean_reversion_strategy(df: DataFrame, window: int = 20):
    """
    均值回归策略

    该策略基于均值回归原理，假设资产价格会围绕其均值波动。

    当价格偏离均值较大时，策略会进行反向操作，期望价格回归均值。
    """
    df = df.copy()
    df["rolling_mean"] = df["close"].rolling(window=window).mean()
