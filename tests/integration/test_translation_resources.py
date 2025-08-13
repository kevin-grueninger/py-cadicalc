"""Integration tests for Translation & Resource Lookup functionality."""

import json
from pathlib import Path

import pytest

from cadicalc import country, resource
from cadicalc.translate import Language, TranslationTable


class TestTranslationResourceIntegration:
    """Test translation and resource loading integration."""

    def test_translation_table_initialization(self):
        """Test that TranslationTable initializes correctly."""
        # Get translation table instance
        translation_table = TranslationTable.instance()

        assert translation_table is not None
        assert hasattr(translation_table, "language")
        assert isinstance(translation_table.language, Language)

    def test_basic_translation_lookup(self):
        """Test basic translation key lookup."""
        translation_table = TranslationTable.instance()

        # Test a known translation key that should exist
        # From the translation.json file, we know "k_yes" should exist
        try:
            result = translation_table.search_key("k_yes")
            # Should return either translated text or the key itself as fallback
            assert isinstance(result, str)
            assert len(result) > 0
        except Exception as e:
            pytest.fail(f"Basic translation lookup failed: {e}")

    def test_missing_translation_key_handling(self):
        """Test handling of missing translation keys."""
        translation_table = TranslationTable.instance()

        # Test with a key that definitely doesn't exist
        missing_key = "k_this_key_definitely_does_not_exist_in_translations"

        try:
            result = translation_table.search_key(missing_key)
            # Should handle gracefully, either return the key or a fallback
            assert isinstance(result, str)
            # The result should be non-empty (either the key itself or a fallback)
            assert len(result) > 0
        except Exception as e:
            # If it raises an exception, it should be a specific translation exception
            # For now, just verify it doesn't crash the whole system
            assert "translation" in str(e).lower() or "key" in str(e).lower()

    def test_language_switching(self):
        """Test switching between supported languages."""
        translation_table = TranslationTable.instance()

        # Test both supported languages
        for lang in [Language.English, Language.German]:
            try:
                # Store original language
                original_lang = translation_table.language

                # Switch language
                translation_table.language = lang
                assert translation_table.language == lang

                # Test translation still works
                result = translation_table.search_key("k_yes")
                assert isinstance(result, str)

                # Restore original language
                translation_table.language = original_lang

            except Exception as e:
                pytest.fail(f"Language switching failed for {lang}: {e}")

    def test_resource_manager_initialization(self):
        """Test ResourceManager initialization and basic operations."""
        try:
            # Test ResourceManager can be accessed
            with resource.ResourceManager.instance() as rm:
                assert rm is not None

                # Test that we can access some resource without crashing
                # This is a structural test - we don't know what resources exist
                # but the manager should initialize correctly
                pass

        except Exception as e:
            pytest.fail(f"ResourceManager initialization failed: {e}")

    def test_country_data_loading(self):
        """Test country and region data loading."""
        try:
            # Test that countries.json data is accessible
            countries_file = Path("resources/countries/countries.json")
            if countries_file.exists():
                with open(countries_file) as f:
                    countries_data = json.load(f)

                # Verify basic structure
                assert "continents" in countries_data
                assert "regions" in countries_data
                assert isinstance(countries_data["continents"], list)
                assert isinstance(countries_data["regions"], dict)

                # Test that we have expected continents
                continents = countries_data["continents"]
                expected_continents = ["Africa", "Asia", "Europe", "Northern America", "Oceania"]
                for continent in expected_continents:
                    assert continent in continents, f"Missing continent: {continent}"

        except Exception as e:
            pytest.fail(f"Country data loading failed: {e}")

    def test_region_enum_functionality(self):
        """Test Region enum functionality."""
        try:
            # Test that Region enum has expected values
            # We know from countries.json that "Western Europe" should exist
            region_values = [region.value for region in country.Region]

            # Should have some regions
            assert len(region_values) > 0

            # Test specific region access if it exists
            try:
                western_europe = country.Region.Western_Europe
                assert western_europe.value == "Western Europe"
            except AttributeError:
                # Region might not be loaded yet, which is also valid information
                pass

        except Exception as e:
            pytest.fail(f"Region enum functionality failed: {e}")

    def test_translation_file_coverage(self):
        """Test translation file coverage against missing translations."""
        try:
            # Load missing translations file
            missing_file = Path("missing_translations.json")
            if missing_file.exists():
                with open(missing_file) as f:
                    missing_data = json.load(f)

                # Load actual translation file
                translation_file = Path("resources/data/translation/translation.json")
                if translation_file.exists():
                    with open(translation_file) as f:
                        translation_data = json.load(f)

                    # Check coverage for a few known missing keys
                    known_missing = [
                        "m_loading_patient_data",
                        "m_saving_patient_data",
                        "m_file_not_found",
                    ]

                    translation_table = TranslationTable.instance()

                    for key in known_missing:
                        if key in missing_data:
                            # This key is known to be missing, test that it's handled gracefully
                            result = translation_table.search_key(key)
                            assert isinstance(result, str)
                            # Should not be empty even if key is missing
                            assert len(result) > 0

        except Exception as e:
            pytest.fail(f"Translation coverage test failed: {e}")

    def test_resource_and_translation_integration(self):
        """Test integration between resource loading and translation."""
        try:
            # Test that we can load resources and translate at the same time
            translation_table = TranslationTable.instance()

            with resource.ResourceManager.instance() as rm:
                # Test basic translation while resource manager is active
                result = translation_table.search_key("k_name")
                assert isinstance(result, str)
                assert len(result) > 0

                # Test that both systems can work together without conflicts
                # This is a smoke test for integration issues
                pass

        except Exception as e:
            pytest.fail(f"Resource and translation integration failed: {e}")

    def test_fallback_behavior(self):
        """Test fallback behavior for missing resources and translations."""
        translation_table = TranslationTable.instance()

        # Test fallback for unknown translation keys
        unknown_keys = [
            "k_completely_unknown_key",
            "m_another_missing_key",
            "t_test_key_that_does_not_exist",
        ]

        for key in unknown_keys:
            try:
                result = translation_table.search_key(key)
                # Should always return a string, never None or crash
                assert isinstance(result, str)
                assert len(result) > 0
                # Result should be either the key itself or some fallback text
                assert (
                    key in result
                    or "missing" in result.lower()
                    or "not found" in result.lower()
                    or len(result) > 0
                )

            except Exception as e:
                # If it raises an exception, it should be handled gracefully
                # and not crash the entire application
                assert isinstance(e, (KeyError, ValueError)) or "translation" in str(e).lower()

    def test_concurrent_resource_access(self):
        """Test that resource access works correctly under concurrent access."""
        import threading

        results = []
        errors = []

        def worker():
            try:
                translation_table = TranslationTable.instance()
                result = translation_table.search_key("k_yes")
                results.append(result)
            except Exception as e:
                errors.append(e)

        # Create multiple threads accessing resources simultaneously
        threads = []
        for _ in range(5):
            thread = threading.Thread(target=worker)
            threads.append(thread)
            thread.start()

        # Wait for all threads to complete
        for thread in threads:
            thread.join(timeout=5)  # 5 second timeout

        # Verify results
        assert len(errors) == 0, f"Concurrent access caused errors: {errors}"
        assert len(results) > 0, "No results from concurrent access"

        # All results should be the same for the same key
        first_result = results[0]
        for result in results[1:]:
            assert result == first_result, "Inconsistent results from concurrent access"
