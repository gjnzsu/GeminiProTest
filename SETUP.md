# Setup Guide - Configuration

## Quick Setup

### Step 1: Get Your Gemini API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key" or use an existing one
4. Copy your API key

### Step 2: Configure Gemini API Key

You have **three options** to configure your API key:

#### Option A: Using .env file (Recommended for development)

1. Create a `.env` file in the project root directory:
   ```bash
   # Windows PowerShell
   Copy-Item env.template .env
   
   # Linux/Mac
   cp env.template .env
   ```

2. Open `.env` file and add your API key:
   ```
   GEMINI_API_KEY=your_actual_api_key_here
   ```

3. The `.env` file is already in `.gitignore`, so it won't be committed to git.

#### Option B: Set as Environment Variable (Good for production)

**Windows PowerShell:**
```powershell
$env:GEMINI_API_KEY="your_actual_api_key_here"
```

**Windows CMD:**
```cmd
set GEMINI_API_KEY=your_actual_api_key_here
```

**Linux/Mac:**
```bash
export GEMINI_API_KEY=your_actual_api_key_here
```

To make it permanent on Linux/Mac, add to `~/.bashrc` or `~/.zshrc`:
```bash
echo 'export GEMINI_API_KEY="your_actual_api_key_here"' >> ~/.bashrc
source ~/.bashrc
```

#### Option C: Pass directly in code (Quick testing)

```python
from jira_evaluator import JiraEvaluator
from jira_evaluator.providers import GeminiProvider

provider = GeminiProvider(api_key="your_actual_api_key_here")
evaluator = JiraEvaluator(provider=provider)
```

### Step 3: Configure Jira API (Optional - for fetching from Jira)

If you want to fetch backlog items directly from Jira, configure these settings:

1. **Get your Jira API Token:**
   - Go to https://id.atlassian.com/manage-profile/security/api-tokens
   - Click "Create API token"
   - Copy the token (you'll only see it once!)

2. **Add to your `.env` file:**
   ```
   JIRA_SERVER=https://yourcompany.atlassian.net
   JIRA_EMAIL=your_email@example.com
   JIRA_API_TOKEN=your_jira_api_token_here
   JIRA_PROJECT_KEY=PROJ
   ```

   Replace:
   - `yourcompany.atlassian.net` with your Jira server URL
   - `your_email@example.com` with your Jira account email
   - `your_jira_api_token_here` with your API token
   - `PROJ` with your project key (e.g., DEV, PROJ, etc.)

### Step 4: Verify Configuration

Run the test script to verify:
```bash
python test_evaluator.py
```

Or run the example:
```bash
python example.py
```

Test Jira connection (if configured):
```bash
python -m jira_evaluator.cli --jira-issue PROJ-123
```

## File Locations

- **Template file**: `env.template` (safe to commit)
- **Your config file**: `.env` (NOT committed, in .gitignore)
- **Gemini config**: `jira_evaluator/providers/gemini.py` (line 28)
- **Jira client**: `jira_evaluator/jira_client.py`

## Troubleshooting

**Error: "Gemini API key is required"**
- Make sure you've set the `GEMINI_API_KEY` environment variable
- Or pass it directly: `GeminiProvider(api_key="your_key")`
- Check that `.env` file is in the project root directory

**Error: "Invalid API key"**
- Verify your API key is correct
- Make sure there are no extra spaces or quotes
- Check that your API key is active at Google AI Studio

**Error: "Jira credentials are required"**
- Make sure you've set `JIRA_SERVER`, `JIRA_EMAIL`, and `JIRA_API_TOKEN` in `.env`
- Verify your Jira server URL is correct (include https://)
- Check that your API token is valid at https://id.atlassian.com/manage-profile/security/api-tokens

**Error: "Failed to connect to Jira"**
- Verify your Jira server URL is accessible
- Check that your email and API token are correct
- Ensure your account has access to the specified project

