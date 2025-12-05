"""
Test script to verify Jira connection and configuration.
"""

import os
from dotenv import load_dotenv
from jira_evaluator import JiraClient

# Load environment variables
load_dotenv()


def test_jira_connection():
    """Test Jira connection and configuration."""
    
    print("=" * 70)
    print("Jira Connection Test")
    print("=" * 70)
    
    # Check environment variables
    print("\n📋 Checking environment variables...")
    server = os.getenv("JIRA_SERVER")
    email = os.getenv("JIRA_EMAIL")
    api_token = os.getenv("JIRA_API_TOKEN")
    project_key = os.getenv("JIRA_PROJECT_KEY")
    
    print(f"  JIRA_SERVER: {'✓ Set' if server else '✗ Missing'}")
    if server:
        print(f"    Value: {server}")
    
    print(f"  JIRA_EMAIL: {'✓ Set' if email else '✗ Missing'}")
    if email:
        print(f"    Value: {email}")
    
    print(f"  JIRA_API_TOKEN: {'✓ Set' if api_token else '✗ Missing'}")
    if api_token:
        print(f"    Value: {'*' * min(len(api_token), 20)}...")
    
    print(f"  JIRA_PROJECT_KEY: {'✓ Set' if project_key else '✗ Missing'}")
    if project_key:
        print(f"    Value: {project_key}")
    
    if not all([server, email, api_token]):
        print("\n❌ Missing required environment variables!")
        print("Please set JIRA_SERVER, JIRA_EMAIL, and JIRA_API_TOKEN in your .env file")
        return False
    
    # Test connection
    print("\n🔌 Testing Jira connection...")
    try:
        jira_client = JiraClient()
        
        if jira_client.test_connection():
            print("✓ Successfully connected to Jira!")
            
            # Try to get project info
            if project_key:
                print(f"\n📁 Testing project access: {project_key}")
                try:
                    project = jira_client.jira.project(project_key)
                    print(f"✓ Project found: {project.name}")
                    print(f"  Key: {project.key}")
                    print(f"  ID: {project.id}")
                except Exception as e:
                    print(f"⚠️  Could not access project: {e}")
                
                # Try a simple query
                print(f"\n🔍 Testing query for project {project_key}...")
                try:
                    # Simple query - just get any issues
                    simple_query = f"project = {project_key}"
                    issues = jira_client.jira.search_issues(simple_query, maxResults=5)
                    print(f"✓ Found {len(issues)} issue(s) in project")
                    
                    if len(issues) > 0:
                        print("\n📋 Sample issues:")
                        for issue in issues[:3]:
                            print(f"  - {issue.key}: {issue.fields.summary} ({issue.fields.status.name})")
                    else:
                        print("⚠️  No issues found in project")
                        print("   This might be normal if the project is empty")
                except Exception as e:
                    print(f"❌ Query failed: {e}")
            
            return True
        else:
            print("❌ Connection test failed")
            return False
            
    except ValueError as e:
        print(f"❌ Error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_jira_connection()
    print("\n" + "=" * 70)
    if success:
        print("✓ All tests passed!")
    else:
        print("✗ Some tests failed. Please check your configuration.")
    print("=" * 70)

