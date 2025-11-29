
"""
Basic statistical helpers:
- two_proportion_z_test
- chi2_test_creatives (simplified)
"""
import math
import numpy as np
from scipy import stats

def two_proportion_z_test(x1, n1, x2, n2):
    """
    Returns z-statistic, p-value (two-sided), and effect size (difference in proportions)
    """
    p1 = x1 / n1
    p2 = x2 / n2
    p_pool = (x1 + x2) / (n1 + n2)
    se = math.sqrt(p_pool * (1 - p_pool) * (1/n1 + 1/n2))
    if se == 0:
        return 0.0, 1.0, p2 - p1
    z = (p1 - p2) / se
    p_value = 2 * (1 - stats.norm.cdf(abs(z)))
    effect_size = p2 - p1
    return z, p_value, effect_size

def chi2_test_creatives(data_out):
    """
    Very simplified: use top_n_by_impressions counts to build contingency.
    Returns statistic and p-value.
    """
    by_creative = data_out["aggregations"]["by_creative"]["top_n_by_impressions"]
    # Build vector of clicks
    clicks = [int(r.get("clicks", 0)) for r in by_creative if r.get("impressions", 0) > 0]
    # If less than 2 groups, cannot test
    if len(clicks) < 2:
        return {"statistic": 0.0, "p_value": 1.0, "groups": len(clicks)}
    # Create expected uniform distribution
    observed = np.array(clicks)
    expected = np.ones_like(observed) * observed.mean()
    stat = ((observed - expected)**2 / expected).sum()
    # Degrees of freedom = k-1
    df = len(observed) - 1
    pvalue = 1 - stats.chi2.cdf(stat, df) if df > 0 else 1.0
    return {"statistic": stat, "p_value": pvalue, "groups": len(observed)}
