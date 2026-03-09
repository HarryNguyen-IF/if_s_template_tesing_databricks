"""Custom exception classes for the template project.

This module defines custom exceptions used throughout the application,
particularly for retry policies and error handling in LangGraph nodes.
"""


class EmptyResponseError(Exception):
    """Exception raised when a model returns an empty response.

    This is used in retry policies to handle cases where the LLM
    returns no content or tool calls when a response is expected.
    """

    pass


class PydanticValidationError(Exception):
    """Exception raised when Pydantic validation fails.

    This is used in retry policies to handle cases where the model's
    structured output doesn't match the expected schema.
    """

    pass
