"""Unit tests for MLflow tracing configuration helpers."""

from unittest.mock import Mock, patch

import pytest

from template_project.utils.mlflow_utils import (
    DatabricksTracingConfigurationError,
    configure_databricks_tracing,
    resolve_databricks_tracking_configuration,
)


@pytest.mark.unit
class TestConfigureDatabricksTracing:
    """Test suite for configure_databricks_tracing."""

    @patch.dict("os.environ", {}, clear=True)
    def test_configure_databricks_tracing_requires_tracking_uri(self) -> None:
        """Test missing tracking URI fails fast."""
        with pytest.raises(
            DatabricksTracingConfigurationError,
            match="MLFLOW_TRACKING_URI to databricks",
        ):
            configure_databricks_tracing()

    @patch.dict(
        "os.environ",
        {
            "MLFLOW_TRACKING_URI": "file",
            "EXPERIMENT_NAME": "/Users/test/demo",
        },
        clear=True,
    )
    def test_configure_databricks_tracing_rejects_non_databricks_uri(self) -> None:
        """Test non-Databricks tracking URIs are rejected."""
        with pytest.raises(
            DatabricksTracingConfigurationError,
            match="MLFLOW_TRACKING_URI to databricks",
        ):
            configure_databricks_tracing()

    @patch.dict(
        "os.environ",
        {
            "MLFLOW_TRACKING_URI": "databricks",
            "DATABRICKS_CONFIG_PROFILE": "foundry-dev",
        },
        clear=True,
    )
    def test_configure_databricks_tracing_requires_experiment_name(self) -> None:
        """Test missing experiment name fails fast."""
        with pytest.raises(
            DatabricksTracingConfigurationError,
            match="EXPERIMENT_NAME",
        ):
            configure_databricks_tracing()

    @patch.dict(
        "os.environ",
        {
            "MLFLOW_TRACKING_URI": "databricks",
            "EXPERIMENT_NAME": "/Users/test/demo",
            "DATABRICKS_HOST": "https://test.databricks.com",
        },
        clear=True,
    )
    def test_configure_databricks_tracing_rejects_partial_service_principal(
        self,
    ) -> None:
        """Test partial service-principal config fails with guidance."""
        with pytest.raises(
            DatabricksTracingConfigurationError,
            match="Incomplete Databricks service principal",
        ):
            configure_databricks_tracing()

    @patch.dict(
        "os.environ",
        {
            "MLFLOW_TRACKING_URI": "databricks",
            "EXPERIMENT_NAME": "/Users/test/demo",
            "DATABRICKS_CONFIG_PROFILE": "foundry-dev",
        },
        clear=True,
    )
    @patch("template_project.utils.mlflow_utils.mlflow_langchain_autolog")
    @patch("template_project.utils.mlflow_utils.mlflow.set_experiment")
    @patch("template_project.utils.mlflow_utils.mlflow.set_tracking_uri")
    @patch("template_project.utils.mlflow_utils.get_databricks_client")
    def test_configure_databricks_tracing_local_auth_success(
        self,
        mock_get_databricks_client: Mock,
        mock_set_tracking_uri: Mock,
        mock_set_experiment: Mock,
        mock_autolog: Mock,
    ) -> None:
        """Test local CLI/profile auth path configures MLflow tracing."""
        mock_get_databricks_client.return_value = Mock()

        configure_databricks_tracing()

        mock_get_databricks_client.assert_called_once_with(profile_name="foundry-dev")
        mock_set_tracking_uri.assert_called_once_with("databricks://foundry-dev")
        mock_set_experiment.assert_called_once_with("/Users/test/demo")
        mock_autolog.assert_called_once_with(log_traces=True)

    @patch.dict(
        "os.environ",
        {
            "MLFLOW_TRACKING_URI": "databricks://foundry-dev",
            "EXPERIMENT_NAME": "/Users/test/demo",
            "LANGSMITH_TRACING": "true",
            "DATABRICKS_CONFIG_PROFILE": "foundry-dev",
        },
        clear=True,
    )
    @patch("template_project.utils.mlflow_utils.mlflow_langchain_autolog")
    @patch("template_project.utils.mlflow_utils.mlflow.set_experiment")
    @patch("template_project.utils.mlflow_utils.mlflow.set_tracking_uri")
    @patch("template_project.utils.mlflow_utils.get_databricks_client")
    def test_configure_databricks_tracing_allows_optional_langsmith(
        self,
        mock_get_databricks_client: Mock,
        mock_set_tracking_uri: Mock,
        mock_set_experiment: Mock,
        mock_autolog: Mock,
    ) -> None:
        """Test LangSmith can remain enabled alongside required Databricks tracing."""
        mock_get_databricks_client.return_value = Mock()

        configure_databricks_tracing()

        mock_get_databricks_client.assert_called_once_with(profile_name="foundry-dev")
        mock_set_tracking_uri.assert_called_once_with("databricks://foundry-dev")
        mock_set_experiment.assert_called_once_with("/Users/test/demo")
        mock_autolog.assert_called_once_with(log_traces=True)

    @patch.dict(
        "os.environ",
        {
            "MLFLOW_TRACKING_URI": "databricks",
            "EXPERIMENT_NAME": "/Users/test/demo",
            "DATABRICKS_CONFIG_PROFILE": "foundry-dev",
        },
        clear=True,
    )
    @patch(
        "template_project.utils.mlflow_utils.get_databricks_client",
        side_effect=ValueError("Databricks authentication is not configured."),
    )
    def test_configure_databricks_tracing_surfaces_auth_guidance(
        self, _mock_get_databricks_client: Mock
    ) -> None:
        """Test missing Databricks auth returns a clear remediation message."""
        with pytest.raises(
            DatabricksTracingConfigurationError,
            match="Local development must use a named Databricks CLI profile",
        ):
            configure_databricks_tracing()

    @patch.dict(
        "os.environ",
        {
            "MLFLOW_TRACKING_URI": "databricks",
            "EXPERIMENT_NAME": "/Users/test/demo",
            "DATABRICKS_CONFIG_PROFILE": "foundry-dev",
        },
        clear=True,
    )
    @patch("template_project.utils.mlflow_utils.mlflow.set_experiment")
    @patch("template_project.utils.mlflow_utils.get_databricks_client")
    def test_configure_databricks_tracing_wraps_mlflow_failures(
        self,
        mock_get_databricks_client: Mock,
        mock_set_experiment: Mock,
    ) -> None:
        """Test MLflow failures are wrapped with Databricks tracing guidance."""
        mock_get_databricks_client.return_value = Mock()
        mock_set_experiment.side_effect = RuntimeError("auth failed")

        with pytest.raises(
            DatabricksTracingConfigurationError,
            match="Failed to initialize Databricks tracing",
        ):
            configure_databricks_tracing()

    @patch.dict(
        "os.environ",
        {
            "MLFLOW_TRACKING_URI": "databricks://foundry-dev",
        },
        clear=True,
    )
    def test_resolve_databricks_tracking_configuration_uses_uri_profile(self) -> None:
        """Test profile names can be derived from the tracking URI."""
        tracking_uri, profile_name = resolve_databricks_tracking_configuration()

        assert tracking_uri == "databricks://foundry-dev"
        assert profile_name == "foundry-dev"

    @patch.dict("os.environ", {"BUILDING": "true"}, clear=True)
    @patch("template_project.utils.mlflow_utils.mlflow_langchain_autolog")
    @patch("template_project.utils.mlflow_utils.mlflow.set_tracking_uri")
    @patch("template_project.utils.mlflow_utils.get_databricks_client")
    def test_configure_databricks_tracing_skips_during_builds(
        self,
        mock_get_databricks_client: Mock,
        mock_set_tracking_uri: Mock,
        mock_autolog: Mock,
    ) -> None:
        """Test build-time image creation skips runtime tracing bootstrap."""
        configure_databricks_tracing()

        mock_get_databricks_client.assert_not_called()
        mock_set_tracking_uri.assert_not_called()
        mock_autolog.assert_not_called()

    @patch.dict(
        "os.environ",
        {
            "MLFLOW_TRACKING_URI": "databricks://foundry-dev",
            "DATABRICKS_CONFIG_PROFILE": "other-profile",
        },
        clear=True,
    )
    def test_resolve_databricks_tracking_configuration_rejects_mismatch(self) -> None:
        """Test profile mismatches fail fast."""
        with pytest.raises(
            DatabricksTracingConfigurationError,
            match="same named Databricks CLI profile",
        ):
            resolve_databricks_tracking_configuration()
