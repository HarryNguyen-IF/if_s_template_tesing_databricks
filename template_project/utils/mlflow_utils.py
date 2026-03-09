import os
from typing import Any

import mlflow
from langchain_core.tools import tool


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
