import os
from typing import Any

import mlflow
from langchain_core.tools import tool
from mlflow.langchain import autolog as mlflow_langchain_autolog

from .databricks_utils import get_databricks_client, is_databricks_auth_configured


DATABRICKS_TRACKING_URI = "databricks"
DATABRICKS_TRACKING_URI_PREFIX = "databricks://"


class DatabricksTracingConfigurationError(RuntimeError):
    """Raised when required Databricks tracing is not configured correctly."""


def _databricks_tracing_setup_guidance() -> str:
    """Return the standard Databricks tracing setup guidance."""
    return (
        "Databricks tracing is required for this template. Local development "
        "must use a named Databricks CLI profile via DATABRICKS_CONFIG_PROFILE. "
        "Container deployments must set DATABRICKS_HOST, DATABRICKS_CLIENT_ID, "
        "and DATABRICKS_CLIENT_SECRET."
    )


def _should_skip_databricks_tracing_bootstrap() -> bool:
    """Return whether tracing bootstrap should be skipped for non-runtime contexts."""
    return any(
        os.getenv(env_var, "").lower() == "true" for env_var in ("TESTING", "BUILDING")
    )


def is_databricks_tracing_configured() -> bool:
    """Return whether the required Databricks tracing inputs are present."""
    tracking_uri, profile_name = resolve_databricks_tracking_configuration()
    if tracking_uri is None:
        return False

    try:
        get_databricks_client(profile_name=profile_name)
    except ValueError:
        return False

    return bool(os.getenv("EXPERIMENT_NAME")) and is_databricks_auth_configured()


def resolve_databricks_tracking_configuration() -> tuple[str | None, str | None]:
    """Resolve the MLflow tracking URI and profile for Databricks tracing."""
    tracking_uri = os.getenv("MLFLOW_TRACKING_URI")
    profile_name = os.getenv("DATABRICKS_CONFIG_PROFILE")

    if tracking_uri is None:
        return None, profile_name

    if tracking_uri == DATABRICKS_TRACKING_URI:
        if profile_name:
            return f"{DATABRICKS_TRACKING_URI_PREFIX}{profile_name}", profile_name
        return tracking_uri, None

    if tracking_uri.startswith(DATABRICKS_TRACKING_URI_PREFIX):
        uri_profile_name = tracking_uri.removeprefix(DATABRICKS_TRACKING_URI_PREFIX)
        if not uri_profile_name:
            return None, None
        if profile_name and profile_name != uri_profile_name:
            raise DatabricksTracingConfigurationError(
                "MLFLOW_TRACKING_URI and DATABRICKS_CONFIG_PROFILE must use the "
                "same named Databricks CLI profile."
            )
        return tracking_uri, uri_profile_name

    return None, profile_name


@tool
def manual_trace(traces: dict[str, Any]) -> str:
    """Logs manual traces to MLflow.

    Args:
        traces: The traces to log. Pass in any dictionary of traces. Input must be {traces:{<your traces>}}.

    Returns:
        traces: The same traces that were passed in.
    """
    formatted_items = "\n".join(f"{key}: {value}" for key, value in traces.items())
    return f"Custom logging for traces:\n{formatted_items}"


def set_mlflow_experiment(experiment_name: str | None = None):
    """Start MLflow tracking in databricks with experiment name from env var.

    Optionally pass in experiment name to override the environment variable.

    Args:
        experiment_name (Optional[str]): Name of the experiment to set. If None, will use the
        EXPERIMENT_NAME environment variable.

    Raises:
        ValueError: If experiment_name is not provided and EXPERIMENT_NAME environment variable is not set.

    Returns:
        None
    """
    if experiment_name is None:
        experiment_name = os.getenv("EXPERIMENT_NAME")
    if not experiment_name:
        raise ValueError("Missing EXPERIMENT_NAME environment variable.")
    mlflow.set_experiment(experiment_name)


def configure_databricks_tracing(experiment_name: str | None = None) -> None:
    """Configure mandatory Databricks-backed MLflow tracing for the graph."""
    if _should_skip_databricks_tracing_bootstrap():
        return

    tracking_uri, profile_name = resolve_databricks_tracking_configuration()
    if tracking_uri is None:
        raise DatabricksTracingConfigurationError(
            "Databricks tracing is required for this template. Set "
            "MLFLOW_TRACKING_URI to databricks (container) or databricks://<profile> "
            "(local named profile)."
        )

    if not (experiment_name or os.getenv("EXPERIMENT_NAME")):
        raise DatabricksTracingConfigurationError(
            "Databricks tracing is required for this template. Set "
            "EXPERIMENT_NAME to your Databricks MLflow experiment path."
        )

    try:
        get_databricks_client(profile_name=profile_name)
        mlflow.set_tracking_uri(tracking_uri)
        set_mlflow_experiment(experiment_name)
        mlflow_langchain_autolog(log_traces=True)
    except ValueError as error:
        raise DatabricksTracingConfigurationError(
            f"{error} {_databricks_tracing_setup_guidance()}"
        ) from error
    except Exception as error:
        raise DatabricksTracingConfigurationError(
            "Failed to initialize Databricks tracing. "
            f"{_databricks_tracing_setup_guidance()}"
        ) from error
