# Quick Start Guide

## Essential Setup Steps

### 1. Configure Gemini API Key

Add to your `.env` file:
```env
GEMINI_API_KEY=your_actual_api_key_here
```

Get your API key from: https://makersuite.google.com/app/apikey

### 2. Configure Proxy (If Behind Firewall)

If you're behind a corporate firewall or using a VPN, add to your `.env` file:
```env
HTTPS_PROXY=http://127.0.0.1:7897
HTTP_PROXY=http://127.0.0.1:7897
```

**To find your proxy port:**
- Check your VPN/proxy settings
- Or run: `python test_proxy.py`

### 3. Use Latest Model Name

Add to your `.env` file:
```env
GEMINI_MODEL=gemini-2.5-flash
```

**Available models:**
- `gemini-2.5-flash` - Fast, recommended for most tasks
- `gemini-2.5-pro` - Better quality, slower
- `gemini-2.0-flash` - Fast alternative
- `gemini-pro-latest` - Latest Pro version

**To see all available models:**
```powershell
python list_gemini_models.py
```

### 4. Optional: Increase Timeout

If you experience timeout errors:
```env
GEMINI_TIMEOUT=180
```

## Complete .env File Example

```env
# Gemini API Configuration
GEMINI_API_KEY=your_actual_api_key_here
GEMINI_MODEL=gemini-2.5-flash
GEMINI_TEMPERATURE=0.7
GEMINI_TIMEOUT=180

# Proxy Configuration (if needed)
HTTPS_PROXY=http://127.0.0.1:7897
HTTP_PROXY=http://127.0.0.1:7897

# Jira API Configuration
JIRA_SERVER=https://yourcompany.atlassian.net
JIRA_EMAIL=your_email@example.com
JIRA_API_TOKEN=your_jira_api_token_here
JIRA_PROJECT_KEY=PROJ
```

## Common Commands

**List available Gemini models:**
```powershell
python list_gemini_models.py
```

**Test Jira connection:**
```powershell
python test_jira_connection.py
```

**Test proxy configuration:**
```powershell
python test_proxy.py
```

**Evaluate backlog items from Jira:**
```powershell
python -m jira_evaluator.cli --jira-project PROJ --jira-max-results 10
```

**Evaluate a specific issue:**
```powershell
python -m jira_evaluator.cli --jira-issue PROJ-123
```

**Use custom JQL query:**
```powershell
python -m jira_evaluator.cli --jira-jql "project = PROJ AND status != Done"
```

## Troubleshooting

### Connection Timeout
1. Add proxy settings to `.env` if behind firewall
2. Increase `GEMINI_TIMEOUT=180` in `.env`
3. Check your internet connection

### Model Not Found
1. Update `GEMINI_MODEL` to `gemini-2.5-flash` or `gemini-2.5-pro`
2. Run `python list_gemini_models.py` to see available models

### Jira Connection Issues
1. Verify `JIRA_SERVER`, `JIRA_EMAIL`, `JIRA_API_TOKEN` in `.env`
2. Run `python test_jira_connection.py` to diagnose

## Key Files

- `.env` - Your configuration file (NOT committed to git)
- `env.template` - Template with all available options
- `TROUBLESHOOTING.md` - Detailed troubleshooting guide
- `SETUP.md` - Detailed setup instructions

