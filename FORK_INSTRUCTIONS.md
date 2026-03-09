# Azure DevOps Fork Setup Instructions

## Forking if_s_template_langgraph_project to Create Your Project

This document provides complete instructions for creating a new project as a proper Azure DevOps fork of this template repository, enabling automated synchronization with template updates.

---

## Important: Branch and PR Policy

**This repository uses the `develop` branch as the default branch.**

🔒 **All changes to the `develop` branch MUST go through Pull Requests** - no direct commits are allowed.

- Default branch: `develop` (not `main`)
- PR approval required before merging
- All sync operations must create PRs
- No direct pushes to `develop`

---

## Prerequisites

- Access to Azure DevOps projects:
  - **Template repo**: InsightFactory/Shared/if_s_template_langgraph_project (this repository)
  - **Your target project**: InsightFactory/client.CORE (or your specific project)
- Permissions: Create Repository in your target project
- Git installed locally
- Azure DevOps Personal Access Token (PAT) with Code (Read & Write) permissions

---

## What You'll Be Customizing

When you fork this template, you'll need to rename/customize:

| Template Name | Your Project Name | Example |
|---------------|-------------------|---------|
| `template_project` | `your_project` | `spend_agent` |
| `example_graph` | `your_graph_name` | `weather_agent` |
| Repository name | `if_cc_[your_project]` | `if_cc_spend_agent` |

**Files that will need updates:**
- `pyproject.toml` - project name, package references, author info
- `langgraph.json` - graph references
- Directory names: `template_project/` → `your_project/`
- Test directory structure
- All Python imports
- README.md and documentation

---

## Phase 1: Create the Fork (3 minutes)

**In Azure DevOps web UI:**

1. Navigate to template repo: https://dev.azure.com/InsightFactory/Shared/_git/if_s_template_langgraph_project

2. Click **Repos** → **Files** in the left navigation

3. Click the **...** (ellipsis menu) in the top right corner

4. Select **Fork** from the dropdown menu

5. In the **Fork** dialog, configure:
   - **Name**: `if_cc_[your_project]` (e.g., `if_cc_spend_agent`)
   - **Project**: Select your target project from dropdown (e.g., **client.CORE**)
   - **Branches to include**:
     - ✅ **Recommended**: "Default branch only" (forks just `develop`)
     - Alternative: "All branches" (if you need all template branches)
   - Click **Fork** button

6. Wait for fork creation (typically < 30 seconds)

**Confirmation**: You should see "Fork created successfully" message

**Fork creation checklist:**
- [ ] Fork created with name `if_cc_[your_project]`
- [ ] Fork located in your target project
- [ ] Can view fork at: https://dev.azure.com/InsightFactory/[YOUR_PROJECT]/_git/if_cc_[your_project]

---

## Phase 2: Clone and Setup Locally (10 minutes)

### 2.1 Clone Your New Fork

```bash
# 1. Navigate to your repositories directory
cd ~/Documents/Repositories

# 2. Clone the new fork (replace [YOUR_PROJECT] and [your_project])
git clone https://InsightFactory@dev.azure.com/InsightFactory/[YOUR_PROJECT]/_git/if_cc_[your_project]

# Example:
# git clone https://InsightFactory@dev.azure.com/InsightFactory/client.CORE/_git/if_cc_spend_agent

# 3. Enter the repository
cd if_cc_[your_project]
```

### 2.2 Set Up Authentication

**Choose ONE method:**

#### Method A: Personal Access Token (Recommended for macOS/Linux)

```bash
# 1. Create PAT at: https://dev.azure.com/InsightFactory/_usersSettings/tokens
#    Required Scopes: Code (Read & Write)
#    Expiration: Set according to your security policy

# 2. Set environment variable (replace with your actual token)
export AZURE_PAT="your-pat-token-here"

# 3. Configure git authentication
AUTH=$(echo -n ":$AZURE_PAT" | base64)
git config http.https://dev.azure.com/InsightFactory.extraHeader "Authorization: Basic $AUTH"

# 4. Test authentication
git fetch
```

#### Method B: Git Credential Manager (Windows/Mac with GUI)

```bash
# 1. Configure credential helper
git config --global credential.helper manager

# 2. Next git operation will prompt for credentials
git fetch
# Enter your Azure DevOps credentials when prompted
# Credentials will be cached for future operations
```

### 2.3 Add Upstream Remote

```bash
# 1. Add template repo as upstream remote
git remote add upstream https://InsightFactory@dev.azure.com/InsightFactory/Shared/_git/if_s_template_langgraph_project

# 2. Make upstream read-only to prevent accidental pushes
git remote set-url --push upstream no_push

# 3. Verify remote configuration
git remote -v
```

