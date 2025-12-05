# Troubleshooting Guide

## Gemini API Connection Issues

### Error: "Timeout of 60.0s exceeded" or "failed to connect to all addresses"

This is a network connectivity issue. Try these solutions:

#### Solution 1: Increase Timeout
Add to your `.env` file:
```
GEMINI_TIMEOUT=180
```
This increases the timeout from 60 seconds to 180 seconds.

#### Solution 2: Disable IPv6 (Windows)
If you're on Windows and having IPv6 connection issues:

1. Open PowerShell as Administrator
2. Run:
```powershell
netsh interface ipv6 set global randomizeidentifiers=disabled
netsh interface ipv6 set global randomizeidentifiers=enabled
```

Or disable IPv6 temporarily:
```powershell
# Disable IPv6
netsh interface ipv6 set global randomizeidentifiers=disabled

# Re-enable IPv6
netsh interface ipv6 set global randomizeidentifiers=enabled
```

#### Solution 3: Check Firewall/Proxy
- Ensure your firewall allows outbound connections to `generativelanguage.googleapis.com`
- If behind a proxy, configure proxy settings:
  ```powershell
  $env:HTTP_PROXY="http://proxy:port"
  $env:HTTPS_PROXY="http://proxy:port"
  ```

#### Solution 4: Test Network Connectivity
Test if you can reach Google's servers:
```powershell
Test-NetConnection generativelanguage.googleapis.com -Port 443
```

#### Solution 5: Use Alternative DNS
Try using Google's DNS:
1. Open Network Settings
2. Change DNS to:
   - Primary: 8.8.8.8
   - Secondary: 8.8.4.4

#### Solution 6: Check VPN/Network
- If using VPN, try disconnecting temporarily
- Try a different network (mobile hotspot, etc.)
- Check if your corporate network blocks Google APIs

### Error: "API key is invalid"

1. Verify your API key at https://makersuite.google.com/app/apikey
2. Make sure there are no extra spaces in your `.env` file
3. Ensure the API key is active and not expired

### Error: "Quota exceeded"

- Check your API usage limits at Google AI Studio
- Wait for quota reset or upgrade your plan
- Reduce the number of requests

## Jira Connection Issues

### Error: "Failed to connect to Jira"

1. Verify your Jira server URL is correct (include `https://`)
2. Check your API token is valid at https://id.atlassian.com/manage-profile/security/api-tokens
3. Ensure your email matches your Jira account email
4. Test connection: `python test_jira_connection.py`

### Error: "No backlog items found"

1. Check if the project key is correct
2. Try a broader query: `--jira-jql "project = PROJ"`
3. Check if all issues are already "Done" (default query excludes Done)
4. Verify your account has access to the project

### Error: "Project not found"

- Verify the project key (case-sensitive)
- Check your account has permission to access the project
- Try listing projects you have access to

## General Issues

### Import Errors

Make sure all dependencies are installed:
```powershell
pip install -r requirements.txt
```

### Environment Variables Not Loading

1. Ensure `.env` file is in the project root directory
2. Check file name is exactly `.env` (not `.env.txt`)
3. Verify `python-dotenv` is installed: `pip install python-dotenv`

### JSON Parsing Errors

If the LLM returns invalid JSON:
- Check the `raw_llm_response` field in the evaluation result
- The service will create a basic evaluation even if JSON parsing fails
- Try reducing the prompt size or using a different model

