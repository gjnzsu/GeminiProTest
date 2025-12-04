"""
Example usage of the Jira Backlog Evaluation Service.
"""

import os
from dotenv import load_dotenv
from jira_evaluator import JiraEvaluator
from jira_evaluator.providers import GeminiProvider

# Load environment variables
load_dotenv()


def main():
    """Example usage."""
    
    # Initialize Gemini provider
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY not found in environment variables")
        print("Please set it in your .env file or environment")
        return
    
    provider = GeminiProvider(api_key=api_key)
    evaluator = JiraEvaluator(provider=provider)
    
    # Example backlog item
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
    
    print("Evaluating backlog item...")
    print(f"Title: {backlog_item['title']}\n")
    
    # Evaluate
    result = evaluator.evaluate(backlog_item)
    
    # Display results
    print("=" * 60)
    print("EVALUATION RESULTS")
    print("=" * 60)
    
    print(f"\n✓ Has Business Background: {result.has_business_background}")
    if result.business_background_quality:
        print(f"  Quality: {result.business_background_quality}")
    
    print(f"\n✓ Has Business Value: {result.has_business_value}")
    if result.business_value_quality:
        print(f"  Quality: {result.business_value_quality}")
    
    print(f"\n✓ Has Acceptance Criteria: {result.has_acceptance_criteria}")
    if result.acceptance_criteria_quality:
        print(f"  Quality: {result.acceptance_criteria_quality}")
    
    if result.invest_evaluation:
        print("\n" + "=" * 60)
        print("INVEST PRINCIPLE EVALUATION")
        print("=" * 60)
        
        invest = result.invest_evaluation
        print(f"\n✓ Independent: {invest.independent}")
        if invest.independent_reason:
            print(f"  {invest.independent_reason}")
        
        print(f"\n✓ Negotiable: {invest.negotiable}")
        if invest.negotiable_reason:
            print(f"  {invest.negotiable_reason}")
        
        print(f"\n✓ Valuable: {invest.valuable}")
        if invest.valuable_reason:
            print(f"  {invest.valuable_reason}")
        
        print(f"\n✓ Estimable: {invest.estimable}")
        if invest.estimable_reason:
            print(f"  {invest.estimable_reason}")
        
        print(f"\n✓ Small: {invest.small}")
        if invest.small_reason:
            print(f"  {invest.small_reason}")
        
        print(f"\n✓ Testable: {invest.testable}")
        if invest.testable_reason:
            print(f"  {invest.testable_reason}")
    
    print("\n" + "=" * 60)
    print(f"OVERALL SCORE: {result.overall_score:.2%}")
    print("=" * 60)
    
    if result.recommendations:
        print("\nRECOMMENDATIONS:")
        for i, rec in enumerate(result.recommendations, 1):
            print(f"{i}. {rec}")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()

