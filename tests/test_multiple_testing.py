from app.statistics.multiple_testing import benjamini_hochberg, bonferroni


def test_bonferroni_caps_at_one():
    assert bonferroni([0.6, 0.01])[0] == 1.0


def test_bh_monotonic_bounds():
    vals = benjamini_hochberg([0.01, 0.04, 0.2])
    assert all(0 <= v <= 1 for v in vals)
