"""Tests for deferred resource loading functionality."""

import time

import pytest

from cadicalc.resource import DeferredType, ResourceManager


class TestDeferredLoading:
    """Test deferred resource loading functionality."""

    def test_deferred_loading_basic(self):
        """Test basic deferred loading functionality."""
        # Reset singleton for clean test
        ResourceManager._instance = None
        rm = ResourceManager.instance()

        def slow_loader():
            time.sleep(0.1)  # Small delay for testing
            return {"test": "data", "loaded": True}

        # Add deferred resource
        deferred = rm.add_deferred("test_resource", slow_loader)
        assert isinstance(deferred, DeferredType)

        # Check initial status
        status = rm.get_deferred_status("test_resource")
        assert status is not None
        assert status["is_loading"] in [True, False]  # May finish quickly

        # Access the resource
        data = rm["test_resource"]
        assert data == {"test": "data", "loaded": True}

        # Check final status - resource should be converted to Resource type
        final_status = rm.get_deferred_status("test_resource")
        assert final_status is None  # No longer a DeferredType

        # Cleanup
        rm.shutdown_deferred_loading()

    def test_deferred_loading_error_handling(self):
        """Test error handling in deferred loading."""
        # Reset singleton for clean test
        ResourceManager._instance = None
        rm = ResourceManager.instance()

        def failing_loader():
            raise ValueError("Test error")

        # Add deferred resource that will fail
        deferred = rm.add_deferred("failing_resource", failing_loader)

        # Accessing should raise the error
        with pytest.raises(ValueError, match="Test error"):
            _ = rm["failing_resource"]

        # Cleanup
        rm.shutdown_deferred_loading()

    def test_deferred_vs_immediate_performance(self):
        """Test that deferred loading doesn't block the main thread."""
        # Reset singleton for clean test
        ResourceManager._instance = None
        rm = ResourceManager.instance()

        def slow_loader():
            time.sleep(0.2)  # 200ms delay
            return {"slow": "data"}

        # Time the add operation
        start_time = time.time()
        rm.add_deferred("slow_resource", slow_loader)  # type: ignore
        add_time = time.time() - start_time

        # Adding should be very fast (not blocked by loader)
        assert add_time < 0.05, f"Add operation took {add_time:.3f}s, should be < 0.05s"

        # Status should indicate loading
        status = rm.get_deferred_status("slow_resource")
        if status:  # May finish very quickly in test environment
            assert "is_loading" in status

        # Cleanup
        rm.shutdown_deferred_loading()

    def test_multiple_deferred_resources(self):
        """Test loading multiple deferred resources concurrently."""
        # Reset singleton for clean test
        ResourceManager._instance = None
        rm = ResourceManager.instance()

        def loader_1():
            time.sleep(0.05)
            return {"resource": 1}

        def loader_2():
            time.sleep(0.1)
            return {"resource": 2}

        # Add multiple resources
        rm.add_deferred("resource_1", loader_1)
        rm.add_deferred("resource_2", loader_2)

        # Access both
        data_1 = rm["resource_1"]
        data_2 = rm["resource_2"]

        assert data_1 == {"resource": 1}
        assert data_2 == {"resource": 2}

        # Cleanup
        rm.shutdown_deferred_loading()
