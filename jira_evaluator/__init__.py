"""
Jira Backlog Evaluation Service

A service for evaluating Jira backlog items using LLM models.
"""

from jira_evaluator.evaluator import JiraEvaluator
from jira_evaluator.models import BacklogItem, EvaluationResult
from jira_evaluator.jira_client import JiraClient

__version__ = "0.1.0"
__all__ = ["JiraEvaluator", "BacklogItem", "EvaluationResult", "JiraClient"]