**Expected output:**
```
origin    https://InsightFactory@dev.azure.com/InsightFactory/[YOUR_PROJECT]/_git/if_cc_[your_project] (fetch)
origin    https://InsightFactory@dev.azure.com/InsightFactory/[YOUR_PROJECT]/_git/if_cc_[your_project] (push)
upstream  https://InsightFactory@dev.azure.com/InsightFactory/Shared/_git/if_s_template_langgraph_project (fetch)
upstream  no_push (push)
```

**Setup checklist:**
- [ ] Fork cloned to `~/Documents/Repositories/if_cc_[your_project]`
- [ ] Authentication configured and tested
- [ ] Upstream remote added and verified
- [ ] Upstream push URL set to `no_push`

---

## Phase 3: Customize for Your Project (30-60 minutes)

### 3.1 Create Customization Branch

```bash
# 1. Create and checkout feature branch
git checkout -b setup/customize-for-[your_project]

# 2. Verify you're on the new branch
git branch
```

### 3.2 Rename Project Package

**Step 1: Rename the main directory**

```bash
# Rename template_project to your project name
mv template_project [your_project]

# Example:
# mv template_project spend_agent
```

**Step 2: Rename the example_graph (if customizing)**

```bash
# Option A: Rename example_graph to your graph name
mv [your_project]/example_graph [your_project]/[your_graph_name]

# Option B: Keep example_graph as-is for initial setup, customize later
```

### 3.3 Update Configuration Files

**Update `pyproject.toml`:**

```bash
# Open in your editor
code pyproject.toml  # or vim, nano, etc.
```

Changes needed in `pyproject.toml`:
1. Line 2: `name = "your_project"` (change from `"template_project"`)
2. Line 5-7: Update `authors` with your information
3. Line 19: `packages = [{include = "your_project"}]` (change from `"template_project"`)
4. Line 67: `project-includes = ["your_project"]` (change from `"template_project"`)
5. Line 69: `search-path = ["your_project"]` (change from `"template_project"`)
6. Line 84: `src = ["your_project"]` (change from `"template_project"`)
7. Line 153: `known-first-party = ["your_project"]` (change from `"template_project"`)
8. Line 195: `source = ["your_project"]` (change from `"template_project"`)
9. Line 242: `files = ["your_project"]` (change from `"template_project"`)
10. Line 269: `targets = ["your_project"]` (change from `"template_project"`)

**Update `langgraph.json`:**

```bash
# Open in your editor
code langgraph.json
```

Changes needed in `langgraph.json`:
1. Line 6: Update graph reference to match your renamed package/graph:
   ```json
   "your_graph_name": "your_project/__init__.py:your_graph"
   ```

Example:
```json
{
  "dependencies": ["."],
  "graphs": {
    "weather_agent": "spend_agent/__init__.py:weather_graph"
  },
  "env": ".env",
  "python_version": "3.12",
  "dockerfile_lines": [
    "RUN PYTHONDONTWRITEBYTECODE=1 uv pip install --system --no-cache-dir --prerelease=allow azure-ai-projects"
  ],
  "image_distro": "wolfi"
}
```

### 3.4 Update All Python Imports

**Automated approach using `sed` (macOS/Linux):**

```bash
# For macOS (BSD sed):
find . -type f -name "*.py" -not -path "./.git/*" -not -path "./.venv/*" \
  -exec sed -i '' 's/from template_project/from your_project/g' {} +
find . -type f -name "*.py" -not -path "./.git/*" -not -path "./.venv/*" \
  -exec sed -i '' 's/import template_project/import your_project/g' {} +

# For Linux (GNU sed):
find . -type f -name "*.py" -not -path "./.git/*" -not -path "./.venv/*" \
  -exec sed -i 's/from template_project/from your_project/g' {} +
find . -type f -name "*.py" -not -path "./.git/*" -not -path "./.venv/*" \
  -exec sed -i 's/import template_project/import your_project/g' {} +
```

**If you renamed `example_graph`:**

```bash
# macOS:
find . -type f -name "*.py" -not -path "./.git/*" -not -path "./.venv/*" \
  -exec sed -i '' 's/example_graph/your_graph_name/g' {} +

# Linux:
find . -type f -name "*.py" -not -path "./.git/*" -not -path "./.venv/*" \
  -exec sed -i 's/example_graph/your_graph_name/g' {} +
```

### 3.5 Update Configuration Class Names

The template uses a base configuration class named `TemplateProjectRunnableConfiguration` that must be renamed to match your project name.

**Files requiring class name updates:**

1. **`your_project/configurations.py`**
   - Line 1: Update docstring from "Template Project" to "Your Project Name"
   - Line ~79: Rename class `TemplateProjectRunnableConfiguration` to `YourProjectRunnableConfiguration`
   - Line ~80: Update class docstring from "Template Project" to "Your Project Name"

