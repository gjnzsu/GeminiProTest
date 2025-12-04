"""
Simple test script to verify the evaluator works.
"""

import sys
import os

# Add the current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from jira_evaluator import JiraEvaluator, BacklogItem
from jira_evaluator.providers import GeminiProvider


def test_without_api_key():
    """Test that the provider raises error without API key."""
    try:
        provider = GeminiProvider(api_key=None)
        print("ERROR: Should have raised ValueError for missing API key")
        return False
    except ValueError as e:
        print(f"✓ Correctly raised ValueError: {e}")
        return True


def test_backlog_item_model():
    """Test that BacklogItem model works correctly."""
    try:
        item = BacklogItem(
            title="Test Story",
            description="Test description",
            acceptance_criteria="Test criteria"
        )
        print(f"✓ BacklogItem created successfully: {item.title}")
        return True
    except Exception as e:
        print(f"ERROR: Failed to create BacklogItem: {e}")
        return False


if __name__ == "__main__":
    print("Running basic tests...\n")
    
    test1 = test_without_api_key()
    test2 = test_backlog_item_model()
    
    print(f"\nTests passed: {test1 and test2}")
    print("\nNote: Full evaluation test requires GEMINI_API_KEY to be set.")

