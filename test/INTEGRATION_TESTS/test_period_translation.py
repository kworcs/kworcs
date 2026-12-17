import pytest

from kworcs.application.i18n.Localizer import AppLocalizer
from test.scenario import Scenario


class TestDataAggregation_1_task_1_timebox_1_time_entry_9am:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app().disable_system_services()
            .set_selected_app_language("Deutsch")
        )
        yield

    def translate_german_to_english(self, param):
        return self.s.container.resolve(AppLocalizer).to_english_period(param)

    def test_german_to_english_period_translation_stunde(self):
        assert self.translate_german_to_english("Stunde") == "hour"

    def test_german_to_english_period_translation_tag(self):
        assert self.translate_german_to_english("Tag") == "day"

    def test_german_to_english_period_translation_woche(self):
        assert self.translate_german_to_english("Woche") == "week"

    def test_german_to_english_period_translation_monat(self):
        assert self.translate_german_to_english("Monat") == "month"

    def test_german_to_english_period_translation_quartal(self):
        assert self.translate_german_to_english("Quartal") == "quarter"

    def test_german_to_english_period_translation_jahr(self):
        assert self.translate_german_to_english("Jahr") == "year"

    def translate_english_to_german(self, param):
        return self.s.container.resolve(AppLocalizer).to_localised_period(param)

    def test_english_to_german_period_translation_stunde(self):
        assert self.translate_english_to_german("hour") == "Stunde"

    def test_english_to_german_period_translation_tag(self):
        assert self.translate_english_to_german("day") == "Tag"

    def test_english_to_german_period_translation_woche(self):
        assert self.translate_english_to_german("week") == "Woche"

    def test_english_to_german_period_translation_monat(self):
        assert self.translate_english_to_german("month") == "Monat"

    def test_english_to_german_period_translation_quartal(self):
        assert self.translate_english_to_german("quarter") == "Quartal"

    def test_english_to_german_period_translation_jahr(self):
        assert self.translate_english_to_german("year") == "Jahr"

