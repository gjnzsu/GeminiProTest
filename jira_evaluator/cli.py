"""
Command-line interface for Jira Backlog Evaluator.
"""

import json
import sys
import os
from typing import Optional
from dotenv import load_dotenv
from jira_evaluator import JiraEvaluator, JiraClient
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
        default=None,
        help="Gemini model to use (default: from env or gemini-1.5-flash)"
    )
    parser.add_argument(
        "--jira-issue",
        help="Fetch backlog item from Jira by issue key (e.g., PROJ-123)"
    )
    parser.add_argument(
        "--jira-project",
        help="Fetch backlog items from Jira project (overrides JIRA_PROJECT_KEY)"
    )
    parser.add_argument(
        "--jira-jql",
        help="Custom JQL query to fetch issues from Jira"
    )
    parser.add_argument(
        "--jira-max-results",
        type=int,
        default=10,
        help="Maximum number of issues to fetch from Jira (default: 10)"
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
        timeout = float(os.getenv("GEMINI_TIMEOUT", "120"))
        provider = GeminiProvider(api_key=api_key, model_name=args.model, timeout=timeout)
        evaluator = JiraEvaluator(provider=provider)
    except Exception as e:
        print(f"Error initializing provider: {e}")
        sys.exit(1)
    
    # Get backlog item data
    backlog_items_data = []
    
    if args.jira_issue:
        # Fetch single issue from Jira
        try:
            print(f"Fetching issue {args.jira_issue} from Jira...")
            jira_client = JiraClient(project_key=args.jira_project)
            backlog_item = jira_client.get_backlog_item_by_key(args.jira_issue)
            backlog_items_data = [backlog_item.model_dump()]
            print(f"✓ Fetched: {backlog_item.title}\n")
        except Exception as e:
            print(f"Error fetching from Jira: {e}")
            sys.exit(1)
    
    elif args.jira_project or args.jira_jql:
        # Fetch multiple issues from Jira
        try:
            print("🔌 Connecting to Jira...")
            jira_client = JiraClient(project_key=args.jira_project)
            
            # Test connection
            if jira_client.test_connection():
                print("✓ Successfully connected to Jira")
            else:
                print("⚠️  Warning: Could not verify Jira connection")
            
            print("Fetching backlog items from Jira...")
            if args.jira_jql:
                print(f"Using custom JQL: {args.jira_jql}")
                backlog_items = jira_client.get_backlog_items(
                    jql=args.jira_jql,
                    max_results=args.jira_max_results
                )
            else:
                backlog_items = jira_client.get_backlog_items(
                    project_key=args.jira_project,
                    max_results=args.jira_max_results
                )
            
            if len(backlog_items) == 0:
                print("⚠️  No backlog items found. Possible reasons:")
                print("   - No issues match the query criteria")
                print("   - All issues are already 'Done'")
                print("   - Issue type might be different (try --jira-jql with custom query)")
                print("   - Project key might be incorrect")
                sys.exit(1)
            
            backlog_items_data = [item.model_dump() for item in backlog_items]
            print(f"✓ Fetched {len(backlog_items_data)} backlog item(s)\n")
        except ValueError as e:
            print(f"❌ Error: {e}")
            print("\nTroubleshooting:")
            print("1. Check your .env file has correct JIRA_SERVER, JIRA_EMAIL, JIRA_API_TOKEN")
            print("2. Verify the project key is correct (e.g., PROJ, DEV)")
            print("3. Try fetching a specific issue: --jira-issue PROJ-123")
            print("4. Try a custom JQL query: --jira-jql 'project = PROJ'")
            sys.exit(1)
        except Exception as e:
            print(f"❌ Unexpected error fetching from Jira: {e}")
            import traceback
            traceback.print_exc()
            sys.exit(1)
    
    elif args.interactive:
        # Interactive input
        print("Enter backlog item data:")
        title = input("Title: ")
        description = input("Description (optional): ") or None
        business_background = input("Business Background (optional): ") or None
        business_value = input("Business Value (optional): ") or None
        acceptance_criteria = input("Acceptance Criteria (optional): ") or None
        
        backlog_items_data = [{
            "title": title,
            "description": description,
            "business_background": business_background,
            "business_value": business_value,
            "acceptance_criteria": acceptance_criteria,
        }]
    
    elif args.input:
        # Load from JSON file
        try:
            backlog_data = load_backlog_from_file(args.input)
            # Support both single item and list of items
            if isinstance(backlog_data, list):
                backlog_items_data = backlog_data
            else:
                backlog_items_data = [backlog_data]
        except Exception as e:
            print(f"Error loading file: {e}")
            sys.exit(1)
    
    else:
        parser.print_help()
        sys.exit(1)
    
    # Evaluate all backlog items
    try:
        results = []
        for i, backlog_data in enumerate(backlog_items_data, 1):
            if len(backlog_items_data) > 1:
                print(f"\n{'='*70}")
                print(f"Evaluating item {i}/{len(backlog_items_data)}")
                print(f"{'='*70}")
            
            print("Evaluating backlog item...")
            result = evaluator.evaluate(backlog_data)
            results.append(result)
            
            # Print results
            print_evaluation_result(result)
            
            # Save individual result if output specified and single item
            if args.output and len(backlog_items_data) == 1:
                with open(args.output, 'w', encoding='utf-8') as f:
                    json.dump(result.model_dump(), f, indent=2, default=str)
                print(f"\nResults saved to {args.output}")
        
        # Save all results if multiple items
        if args.output and len(backlog_items_data) > 1:
            with open(args.output, 'w', encoding='utf-8') as f:
                json.dump([r.model_dump() for r in results], f, indent=2, default=str)
            print(f"\nAll results saved to {args.output}")
    
    except Exception as e:
        print(f"Error during evaluation: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

