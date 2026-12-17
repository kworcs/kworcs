from kworcs.domain.stateless_services.temporal_normalisation.UpdateTemporalModelService import \
    calculate_task_duration_metric, TaskPeriodDuration, ExistingTaskDurationMetric


def test_current_period_is_refreshed():
    calculated = TaskPeriodDuration(
        task_id=1,
        period_id=10,
        duration_ms=5000,
        absence_ms=1000,
    )

    existing = ExistingTaskDurationMetric(
        task_id=1,
        period_type="day",
        period_id=10,
        current_duration_ms=4000,
        current_absence_ms=500,
        duration_ms=None,
        absence_ms=None,
    )

    result = calculate_task_duration_metric(
        period="day",
        current_period_id=10,
        calculated=calculated,
        existing=existing,
    )

    assert result.current_duration_ms == 5000
    assert result.current_absence_ms == 1000
    assert result.duration_ms is None
    assert result.absence_ms is None


def test_historical_period_is_sealed_only_once():
    calculated = TaskPeriodDuration(
        task_id=1,
        period_id=9,
        duration_ms=5000,
        absence_ms=1000,
    )

    existing = ExistingTaskDurationMetric(
        task_id=1,
        period_type="day",
        period_id=9,
        current_duration_ms=4000,
        current_absence_ms=500,
        duration_ms=4500,
        absence_ms=800,
    )

    result = calculate_task_duration_metric(
        period="day",
        current_period_id=10,
        calculated=calculated,
        existing=existing,
    )

    assert result.duration_ms == 4500
    assert result.absence_ms == 800

def test_historical_period_is_sealed_from_calculated_value():
    calculated = TaskPeriodDuration(
        task_id=1,
        period_id=9,
        duration_ms=5000,
        absence_ms=1000,
    )

    existing = ExistingTaskDurationMetric(
        task_id=1,
        period_type="day",
        period_id=9,
        current_duration_ms=5000,
        current_absence_ms=1000,
        duration_ms=None,
        absence_ms=None,
    )

    result = calculate_task_duration_metric(
        period="day",
        current_period_id=10,
        calculated=calculated,
        existing=existing,
    )

    assert result.duration_ms == 5000
    assert result.absence_ms == 1000