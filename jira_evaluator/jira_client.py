"""
Jira API client for fetching backlog items.
"""

import os
from typing import List, Dict, Any, Optional
from jira import JIRA
from jira.exceptions import JIRAError
from jira_evaluator.models import BacklogItem


class JiraClient:
    """Client for interacting with Jira API."""
    
    def __init__(
        self,
        server: Optional[str] = None,
        email: Optional[str] = None,
        api_token: Optional[str] = None,
        project_key: Optional[str] = None
    ):
        """
        Initialize Jira client.
        
        Args:
            server: Jira server URL (e.g., https://yourcompany.atlassian.net)
            email: Jira user email
            api_token: Jira API token
            project_key: Jira project key (e.g., PROJ)
        """
        self.server = server or os.getenv("JIRA_SERVER")
        self.email = email or os.getenv("JIRA_EMAIL")
        self.api_token = api_token or os.getenv("JIRA_API_TOKEN")
        self.project_key = project_key or os.getenv("JIRA_PROJECT_KEY")
        
        if not all([self.server, self.email, self.api_token]):
            raise ValueError(
                "Jira credentials are required. "
                "Set JIRA_SERVER, JIRA_EMAIL, and JIRA_API_TOKEN environment variables "
                "or pass them as parameters."
            )
        
        # Initialize Jira connection
        try:
            self.jira = JIRA(
                server=self.server,
                basic_auth=(self.email, self.api_token)
            )
        except JIRAError as e:
            raise ValueError(f"Failed to connect to Jira: {e}")
    
    def get_backlog_items(
        self,
        project_key: Optional[str] = None,
        jql: Optional[str] = None,
        max_results: int = 50
    ) -> List[BacklogItem]:
        """
        Fetch backlog items from Jira.
        
        Args:
            project_key: Project key to filter by (overrides instance default)
            jql: Custom JQL query (overrides project_key)
            max_results: Maximum number of results to return
            
        Returns:
            List of BacklogItem objects
        """
        project = project_key or self.project_key
        
        if not project and not jql:
            raise ValueError("Either project_key or jql must be provided")
        
        # Build JQL query
        if jql:
            query = jql
        else:
            # Default query: get user stories/stories from backlog (more flexible)
            # Try multiple issue type names as different Jira instances use different names
            query = f'project = {project} AND (type = "User Story" OR type = "Story") AND status != Done ORDER BY created DESC'
        
        print(f"🔍 JQL Query: {query}")
        
        try:
            issues = self.jira.search_issues(query, maxResults=max_results)
            print(f"📊 Found {len(issues)} issue(s)")
            
            # If no issues found with User Story/Story, try a broader query
            if len(issues) == 0:
                print("⚠️  No User Stories found. Trying broader query (all issue types)...")
                broader_query = f'project = {project} AND status != Done ORDER BY created DESC'
                print(f"🔍 Broader JQL Query: {broader_query}")
                issues = self.jira.search_issues(broader_query, maxResults=max_results)
                print(f"📊 Found {len(issues)} issue(s) with broader query")
                
        except JIRAError as e:
            error_msg = str(e)
            print(f"❌ Jira API Error: {error_msg}")
            print(f"   Query used: {query}")
            raise ValueError(f"Failed to fetch issues from Jira: {error_msg}")
        
        backlog_items = []
        for issue in issues:
            backlog_item = self._issue_to_backlog_item(issue)
            backlog_items.append(backlog_item)
        
        return backlog_items
    
    def get_backlog_item_by_key(self, issue_key: str) -> BacklogItem:
        """
        Fetch a single backlog item by issue key.
        
        Args:
            issue_key: Jira issue key (e.g., PROJ-123)
            
        Returns:
            BacklogItem object
        """
        try:
            issue = self.jira.issue(issue_key)
            return self._issue_to_backlog_item(issue)
        except JIRAError as e:
            raise ValueError(f"Failed to fetch issue {issue_key}: {e}")
    
    def _issue_to_backlog_item(self, issue) -> BacklogItem:
        """
        Convert Jira issue to BacklogItem model.
        
        Args:
            issue: Jira issue object
            
        Returns:
            BacklogItem object
        """
        # Extract fields - common Jira field names
        title = issue.fields.summary
        description = getattr(issue.fields, 'description', None)
        
        # Try to find custom fields for business value, background, acceptance criteria
        # These might be custom fields in your Jira instance
        business_value = None
        business_background = None
        acceptance_criteria = None
        
        # Common custom field names (adjust based on your Jira setup)
        # You may need to check your Jira instance for actual field names
        if hasattr(issue.fields, 'customfield_10026'):  # Example: Business Value
            business_value = issue.fields.customfield_10026
        elif hasattr(issue.fields, 'customfield_10027'):  # Alternative field
            business_value = issue.fields.customfield_10027
        
        if hasattr(issue.fields, 'customfield_10028'):  # Example: Business Background
            business_background = issue.fields.customfield_10028
        
        # Acceptance criteria might be in description or a custom field
        if hasattr(issue.fields, 'customfield_10029'):  # Example: Acceptance Criteria
            acceptance_criteria = issue.fields.customfield_10029
        
        # If acceptance criteria is not in a custom field, try to extract from description
        # This is a simple heuristic - you may need to adjust based on your format
        if not acceptance_criteria and description:
            # Look for common patterns like "Acceptance Criteria:" or "AC:"
            desc_lower = description.lower()
            if 'acceptance criteria' in desc_lower or 'ac:' in desc_lower:
                # Try to extract the acceptance criteria section
                lines = description.split('\n')
                ac_lines = []
                in_ac_section = False
                for line in lines:
                    if 'acceptance criteria' in line.lower() or 'ac:' in line.lower():
                        in_ac_section = True
                        # Include the header line
                        ac_lines.append(line)
                    elif in_ac_section:
                        if line.strip() and not line.strip().startswith('#'):
                            ac_lines.append(line)
                        elif line.strip() == '':
                            continue
                        else:
                            break
                if ac_lines:
                    acceptance_criteria = '\n'.join(ac_lines)
        
        # Additional fields
        priority_name = None
        if hasattr(issue.fields, 'priority') and issue.fields.priority:
            priority_name = issue.fields.priority.name
        
        additional_fields = {
            'issue_key': issue.key,
            'issue_id': issue.id,
            'status': issue.fields.status.name,
            'priority': priority_name,
            'issue_type': issue.fields.issuetype.name,
            'assignee': getattr(issue.fields.assignee, 'displayName', None) if issue.fields.assignee else None,
            'reporter': getattr(issue.fields.reporter, 'displayName', None) if issue.fields.reporter else None,
            'created': str(issue.fields.created),
            'updated': str(issue.fields.updated),
        }
        
        return BacklogItem(
            title=title,
            description=description,
            acceptance_criteria=acceptance_criteria,
            business_value=business_value,
            business_background=business_background,
            additional_fields=additional_fields
        )
    
    def test_connection(self) -> bool:
        """
        Test the Jira connection.
        
        Returns:
            True if connection is successful
        """
        try:
            # Try to get current user info
            user = self.jira.current_user()
            return True
        except JIRAError:
            return False

