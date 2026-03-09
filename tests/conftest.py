"""Root test configuration for template_project test suite.

This module provides session-level setup and environment configuration for all tests.
"""

import os
import pathlib
import sys

from dotenv import load_dotenv


# Load environment variables from .env file
# Use absolute path to ensure .env is found regardless of working directory
env_path = pathlib.Path(__file__).parent.parent / ".env"
load_dotenv(env_path)

# Set Azure OpenAI environment variables with fallback to fake values
# This ensures tests can run even without a .env file
os.environ["AZURE_OPENAI_API_KEY"] = os.getenv(
    "AZURE_OPENAI_API_KEY", "fake-azure-openai-key"
)
os.environ["AZURE_OPENAI_ENDPOINT"] = os.getenv(
    "AZURE_OPENAI_ENDPOINT", "https://fake.openai.azure.com/"
)
# Set EASTUS2 region credentials with fallbacks
os.environ["AZURE_OPENAI_EASTUS2_KEY"] = os.getenv(
    "AZURE_OPENAI_EASTUS2_KEY", "fake-azure-openai-eastus2-key"
)
os.environ["AZURE_OPENAI_EASTUS2_ENDPOINT"] = os.getenv(
    "AZURE_OPENAI_EASTUS2_ENDPOINT", "https://fake-eastus2.openai.azure.com/"
)

# CRITICAL: Only set TESTING=true for unit tests, not integration or e2e tests
# This allows unit tests to use fake credentials while integration/e2e use real ones
if any("unit_tests" in arg for arg in sys.argv):
    os.environ["TESTING"] = "true"
