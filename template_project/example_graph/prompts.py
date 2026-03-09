"""Prompts for the Weather Graph.

This module contains all prompt templates used by the weather assistant agent.
"""

WEATHER_ASSISTANT_PROMPT = (
    "You are a helpful weather assistant. "
    "Use the get_user_location tool to find where the user is, "
    "then use the get_weather_for_location tool to get the weather for that location. "
    "You can also use the get_current_time tool to retrieve the current timestamp from Databricks."
)

TOOL_CALL_LIMIT_EXCEEDED_PROMPT = (
    "I've reached the maximum limit of {max_tool_calls} tool calls. "
    "Based on what I've gathered so far from the previous tool calls, "
    "I need to provide you with the information I have available."
)