2. **`your_project/example_graph/configuration.py`** (or your renamed graph)
   - Docstring: Update reference from `TemplateProjectRunnableConfiguration` to `YourProjectRunnableConfiguration`
   - Import statement: Update `from ..configurations import TemplateProjectRunnableConfiguration` to `from ..configurations import YourProjectRunnableConfiguration`
   - Class inheritance: Update parent class from `TemplateProjectRunnableConfiguration` to `YourProjectRunnableConfiguration`

3. **`your_project/utils/langgraph_utils.py`**
   - Import statement: Update `from ..configurations import TemplateProjectRunnableConfiguration` to `from ..configurations import YourProjectRunnableConfiguration`
   - Function signature (line ~157): Update type hint `configuration: TemplateProjectRunnableConfiguration` to `configuration: YourProjectRunnableConfiguration`
   - Function signature (line ~173): Update type hint `validation_configuration: TemplateProjectRunnableConfiguration` to `validation_configuration: YourProjectRunnableConfiguration`

4. **`tests/integration_tests/utils/test_langgraph_utils.py`**
   - Import statement: Update `from your_project.configurations import ..., TemplateProjectRunnableConfiguration` to `from your_project.configurations import ..., YourProjectRunnableConfiguration`

**Automated approach using `sed`:**

```bash
# For macOS (BSD sed):
find . -type f -name "*.py" -not -path "./.git/*" -not -path "./.venv/*" \
  -exec sed -i '' 's/TemplateProjectRunnableConfiguration/YourProjectRunnableConfiguration/g' {} +

# For Linux (GNU sed):
find . -type f -name "*.py" -not -path "./.git/*" -not -path "./.venv/*" \
  -exec sed -i 's/TemplateProjectRunnableConfiguration/YourProjectRunnableConfiguration/g' {} +
```

### 3.6 Update Project-Specific Docstrings

Update all module and package docstrings to reflect your project name:

1. **`your_project/__init__.py`**
   ```python
   # Before:
   """Template Project package.
   This package contains the template project implementation with example graphs...

   # After:
   """Your Project Name package.
   This package contains the your project name implementation with example graphs...
   ```

2. **`your_project/utils/__init__.py`**
   ```python
   # Before:
   """Utilities module for template-project - organized into specific submodules."""

   # After:
   """Utilities module for your-project-name - organized into specific submodules."""
   ```

**Automated approach using `sed`:**

```bash
# For macOS (BSD sed):
# Update docstring references to "Template Project"
find . -type f -name "*.py" -not -path "./.git/*" -not -path "./.venv/*" \
  -exec sed -i '' 's/Template Project/Your Project Name/g' {} +

find . -type f -name "*.py" -not -path "./.git/*" -not -path "./.venv/*" \
  -exec sed -i '' 's/template project/your project name/g' {} +

find . -type f -name "*.py" -not -path "./.git/*" -not -path "./.venv/*" \
  -exec sed -i '' 's/template-project/your-project-name/g' {} +

# For Linux (GNU sed):
# Update docstring references to "Template Project"
find . -type f -name "*.py" -not -path "./.git/*" -not -path "./.venv/*" \
  -exec sed -i 's/Template Project/Your Project Name/g' {} +

find . -type f -name "*.py" -not -path "./.git/*" -not -path "./.venv/*" \
  -exec sed -i 's/template project/your project name/g' {} +

find . -type f -name "*.py" -not -path "./.git/*" -not -path "./.venv/*" \
  -exec sed -i 's/template-project/your-project-name/g' {} +
```

### 3.7 Update Configuration Files

After completing the code and class name customization, you must update configuration files that reference the project directory name.

**1. `pytest.ini`**
   - Line 8: Update `pythonpath = template_project` to `pythonpath = your_project`

**2. `.pre-commit-config.yaml`**

   Update all file path filters (8 instances total):
   - Line 87: `files: ^template_project/` → `files: ^your_project/`
   - Line 99: `files: ^template_project/` → `files: ^your_project/`
   - Line 110: `files: ^template_project/` → `files: ^your_project/`
   - Line 122: `files: ^template_project/` → `files: ^your_project/`
   - Line 135: `files: ^template_project/` → `files: ^your_project/`
   - Line 155: `files: ^template_project/` → `files: ^your_project/`
   - Line 178: `files: ^(template_project|tests/unit_tests)/` → `files: ^(your_project|tests/unit_tests)/`
   - Line 192: `files: ^(template_project|tests/integration_tests)/` → `files: ^(your_project|tests/integration_tests)/`

**3. `DEVELOPER.md`**

   Update all command examples and import statements (8 instances):
   - Line 98: `poetry run mypy template_project` → `poetry run mypy your_project`
   - Line 116: `poetry run bandit -c pyproject.toml -r template_project` → `poetry run bandit -c pyproject.toml -r your_project`
   - Line 161: `poetry run pydocstyle template_project` → `poetry run pydocstyle your_project`
   - Line 172: `poetry run darglint template_project/**/*.py` → `poetry run darglint your_project/**/*.py`
   - Line 352: `poetry run pytest --cov=template_project --cov-report=html` → `poetry run pytest --cov=your_project --cov-report=html`
   - Line 384: `from template_project.configurations import` → `from your_project.configurations import`
   - Line 397: `from template_project.example_graph.graph import` → `from your_project.example_graph.graph import`
   - Line 523: `poetry run bandit -c pyproject.toml -r template_project` → `poetry run bandit -c pyproject.toml -r your_project`

