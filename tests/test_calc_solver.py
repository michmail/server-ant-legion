from app.solvers.calc import calculate_buff


def test_calc_by_speedup_time():
    result = calculate_buff({"tier": 1, "mode": "time", "buildTimeSec": 30,
                             "speedupHours": 1, "food": 10, "leaves": 2})
    assert result["units"] == 120
    assert result["total_power"] == 480
    assert result["total_seconds"] == 3600
    assert result["resources"]["food"] == 1200
    assert result["resources"]["leaves"] == 240


def test_calc_by_target_power_rounds_up():
    result = calculate_buff({"tier": 10, "mode": "buff", "powerBuff": 101})
    assert result["units"] == 2
    assert result["total_power"] == 120


def test_calc_zero_build_time_is_safe():
    result = calculate_buff({"tier": 5, "mode": "time", "buildTimeSec": 0, "speedupHours": 10})
    assert result["units"] == 0
