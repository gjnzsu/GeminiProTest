"""
Quick test script to test JQL queries.
"""

import os
import sys
from dotenv import load_dotenv
from jira_evaluator import JiraClient

load_dotenv()

def test_jql():
    """Test JQL query."""
    project_key = sys.argv[1] if len(sys.argv) > 1 else os.getenv("JIRA_PROJECT_KEY", "PROJ")
    
    print(f"Testing JQL query for project: {project_key}")
    print("=" * 70)
    
    try:
        jira_client = JiraClient()
        
        # Test 1: Simple project query
        print("\n1. Testing simple project query...")
        query1 = f"project = {project_key}"
        print(f"   JQL: {query1}")
        items1 = jira_client.get_backlog_items(jql=query1, max_results=5)
        print(f"   ✓ Found {len(items1)} issues")
        
        # Test 2: Project with status filter
        print("\n2. Testing project with status filter...")
        query2 = f"project = {project_key} AND status != Done"
        print(f"   JQL: {query2}")
        items2 = jira_client.get_backlog_items(jql=query2, max_results=5)
        print(f"   ✓ Found {len(items2)} issues")
        
        # Test 3: Show issue types found
        print("\n3. Checking issue types in project...")
        query3 = f"project = {project_key}"
        issues = jira_client.jira.search_issues(query3, maxResults=20)
        issue_types = {}
        for issue in issues:
            issue_type = issue.fields.issuetype.name
            issue_types[issue_type] = issue_types.get(issue_type, 0) + 1
        
        print("   Issue types found:")
        for itype, count in issue_types.items():
            print(f"     - {itype}: {count}")
        
        if len(items2) > 0:
            print("\n✓ Success! You can use this JQL query:")
            print(f"   project = {project_key} AND status != Done")
        else:
            print("\n⚠️  No issues found with status filter.")
            print("   Try without status filter or check if all issues are Done")
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_jql()