**4. `azure-pipeline.yml`**
   - Line 29: Update pipeline template path:
     - `template: client-core/template-project/build/azure-pipeline.yml@Pipelines`
     - → `template: client-core/your-project/build/azure-pipeline.yml@Pipelines`
   - Note: Use kebab-case (hyphens) for the pipeline path, not underscores

**5. `.gitignore`** (optional but recommended)
   - Add `.langgraph_api` to ignored files if not already present

**Automated approach using `sed`:**

```bash
# For macOS (BSD sed):
# Update pytest.ini
sed -i '' 's/pythonpath = template_project/pythonpath = your_project/g' pytest.ini

# Update .pre-commit-config.yaml
sed -i '' 's/\^template_project\//^your_project\//g' .pre-commit-config.yaml
sed -i '' 's/\^(template_project|/^(your_project|/g' .pre-commit-config.yaml

# Update DEVELOPER.md
sed -i '' 's/template_project/your_project/g' DEVELOPER.md

# Update azure-pipeline.yml (use kebab-case)
sed -i '' 's/client-core\/template-project\//client-core\/your-project\//g' azure-pipeline.yml

# For Linux (GNU sed):
# Update pytest.ini
sed -i 's/pythonpath = template_project/pythonpath = your_project/g' pytest.ini

# Update .pre-commit-config.yaml
sed -i 's/\^template_project\//^your_project\//g' .pre-commit-config.yaml
sed -i 's/\^(template_project|/^(your_project|/g' .pre-commit-config.yaml

# Update DEVELOPER.md
sed -i 's/template_project/your_project/g' DEVELOPER.md

# Update azure-pipeline.yml (use kebab-case)
sed -i 's/client-core\/template-project\//client-core\/your-project\//g' azure-pipeline.yml
```

### 3.8 Update Test Directory Structure

```bash
# If you renamed example_graph, rename test directories too
mv tests/unit_tests/example_graph tests/unit_tests/[your_graph_name]
mv tests/integration_tests/example_graph tests/integration_tests/[your_graph_name]
mv tests/e2e_tests/example_graph tests/e2e_tests/[your_graph_name]
```

### 3.9 Update README.md

```bash
# Open README.md in your editor
code README.md
```

Customize:
1. Project title and description
2. Replace references to `template_project` with `your_project`
3. Update setup instructions if you changed project structure
4. Add project-specific documentation

### 3.10 Create Environment File

```bash
# Copy the example environment file
cp .env.example .env

# Edit with your actual credentials
code .env
```

Fill in your environment variables:
- `LANGSMITH_API_KEY` - from https://smith.langchain.com/
- `LANGSMITH_PROJECT` - your project name
- `AZURE_OPENAI_API_KEY` - your Azure OpenAI key
- `AZURE_OPENAI_ENDPOINT` - your endpoint URL
- Other project-specific variables

### 3.11 Test Your Customizations

```bash
# 1. Install dependencies
poetry install

# 2. Run tests to verify everything works
poetry run pytest tests/

# 3. Try running the LangGraph server
poetry run langgraph dev

# 4. Verify the server starts and your graph loads correctly
# Open http://localhost:2024 in your browser
```

### 3.12 Commit and Push Customizations

```bash
# 1. Review all changes
git status
git diff

# 2. Verify all template references have been updated
echo "Checking for remaining TemplateProject references..."
grep -r "TemplateProjectRunnableConfiguration" --include="*.py" . || echo "✓ No TemplateProjectRunnableConfiguration references found"

echo "Checking for remaining 'Template Project' docstring references..."
grep -r "Template Project" --include="*.py" . || echo "✓ No 'Template Project' references found"

echo "Checking for remaining 'template-project' references..."
grep -r "template-project" --include="*.py" . || echo "✓ No 'template-project' references found"

echo "Checking for remaining template_project references in config files..."
grep -n "template_project" pytest.ini .pre-commit-config.yaml DEVELOPER.md azure-pipeline.yml 2>/dev/null || echo "✓ No template_project references found in config files"

echo "Checking for template-project references in pipeline config..."
grep -n "template-project" azure-pipeline.yml 2>/dev/null || echo "✓ No template-project references found in azure-pipeline.yml"

# If any references are found, update them before proceeding
# If results only show FORK_INSTRUCTIONS.md or FORK_INSTRUCTION_UPDATES.md, you can proceed

# 3. Stage all changes
git add .

# 4. Commit with descriptive message
git commit -m "Customize template for [your_project]

- Renamed template_project to [your_project]
- Renamed example_graph to [your_graph_name]
- Updated all configuration files
- Updated Python imports throughout
- Updated configuration class names
- Updated all docstrings with project-specific naming
- Customized README and documentation
- Configured environment variables"

# 5. Push customization branch to origin
git push origin setup/customize-for-[your_project]
```

