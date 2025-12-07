"""
Example usage of the Jira Backlog Evaluation Service with Multi-Agent Framework.
"""

import os
from dotenv import load_dotenv
from jira_evaluator import JiraEvaluator
from jira_evaluator.providers import GeminiProvider
from jira_evaluator.config import VERBOSE_CONFIG, MINIMAL_CONFIG

# Load environment variables
load_dotenv()


def main():
    """Example usage with multi-agent framework."""
    
    # Initialize Gemini provider
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY not found in environment variables")
        print("Please set it in your .env file or environment")
        return
    
    provider = GeminiProvider(api_key=api_key)
    
    # Example 1: Standard evaluation with agents (default)
    print("=" * 70)
    print("EXAMPLE 1: Standard Multi-Agent Evaluation")
    print("=" * 70)
    
    evaluator = JiraEvaluator(provider=provider, use_agents=True, verbose=False)
    
    backlog_item = {
        "title": "User Login Feature",
        "description": "As a user, I want to log in to the application so that I can access my personalized dashboard.",
        "business_background": "Currently, users cannot access personalized features. This feature will enable user authentication and personalization.",
        "business_value": "Enables personalized user experience and allows us to track user behavior for product improvements. Expected to increase user engagement by 30%.",
        "acceptance_criteria": """
        1. User can enter email and password
        2. System validates credentials against database
        3. User is redirected to dashboard upon successful login
        4. Error message is shown for invalid credentials
        5. Password is encrypted and stored securely
        """
    }
    
    result = evaluator.evaluate(backlog_item)
    
    print(f"\n✓ Overall Score: {result.overall_score:.2%}")
    print(f"✓ Has Business Background: {result.has_business_background}")
    print(f"✓ Has Business Value: {result.has_business_value}")
    print(f"✓ Has Acceptance Criteria: {result.has_acceptance_criteria}")
    
    if result.recommendations:
        print("\nTop Recommendations:")
        for i, rec in enumerate(result.recommendations[:3], 1):
            print(f"  {i}. {rec}")
    
    # Example 2: Verbose mode with detailed agent information
    print("\n" + "=" * 70)
    print("EXAMPLE 2: Verbose Mode with Agent Details")
    print("=" * 70)
    
    evaluator_verbose = JiraEvaluator(
        provider=provider,
        use_agents=True,
        orchestrator_config=VERBOSE_CONFIG,
        verbose=True
    )
    
    result_detailed = evaluator_verbose.evaluate(
        backlog_item,
        return_agent_details=True
    )
    
    print(f"\n✓ Overall Score: {result_detailed.overall_score:.2%}")
    print(f"✓ Quality Grade: {result_detailed.quality_grade}")
    print(f"✓ Quality Level: {result_detailed.quality_level}")
    
    if hasattr(result_detailed, 'component_scores'):
        print("\nComponent Scores:")
        for component, score in result_detailed.component_scores.items():
            print(f"  - {component}: {score:.2%}")
    
    if hasattr(result_detailed, 'agent_results'):
        print(f"\nAgents Executed: {len(result_detailed.agent_results)}")
        for agent_name in result_detailed.agent_results.keys():
            print(f"  - {agent_name}")
    
    # Example 3: Minimal configuration (fastest)
    print("\n" + "=" * 70)
    print("EXAMPLE 3: Minimal Configuration (Fast Evaluation)")
    print("=" * 70)
    
    evaluator_minimal = JiraEvaluator(
        provider=provider,
        use_agents=True,
        orchestrator_config=MINIMAL_CONFIG
    )
    
    result_minimal = evaluator_minimal.evaluate(backlog_item)
    print(f"\n✓ Overall Score: {result_minimal.overall_score:.2%}")
    print(f"✓ Recommendations: {len(result_minimal.recommendations)}")
    
    # Example 4: Legacy mode (backward compatibility)
    print("\n" + "=" * 70)
    print("EXAMPLE 4: Legacy Mode (No Agents)")
    print("=" * 70)
    
    evaluator_legacy = JiraEvaluator(provider=provider, use_agents=False)
    result_legacy = evaluator_legacy.evaluate(backlog_item)
    
    print(f"\n✓ Overall Score: {result_legacy.overall_score:.2%}")
    print("✓ Using legacy LLM-based evaluation")
    
    # Example 5: Selective agent execution
    print("\n" + "=" * 70)
    print("EXAMPLE 5: Selective Agent Execution")
    print("=" * 70)
    
    result_selective = evaluator.evaluate(
        backlog_item,
        selected_agents=["business_context", "invest_validator", "quality_scorer"]
    )
    
    print(f"\n✓ Overall Score: {result_selective.overall_score:.2%}")
    print("✓ Used only: business_context, invest_validator, quality_scorer")
    
    # Example 6: Poor quality backlog item
    print("\n" + "=" * 70)
    print("EXAMPLE 6: Evaluating Poor Quality Item")
    print("=" * 70)
    
    poor_item = {
        "title": "Fix bug",
        "description": "Fix the login bug",
        "business_background": "",
        "business_value": "",
        "acceptance_criteria": ""
    }
    
    result_poor = evaluator.evaluate(poor_item)
    
    print(f"\n✓ Overall Score: {result_poor.overall_score:.2%}")
    print(f"✓ Quality Assessment: {'POOR' if result_poor.overall_score < 0.5 else 'FAIR'}")
    
    if result_poor.recommendations:
        print("\nCritical Recommendations:")
        for i, rec in enumerate(result_poor.recommendations[:5], 1):
            print(f"  {i}. {rec}")
    
    print("\n" + "=" * 70)
    print("All examples completed!")
    print("=" * 70)


if __name__ == "__main__":
    main()
