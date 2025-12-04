"""
Command-line interface for Jira Backlog Evaluator.
"""

import json
import sys
import os
from typing import Optional
from dotenv import load_dotenv
from jira_evaluator import JiraEvaluator
from jira_evaluator.providers import GeminiProvider


def load_backlog_from_file(file_path: str) -> dict:
    """Load backlog item from JSON file."""
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def print_evaluation_result(result):
    """Print evaluation result in a formatted way."""
    print("\n" + "=" * 70)
    print("EVALUATION RESULTS")
    print("=" * 70)
    
    print(f"\n📋 Title: {result.backlog_item.title}")
    
    print("\n" + "-" * 70)
    print("COMPLETENESS CHECK")
    print("-" * 70)
    
    status_bg = "✓" if result.has_business_background else "✗"
    print(f"\n{status_bg} Business Background: {'Present' if result.has_business_background else 'Missing'}")
    if result.business_background_quality:
        print(f"   Quality: {result.business_background_quality}")
    
    status_bv = "✓" if result.has_business_value else "✗"
    print(f"\n{status_bv} Business Value: {'Present' if result.has_business_value else 'Missing'}")
    if result.business_value_quality:
        print(f"   Quality: {result.business_value_quality}")
    
    status_ac = "✓" if result.has_acceptance_criteria else "✗"
    print(f"\n{status_ac} Acceptance Criteria: {'Present' if result.has_acceptance_criteria else 'Missing'}")
    if result.acceptance_criteria_quality:
        print(f"   Quality: {result.acceptance_criteria_quality}")
    
    if result.invest_evaluation:
        print("\n" + "-" * 70)
        print("INVEST PRINCIPLE EVALUATION")
        print("-" * 70)
        
        invest = result.invest_evaluation
        invest_items = [
            ("Independent", invest.independent, invest.independent_reason),
            ("Negotiable", invest.negotiable, invest.negotiable_reason),
            ("Valuable", invest.valuable, invest.valuable_reason),
            ("Estimable", invest.estimable, invest.estimable_reason),
            ("Small", invest.small, invest.small_reason),
            ("Testable", invest.testable, invest.testable_reason),
        ]
        
        for name, status, reason in invest_items:
            icon = "✓" if status else "✗"
            print(f"\n{icon} {name}: {'Yes' if status else 'No'}")
            if reason:
                print(f"   {reason}")
    
    print("\n" + "-" * 70)
    print(f"OVERALL SCORE: {result.overall_score:.1%}")
    print("-" * 70)
    
    if result.recommendations:
        print("\n💡 RECOMMENDATIONS:")
        for i, rec in enumerate(result.recommendations, 1):
            print(f"   {i}. {rec}")
    
    print("\n" + "=" * 70)


def main():
    """Main CLI entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Evaluate Jira backlog items using LLM models"
    )
    parser.add_argument(
        "input",
        nargs="?",
        help="JSON file containing backlog item data (or use --interactive)"
    )
    parser.add_argument(
        "--interactive",
        "-i",
        action="store_true",
        help="Enter backlog item data interactively"
    )
    parser.add_argument(
        "--api-key",
        help="Gemini API key (overrides environment variable)"
    )
    parser.add_argument(
        "--output",
        "-o",
        help="Output file for JSON results (optional)"
    )
    parser.add_argument(
        "--model",
        default="gemini-pro",
        help="Gemini model to use (default: gemini-pro)"
    )
    
    args = parser.parse_args()
    
    # Load environment variables
    load_dotenv()
    
    # Get API key
    api_key = args.api_key or os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Error: Gemini API key is required.")
        print("Set GEMINI_API_KEY environment variable or use --api-key option")
        sys.exit(1)
    
    # Initialize provider and evaluator
    try:
        provider = GeminiProvider(api_key=api_key, model_name=args.model)
        evaluator = JiraEvaluator(provider=provider)
    except Exception as e:
        print(f"Error initializing provider: {e}")
        sys.exit(1)
    
    # Get backlog item data
    if args.interactive:
        print("Enter backlog item data:")
        title = input("Title: ")
        description = input("Description (optional): ") or None
        business_background = input("Business Background (optional): ") or None
        business_value = input("Business Value (optional): ") or None
        acceptance_criteria = input("Acceptance Criteria (optional): ") or None
        
        backlog_data = {
            "title": title,
            "description": description,
            "business_background": business_background,
            "business_value": business_value,
            "acceptance_criteria": acceptance_criteria,
        }
    elif args.input:
        try:
            backlog_data = load_backlog_from_file(args.input)
        except Exception as e:
            print(f"Error loading file: {e}")
            sys.exit(1)
    else:
        parser.print_help()
        sys.exit(1)
    
    # Evaluate
    try:
        print("Evaluating backlog item...")
        result = evaluator.evaluate(backlog_data)
        
        # Print results
        print_evaluation_result(result)
        
        # Save to file if requested
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                json.dump(result.model_dump(), f, indent=2, default=str)
            print(f"\nResults saved to {args.output}")
    
    except Exception as e:
        print(f"Error during evaluation: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