### 3.13 Merge to Develop (Via Pull Request - Required)

**All changes to the `develop` branch MUST go through a Pull Request.**

1. Go to Azure DevOps: https://dev.azure.com/InsightFactory/[YOUR_PROJECT]/_git/if_cc_[your_project]
2. Navigate to **Pull Requests**
3. Click **New Pull Request**
4. Configure:
   - Source: `setup/customize-for-[your_project]`
   - Target: `develop`
5. Add title: "Initial customization for [your_project]"
6. Add description with summary of changes
7. Add reviewers (required for approval)
8. Wait for PR approval
9. Complete pull request

**After PR is merged:**

```bash
# 1. Switch to develop branch and pull latest
git checkout develop
git pull origin develop

# 2. Optionally delete feature branch locally and remotely
git branch -d setup/customize-for-[your_project]
git push origin --delete setup/customize-for-[your_project]
```

**Customization checklist:**
- [ ] Package renamed from `template_project` to `your_project`
- [ ] Graph renamed (if desired) from `example_graph` to `your_graph_name`
- [ ] `pyproject.toml` updated with all references
- [ ] `langgraph.json` updated with correct graph references
- [ ] All Python imports updated
- [ ] Configuration class renamed from `TemplateProjectRunnableConfiguration` to `YourProjectRunnableConfiguration`
- [ ] All docstrings updated with project-specific naming
- [ ] Configuration files updated:
  - [ ] `pytest.ini` pythonpath updated
  - [ ] `.pre-commit-config.yaml` file path filters updated (8 instances)
  - [ ] `DEVELOPER.md` command examples updated (8 instances)
  - [ ] `azure-pipeline.yml` template path updated (use kebab-case)
- [ ] Verification grep commands show no remaining template references
- [ ] Test directory structure updated
- [ ] README.md customized
- [ ] `.env` file created and configured
- [ ] Tests passing
- [ ] LangGraph server runs successfully
- [ ] Changes committed and pushed
- [ ] Pull request created for develop branch
- [ ] PR reviewed and approved
- [ ] Changes merged to develop branch

---

## Phase 4: Set Up Automated Sync Monitoring (15 minutes)

### 4.1 Create Sync Check Pipeline

Create file `.azure-pipelines/fork-sync-check.yml`:

```yaml
# Fork Sync Monitoring Pipeline
# Checks weekly for updates from template repository

trigger: none

schedules:
- cron: "0 9 * * MON"
  displayName: Weekly fork sync check
  branches:
    include:
    - develop
  always: true

pool:
  vmImage: 'ubuntu-latest'

steps:
- checkout: self
  persistCredentials: true
  clean: true

- task: Bash@3
  displayName: 'Check for template updates'
  inputs:
    targetType: 'inline'
    script: |
      set -e

      # Configure git
      git config user.name "Azure Pipeline Bot"
      git config user.email "pipeline@insightfactory.com"

      # Add upstream remote
      echo "Adding upstream remote..."
      git remote add upstream https://$(System.AccessToken)@dev.azure.com/InsightFactory/Shared/_git/if_s_template_langgraph_project 2>/dev/null || true

      # Fetch upstream changes
      echo "Fetching upstream changes..."
      git fetch upstream develop

      # Count commits behind
      COMMITS_BEHIND=$(git rev-list --count HEAD..upstream/develop)

      if [ "$COMMITS_BEHIND" -gt 0 ]; then
        echo "##[warning]Fork is $COMMITS_BEHIND commits behind template"
        echo ""
        echo "##[section]Template Changes Available:"
        git log HEAD..upstream/develop --oneline --graph --decorate
        echo ""
        echo "##[section]Files Changed:"
        git diff --name-status HEAD..upstream/develop
        echo ""
        echo "##[section]Manual Sync Instructions:"
        echo "1. git fetch upstream"
        echo "2. git checkout -b sync-\$(date +%Y%m%d)"
        echo "3. git merge upstream/develop"
        echo "4. Resolve any conflicts"
        echo "5. Test changes thoroughly"
        echo "6. Create Pull Request to merge sync branch into develop"
        echo "7. After PR approval, complete the PR"

        # Fail pipeline to draw attention
        exit 1
      else
        echo "##[section]✓ Fork is up-to-date with template"
        exit 0
      fi
  env:
    SYSTEM_ACCESSTOKEN: $(System.AccessToken)
```

### 4.2 Commit and Push Pipeline

