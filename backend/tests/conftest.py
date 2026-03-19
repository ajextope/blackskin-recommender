"""Pytest configuration and shared fixtures."""
import pytest
import os
import sys

# Make sure backend app is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


@pytest.fixture(scope="session")
def project_root():
    return os.path.dirname(os.path.dirname(__file__))
