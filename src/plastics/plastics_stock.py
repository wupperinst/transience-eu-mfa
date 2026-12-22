import numpy as np


def compute_stock_step_with_deprived(stock, sf: np.ndarray, dt: float, deprived_rate: np.ndarray, i_t: int) -> np.ndarray:
    """
    Compute an inflow-driven stock and its outflow for time step i_t, cohort by cohort, with deprived volumes.

    Each cohort c (the time step in which it entered the stock) leaves the stock according to the lifetime
    distribution: the share of the cohort still in stock at the end of the previous time step that leaves in
    this time step is the conditional probability (sf[t-1,c] - sf[t,c]) / sf[t-1,c]. If sf[t-1,c] = 0, i.e.
    the cohort has outlived its lifetime, everything left of it leaves.
    The share deprived_rate of the outflow is not reachable for waste collection: it stays in the stock, in its
    own cohort, and is subject to the lifetime distribution again in the next time steps.
    Without deprived volumes, this gives the same results as flodym's InflowDrivenDSM.

    Args:
        stock: flodym stock (e.g. InflowDrivenDSM) with time as first dimension. Its inflow for time step i_t
            must be set. Its stock, outflow, _stock_by_cohort and _outflow_by_cohort are updated for time step i_t;
            outflows are net of deprived volumes.
        sf: survival factors (t, c, ...) of the lifetime model, broadcastable to the stock by cohort.
        dt: length of time step i_t (e.g. 0.25 for quarterly steps): flows are annual rates, stocks are masses.
        deprived_rate: share of the outflow in time step i_t that stays in the stock, broadcastable to the
            stock dimensions without time.

    Returns:
        Deprived volumes (annual rate) by cohort, shape (c, ...).
    """
    # Mass leaving each cohort in this time step (before deprivation)
    outflow = np.zeros(stock._stock_by_cohort.shape[1:]) # c, ...
    stock_prev = stock._stock_by_cohort[i_t - 1, :i_t] if i_t > 0 else None
    if i_t > 0:
        sf_prev = sf[i_t - 1, :i_t]
        sf_now = sf[i_t, :i_t]
        leaving_share = np.divide(sf_prev - sf_now, sf_prev, out=np.ones(np.broadcast(sf_prev, sf_now).shape), where=(sf_prev > 0))
        outflow[:i_t] = stock_prev * leaving_share
    new_cohort = stock.inflow.values[i_t] * dt
    outflow[i_t] = new_cohort * (1.0 - sf[i_t, i_t])

    # Deprived volumes stay in their cohort
    outflow_net = outflow * (1.0 - deprived_rate)

    if i_t > 0:
        stock._stock_by_cohort[i_t, :i_t] = stock_prev - outflow_net[:i_t]
    stock._stock_by_cohort[i_t, i_t] = new_cohort - outflow_net[i_t]
    stock._outflow_by_cohort[i_t] = outflow_net / dt
    stock.stock.values[i_t] = stock._stock_by_cohort[i_t].sum(axis=0)
    stock.outflow.values[i_t] = outflow_net.sum(axis=0) / dt
    return (outflow - outflow_net) / dt


def init_stock_by_cohort(stock):
    """Reset the stock, outflow and their cohort arrays of a flodym stock before a step-by-step computation."""
    n_t = stock.stock.values.shape[0]
    shape_cohort = (n_t,) + stock.stock.values.shape
    stock._stock_by_cohort = np.zeros(shape_cohort)
    stock._outflow_by_cohort = np.zeros(shape_cohort)
    stock.stock.values[...] = 0.0
    stock.outflow.values[...] = 0.0