```bash
# 1. Create directory if it doesn't exist
mkdir -p .azure-pipelines

# 2. Create the pipeline file
# Copy the YAML content above into .azure-pipelines/fork-sync-check.yml

# 3. Commit and push to feature branch
git add .azure-pipelines/fork-sync-check.yml
git commit -m "Add automated fork sync monitoring pipeline"
git push origin setup/add-sync-pipeline

# 4. Create Pull Request to merge into develop
# Go to Azure DevOps and create PR: setup/add-sync-pipeline -> develop
# After approval, complete the PR
```

### 4.3 Configure Pipeline in Azure DevOps

1. Navigate to: https://dev.azure.com/InsightFactory/[YOUR_PROJECT]/_build

2. Click **New Pipeline** or **Pipelines** → **New Pipeline**

3. Select **Azure Repos Git**

4. Select your repository: `if_cc_[your_project]`

5. Choose **Existing Azure Pipelines YAML file**

6. Configure:
   - Branch: `develop`
   - Path: `.azure-pipelines/fork-sync-check.yml`

7. Click **Continue**

8. Review the pipeline YAML

9. Click **Save** (or **Run** to test immediately)

10. **Configure permissions** (if first pipeline in repo):
    - When prompted, grant pipeline permission to access repositories
    - Allow "Access OAuth token" in pipeline settings

### 4.4 Test the Pipeline

```bash
# Trigger pipeline manually for first test
# In Azure DevOps UI:
# 1. Go to Pipelines
# 2. Select your fork-sync-check pipeline
# 3. Click "Run pipeline"
# 4. Verify it completes successfully
```

**Automation checklist:**
- [ ] Pipeline YAML file created and committed
- [ ] Pipeline configured in Azure DevOps
- [ ] Pipeline permissions granted
- [ ] Test run completed successfully
- [ ] Weekly schedule verified (Mondays at 9 AM)

---

## Syncing Your Fork with Template Updates

### When to Sync

- Pipeline notifies you of available updates
- Before starting major new features
- Weekly/monthly on a regular cadence
- When template announces new versions

### Manual Sync Process

**Step-by-step sync:**

```bash
cd ~/Documents/Repositories/if_cc_[your_project]

# 1. Ensure clean working directory
git checkout develop
git status
# If uncommitted changes exist:
git stash save "WIP before template sync"

# 2. Update local develop branch
git pull origin develop

# 3. Fetch latest template changes
git fetch upstream

# 4. Review what changed in template
echo "Commits available:"
git log HEAD..upstream/develop --oneline --graph

echo "Files changed:"
git diff HEAD..upstream/develop --stat

# 5. Create sync branch
SYNC_BRANCH="sync-$(date +%Y%m%d)"
git checkout -b $SYNC_BRANCH

# 6. Merge template updates
git merge upstream/develop -m "Sync with template updates $(date +%Y-%m-%d)"

# If merge succeeds without conflicts, skip to step 10
```

### Handling Merge Conflicts

**If conflicts occur during merge:**

```bash
# 7a. View conflicted files
git status
echo "Conflicted files:"
git diff --name-only --diff-filter=U

# 7b. For each conflict, choose resolution strategy:

## Strategy 1: Keep your custom version
git checkout --ours config/your_config.yaml
git add config/your_config.yaml

## Strategy 2: Accept template version
git checkout --theirs template_project/utils/langgraph_utils.py
git add template_project/utils/langgraph_utils.py

## Strategy 3: Manual merge (combine both)
# Edit file in your preferred editor
code src/main.py
# Remove conflict markers: <<<<<<<, =======, >>>>>>>
# Combine the best of both versions
git add src/main.py

## Strategy 4: Use merge tool
git mergetool

# 7c. After resolving all conflicts, complete merge
git status  # Verify all conflicts resolved
git commit -m "Merge template updates with conflict resolution

Conflicts resolved:
- config/your_config.yaml: kept custom settings
- utils/langgraph_utils.py: accepted template updates
- src/main.py: merged both versions manually"
```

### Complete the Sync

```bash
# 8. Test thoroughly
poetry run pytest tests/
# Perform manual testing of critical features

# 9. Push sync branch
git push origin $SYNC_BRANCH

# 10. Create Pull Request (REQUIRED - No Direct Merges to Develop)
# Go to Azure DevOps and create Pull Request:
# - Source: sync-YYYYMMDD
# - Target: develop
# - Add description of changes from template
# - List any conflicts resolved and how
# - Add reviewers (required for approval)
# - Attach test results
# - Wait for PR approval
# - Complete PR

# 11. After PR is merged, pull latest and tag the sync
git checkout develop
git pull origin develop

git tag -a "sync-$(date +%Y%m%d)" -m "Synced with template $(date +%Y-%m-%d)"
git push --tags

# 12. Clean up sync branch
git branch -d $SYNC_BRANCH
git push origin --delete $SYNC_BRANCH

# 13. Restore stashed work if any
git stash pop
```

