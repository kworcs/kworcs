Me: if we wanted to parameterise the time units, which can be milliseonds, seconds, minutes, hours, would we have to duplicate all the current parameters for each of these?


No — and this is where the parameterisation can get quite powerful.

You **don't want a Cartesian-product list** containing:

* milliseconds × year
* milliseconds × quarter
* ...
* seconds × year
* seconds × quarter
* ...
* hours × day

Instead, make **time unit another parameter of the scenario**, while the temporal detail remains the second parameter.

KnowledgebaseFolderually:

```text
time_unit       detail_level

milliseconds    1
milliseconds    2
...
seconds         1
seconds         2
...
minutes         1
minutes         2
...
hours           1
hours           2
...
```

Then pytest can generate the combinations for you.

For example:

```python
@pytest.mark.parametrize(
    "time_unit",
    ["milliseconds", "seconds", "minutes", "hours"],
)
@pytest.mark.parametrize(
    "detail_level",
    [1, 2, 3, 4, 5],
)
class TestTemporalStatsReferenceYear:

    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request, time_unit, detail_level):
        request.cls.s = (
            Scenario()
            .with_test_app()
            .disable_system_services()
            .with_domain_1_hours_5_tasks()
            .iterate_one_year_of_periods_unit_hours(
                time_unit=time_unit
            )
        )
        request.cls.detail_level = detail_level
```

But there's an important issue here: **class-scoped fixtures and parametrisation interact in ways that can make this awkward**, depending on exactly how your `Scenario` is constructed.

More importantly, I think your test model is heading towards something better:

```python
@pytest.mark.parametrize(
    "time_unit",
    ["milliseconds", "seconds", "minutes", "hours"],
)
@pytest.mark.parametrize(
    "level, task, expected",
    [
        (1, "task_1_years_id", 1),
        (2, "task_2_quarters_id", 4),
        (3, "task_3_months_id", 12),
        (4, "task_4_weeks_id", 52),
        (5, "task_5_days_id", 365),
    ],
)
def test_timebox_count(
    self,
    time_unit,
    level,
    task,
    expected,
):
    if level > self.DETAIL_LEVEL:
        pytest.skip()

    ...
```

That produces **4 × 5 = 20 test cases automatically**, without duplicating the temporal parameters.

And you can make the expected values depend on the unit if they genuinely differ. For example, if your scenario's `with_domain_1_hours_5_tasks()` is really testing *one unit of the selected time unit*, then the scenario factory could simply receive:

```python
.with_domain_1_unit_5_tasks(time_unit)
```

The really nice end state would be something like:

```text
TemporalStatsReferenceYear
    milliseconds
        year
        quarter
        month
        week
        day

    seconds
        year
        quarter
        month
        week
        day

    minutes
        year
        quarter
        month
        week
        day

    hours
        year
        quarter
        month
        week
        day
```

with **one test implementation**.

And your `DETAIL_LEVEL` then becomes a particularly useful development switch: set it to `1` while debugging the fundamental calculation, and `5` when you want the complete matrix.

One thing I'd change, though: rather than passing `"milliseconds"` etc. as strings everywhere, I'd seriously consider using your existing time-unit enum/type if you have one. That will make this test matrix much less error-prone.