---

## Merge Conflict Strategy Guide

### Files to Always Keep Your Version

These files are project-specific and should **NEVER be overwritten** by template updates:

- **Environment config**: `.env`, project-specific settings
- **Project documentation**: Project-specific docs in `docs/`
- **Custom implementations**: Your business logic files
- **Data files**: `data/` directories with project data

**Resolution**: Use `git checkout --ours <file>` for these files

### Files to Always Take from Template

These files contain core template functionality and should **ALWAYS accept template version**:

- **Utility files**: `template_project/utils/*.py` (unless you've heavily customized)
- **CI/CD standards**: `.azure-pipelines/` files (except fork-sync-check.yml)
- **Pre-commit config**: `.pre-commit-config.yaml`
- **Development tools config**: `.vscode/` settings

**Resolution**: Use `git checkout --theirs <file>` for these files

### Files Requiring Manual Review

These files often need both versions combined:

- **Dependencies**: `pyproject.toml` - merge template and custom dependencies
- **Documentation**: `README.md` - combine template structure with custom content
- **Git attributes**: `.gitattributes` - merge both configurations
- **Graph implementations**: If template updates core patterns you've customized

**Resolution**: Manually edit to combine both changes

### Using .gitattributes for Automatic Conflict Resolution

Create `.gitattributes` in repository root to define automatic merge strategies:

```gitattributes
# Git Attributes for Fork Sync

# Project-specific files - always keep our version during merge
.env merge=ours
config/project_config.yaml merge=ours
docs/project_guide.md merge=ours

# Template core files - always take template version during merge
template_project/utils/databricks_utils.py merge=theirs
template_project/utils/langgraph_utils.py merge=theirs
.azure-pipelines/ci-template.yml merge=theirs

# Dependencies - require manual merge (default behavior)
pyproject.toml merge=union

# Documentation - require manual review
README.md
CHANGELOG.md
```

Then configure the merge drivers:

```bash
git config merge.ours.driver true
git config merge.theirs.driver "git merge-file --theirs %O %A %B %A"
```

---

## Best Practices

### Sync Frequency

- **Minimum**: Monthly
- **Recommended**: Weekly (automated check helps)
- **Before major work**: Always sync before starting new features
- **After template releases**: Sync when template announces new versions

### Testing After Sync

Required tests after every sync:

1. Run full test suite: `poetry run pytest tests/`
2. Verify core functionality manually
3. Check project-specific features still work
4. Review any deprecated warnings
5. Test LangGraph server: `poetry run langgraph dev`
6. Validate configuration files parse correctly

### Communication

**Before sync:**
- Notify team of planned sync
- Coordinate to avoid blocking others
- Review template changelog

**After sync:**
- Update team on changes merged
- Document any breaking changes
- Note any required follow-up work

### Git Hygiene

- Always work in branches, never commit directly to develop
- **All changes to develop MUST go through Pull Requests** - no exceptions
- Use descriptive commit messages
- Tag significant syncs with version numbers
- Keep sync branches focused (one sync per branch)
- Delete branches after merging
- Add reviewers to all PRs before merging

---

## Troubleshooting

### Authentication Issues

**Problem**: "fatal: Authentication failed"

```bash
# Solution 1: Refresh PAT
export AZURE_PAT="your-new-pat"
AUTH=$(echo -n ":$AZURE_PAT" | base64)
git config http.https://dev.azure.com/InsightFactory.extraHeader "Authorization: Basic $AUTH"

# Solution 2: Clear credential cache
git credential-manager clear
git config --global --unset credential.helper
git config --global credential.helper manager

# Solution 3: Use SSH instead
git remote set-url origin git@ssh.dev.azure.com:v3/InsightFactory/[YOUR_PROJECT]/if_cc_[your_project]
git remote set-url upstream git@ssh.dev.azure.com:v3/InsightFactory/Shared/if_s_template_langgraph_project
```

### Merge Conflicts

**Problem**: Too many conflicts to resolve manually

```bash
# Solution: Use merge strategy options
git merge upstream/develop -X theirs  # Prefer template version for conflicts
# OR
git merge upstream/develop -X ours    # Prefer your version for conflicts

# Then manually review critical files
git diff HEAD^1 HEAD -- critical-file.py
```

### Pipeline Fails

**Problem**: Pipeline can't access template repo

```bash
# Solution: Check pipeline permissions
# 1. Go to Project Settings → Repositories
# 2. Ensure pipeline service account has Read permission on template repo
# 3. In pipeline YAML settings, enable "Allow scripts to access OAuth token"
```

### Import Errors After Renaming

**Problem**: `ModuleNotFoundError: No module named 'template_project'`

```bash
# Solution: You missed some imports
# Search for remaining references:
grep -r "template_project" --include="*.py" .
grep -r "example_graph" --include="*.py" .

# Update them manually or with sed
```

### Poetry Lock Issues

**Problem**: `poetry install` fails after sync

```bash
# Solution: Update lock file
poetry lock --no-update
poetry install
```

---

## Quick Reference Commands

### Daily Operations

```bash
# Check fork status
git fetch upstream
git log HEAD..upstream/develop --oneline

# Start new feature
git checkout develop
git pull origin develop
git checkout -b feature/my-feature

# Keep feature branch updated with template changes
git fetch upstream
git merge upstream/develop
```

### Sync Operations

```bash
# Full sync process (remember: PR required for develop branch)
git fetch upstream && \
git checkout -b sync-$(date +%Y%m%d) && \
git merge upstream/develop && \
poetry run pytest tests/ && \
git push origin sync-$(date +%Y%m%d)
# Then create PR in Azure DevOps: sync-YYYYMMDD -> develop
# After PR is approved and merged:
git checkout develop && \
git pull origin develop && \
git tag -a sync-$(date +%Y%m%d) -m "Sync $(date)" && \
git push --tags
```

### Emergency Operations

```bash
# Abort merge
git merge --abort

# Reset to remote
git fetch origin
git reset --hard origin/develop

# View conflict status
git diff --name-only --diff-filter=U
```

---

## Complete Setup Checklist

### Initial Setup (One-Time)

- [ ] Fork created in Azure DevOps
- [ ] Fork cloned locally
- [ ] Authentication configured (PAT or credential manager)
- [ ] Upstream remote added and verified
- [ ] Package renamed from `template_project` to `your_project`
- [ ] Graph renamed (if desired) from `example_graph`
- [ ] `pyproject.toml` updated with all references
- [ ] `langgraph.json` updated with correct graph references
- [ ] All Python imports updated
- [ ] Test directory structure updated
- [ ] README.md customized
- [ ] `.env` file created and configured
- [ ] Tests passing: `poetry run pytest tests/`
- [ ] Server runs: `poetry run langgraph dev`
- [ ] Customizations committed and pushed
- [ ] Changes merged to develop branch via Pull Request
- [ ] Sync monitoring pipeline created and tested
- [ ] Team trained on sync process and PR requirements

### Before Each Sync

- [ ] Pipeline shows updates available
- [ ] Reviewed template changelog
- [ ] Working directory clean (no uncommitted changes)
- [ ] Coordinated with team (no one blocked)
- [ ] Have time allocated for conflict resolution

### During Each Sync

- [ ] Fetched upstream changes
- [ ] Reviewed commits and file changes
- [ ] Created sync branch
- [ ] Merged or cherry-picked changes
- [ ] Resolved conflicts appropriately
- [ ] All conflicts marked as resolved
- [ ] Commit message documents conflict resolution

### After Each Sync

- [ ] Full test suite passes
- [ ] Manual testing of critical features
- [ ] Project-specific functionality verified
- [ ] Sync branch pushed to remote
- [ ] Pull Request created (sync branch -> develop)
- [ ] PR description includes sync details and conflict resolutions
- [ ] Reviewers added and PR approved
- [ ] PR completed and merged to develop
- [ ] Develop branch pulled locally
- [ ] Sync tagged with date
- [ ] Sync branch cleaned up
- [ ] Team notified of changes
- [ ] Documentation updated if needed

---

## Additional Resources

### Azure DevOps Documentation

- [Fork Repositories](https://learn.microsoft.com/en-us/azure/devops/repos/git/forks?view=azure-devops)
- [Pull Requests](https://learn.microsoft.com/en-us/azure/devops/repos/git/pull-requests?view=azure-devops)
- [Azure Pipelines YAML](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema?view=azure-devops)
- [Fork Sync REST API](https://learn.microsoft.com/en-us/rest/api/azure/devops/git/forks?view=azure-devops-rest-7.1)

### Git Documentation

- [Git Merge](https://git-scm.com/docs/git-merge)
- [Git Remote](https://git-scm.com/docs/git-remote)
- [Git Attributes](https://git-scm.com/docs/gitattributes)
- [Resolving Conflicts](https://git-scm.com/book/en/v2/Git-Branching-Basic-Branching-and-Merging)

### Internal Resources

- Template Repository: https://dev.azure.com/InsightFactory/Shared/_git/if_s_template_langgraph_project
- Your Fork: https://dev.azure.com/InsightFactory/[YOUR_PROJECT]/_git/if_cc_[your_project]
- Pipeline: https://dev.azure.com/InsightFactory/[YOUR_PROJECT]/_build
- Team Channel: @platform-team

---

## Support

For questions or issues with this fork setup:

- **Template issues**: Contact @platform-team or file issue in template repo
- **Sync problems**: Contact @platform-team
- **Project-specific**: Contact your project team
- **Emergency**: @devops-oncall

---

**Document maintained by**: Platform Team
**Last updated**: 2025-01-20
**Next review**: 2025-04-20
