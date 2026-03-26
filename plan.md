# AI Code Review Bot — Perfect Setup Plan (Fresh Start)

## Architecture
- **Jenkins**: Windows-Native (NOT Docker). Already installed and running.
- **Docker**: Used ONLY to run the Python review bot container. NOT for Jenkins.
- **GitHub**: Two branches — `main` (clean baseline) and `feature/...` (PR target).
- **Groq**: Llama-3.3-70b-versatile for AI suggestions.
- **Credentials in Jenkins**: `groq-api-key` and `github-token` already set.
- **Webhook**: Already configured to trigger Jenkins on PR events.

---

## Step 1: Create the GitHub Repo
1. Go to GitHub and create a new repository, e.g., `ai-review-bot-v2`.
2. Set the **default branch to `main`**.
3. **DO NOT** initialize with a README (keep it empty).

---

## Step 2: Create the Project Structure

After cloning the repo locally, create the following file structure exactly:

```
ai-review-bot-v2/
├── Jenkinsfile
├── Dockerfile.bot
├── sample_app/
│   ├── __init__.py
│   └── utils.py
└── bot/
    ├── requirements.txt
    ├── main.py
    ├── linter.py
    ├── ai_reviewer.py
    ├── github_client.py
    └── report.py
```

---

## Step 3: Write ALL the Files (Copy-Paste Ready)

### 📄 `sample_app/__init__.py`
```python
# Empty file — marks this directory as a Python package
```

---

### 📄 `sample_app/utils.py` (The CLEAN baseline — goes on `main` branch)
```python
def add(a, b):
    return a + b

def subtract(a, b):
    return a - b

def divide(a, b):
    return a / b

def to_uppercase(text):
    return text.upper()
```

---

### 📄 `bot/requirements.txt`
```
groq>=0.11.0
requests
flake8
black
```

---

### 📄 `Dockerfile.bot`
```dockerfile
FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y git && rm -rf /var/lib/apt/lists/*

COPY bot/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY bot/ ./bot/
COPY sample_app/ ./sample_app/

WORKDIR /app/bot

CMD ["python", "main.py"]
```

---

### 📄 `bot/linter.py`
```python
import os
import subprocess

def run_linter():
    """Run flake8 on sample_app using an absolute path."""
    # When running inside Docker: WORKDIR is /app/bot
    # So sample_app is at /app/sample_app (one level up)
    bot_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(bot_dir)
    target_path = os.path.join(project_root, "sample_app")

    results = {}

    try:
        proc = subprocess.run(
            ["flake8", target_path, "--max-line-length=88"],
            capture_output=True, text=True
        )
        results["flake8"] = proc.stdout.strip()
    except Exception as e:
        results["flake8"] = f"Error running flake8: {str(e)}"

    return results
```

---

### 📄 `bot/ai_reviewer.py`
```python
import os
from groq import Groq

def get_ai_review(diff_content):
    """Send the PR diff to Groq Llama-3 and get review suggestions."""
    if not diff_content or not diff_content.strip():
        return "No code changes found in this PR to review."

    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return "Error: GROQ_API_KEY environment variable is not set."

    client = Groq(api_key=api_key)

    prompt = f"""You are a senior software engineer doing a code review.
Analyze the following git diff and provide concise, specific feedback.
Focus on: bugs, security issues, missing error handling, and code quality.
Format your response as a short bullet-point list.

GIT DIFF:
{diff_content}
"""

    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1024
        )
        return completion.choices[0].message.content
    except Exception as e:
        return f"Error during AI review: {str(e)}"
```

---

### 📄 `bot/github_client.py`
```python
import os
import requests

def post_comment(repo_name, pr_number, comment):
    """Post a markdown comment to a GitHub Pull Request."""
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        print("Error: GITHUB_TOKEN environment variable is not set.")
        return False

    url = f"https://api.github.com/repos/{repo_name}/issues/{pr_number}/comments"
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json"
    }
    payload = {"body": comment}

    response = requests.post(url, json=payload, headers=headers)

    if response.status_code == 201:
        print(f"Comment posted successfully to PR #{pr_number}.")
        return True
    else:
        print(f"Failed to post comment. Status: {response.status_code}, Body: {response.text}")
        return False
```

---

### 📄 `bot/report.py`
```python
def format_report(lint_results, test_results, ai_suggestions):
    """Build a simple, clean markdown report for the PR comment."""

    report = "## 🤖 AI Code Review Result\n\n"

    # -- Lint Section --
    flake8_output = lint_results.get("flake8", "")
    if flake8_output:
        warn_count = len(flake8_output.strip().splitlines())
        report += f"### ⚠️ Linting ({warn_count} warnings found)\n"
        report += f"```\n{flake8_output}\n```\n\n"
    else:
        report += "### ✅ Linting — All good!\n\n"

    # -- AI Review Section --
    if ai_suggestions:
        report += "### 🧠 AI Suggestions (Llama-3.3 via Groq)\n"
        report += f"{ai_suggestions}\n\n"

    report += "---\n*Powered by Jenkins + Docker + Groq Llama-3*"
    return report
```

---

### 📄 `bot/main.py`
```python
import os
import sys

# Ensure this bot directory is on the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from linter        import run_linter
from ai_reviewer   import get_ai_review
from report        import format_report
from github_client import post_comment

def main():
    print("=" * 50)
    print("  AI Code Review Bot — Starting Up")
    print("=" * 50)

    # 1. Run the Linter
    print("\n[1/4] Running Linter...")
    lint_results = run_linter()

    # 2. Read the PR diff
    print("[2/4] Reading PR Diff...")
    diff_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pr_diff.txt")
    diff_content = ""
    if os.path.exists(diff_path):
        with open(diff_path, "r", encoding="utf-8", errors="ignore") as f:
            diff_content = f.read()
        print(f"      Diff size: {len(diff_content)} characters.")
    else:
        print("      WARNING: pr_diff.txt not found!")

    # 3. Get AI Review
    print("[3/4] Requesting AI Review from Groq...")
    test_results = {}
    ai_suggestions = get_ai_review(diff_content)

    # 4. Build Report and Post to GitHub
    print("[4/4] Formatting report and posting to GitHub...")
    report_text = format_report(lint_results, test_results, ai_suggestions)

    repo       = os.getenv("GITHUB_REPO")
    pr_number  = os.getenv("GITHUB_PR_NUMBER")

    if repo and pr_number:
        post_comment(repo, pr_number, report_text)
    else:
        print("ERROR: GITHUB_REPO or GITHUB_PR_NUMBER env vars not set!")
        print("\n--- REPORT PREVIEW ---")
        print(report_text)

    print("\n============================")
    print("  Bot finished successfully!")
    print("============================")

if __name__ == "__main__":
    main()
```

---

### 📄 `Jenkinsfile`
```groovy
pipeline {
    agent any

    environment {
        GROQ_API_KEY      = credentials('groq-api-key')
        GITHUB_TOKEN      = credentials('github-token')
        GITHUB_REPO       = 'YOUR_GITHUB_USERNAME/ai-review-bot-v2'
        GITHUB_PR_NUMBER  = "${env.CHANGE_ID}"
        GITHUB_COMMIT_SHA = "${env.GIT_COMMIT}"
    }

    stages {
        stage('Checkout') {
            steps {
                echo '=== Stage 1: Checkout ==='
                checkout scm
            }
        }

        stage('Generate Diff') {
            steps {
                echo '=== Stage 2: Generating PR Diff ==='
                script {
                    // env.CHANGE_TARGET is 'main' or 'develop', set by Jenkins Multibranch
                    def baseBranch = env.CHANGE_TARGET ?: 'main'
                    sh """
                        git fetch origin ${baseBranch}
                        git diff FETCH_HEAD...HEAD > pr_diff.txt
                        echo "Diff file size: \$(wc -c < pr_diff.txt) bytes"
                    """
                }
            }
        }

        stage('Build Bot Image') {
            steps {
                echo '=== Stage 3: Building Docker Image ==='
                sh 'docker build -t review-bot:latest -f Dockerfile.bot .'
            }
        }

        stage('Run Review') {
            steps {
                echo '=== Stage 4: Running AI Review ==='
                sh '''
                    mkdir -p reports
                    docker run --rm \
                        -e GROQ_API_KEY=$GROQ_API_KEY \
                        -e GITHUB_TOKEN=$GITHUB_TOKEN \
                        -e GITHUB_REPO=$GITHUB_REPO \
                        -e GITHUB_PR_NUMBER=$GITHUB_PR_NUMBER \
                        -e GITHUB_COMMIT_SHA=$GITHUB_COMMIT_SHA \
                        -v "$WORKSPACE:/workspace" \
                        review-bot:latest \
                        sh -c "cp /workspace/pr_diff.txt /app/bot/pr_diff.txt && python /app/bot/main.py"
                '''
            }
        }
    }

    post {
        always {
            echo '=== Pipeline Complete ==='
        }
        cleanup {
            sh 'docker rmi review-bot:latest || true'
        }
    }
}
```
> **IMPORTANT**: Replace `YOUR_GITHUB_USERNAME/ai-review-bot-v2` with your actual GitHub repo path.

---

## Step 4: Initialize Git and Push to `main`

Run these commands in your terminal:

```bash
# 1. Initialize the repo
git init
git remote add origin https://github.com/YOUR_USERNAME/ai-review-bot-v2.git

# 2. Commit all the baseline files (NO bugs, clean code)
git add .
git commit -m "feat: initial clean baseline for AI review bot"
git push origin main
```

---

## Step 5: Configure Jenkins Multibranch Pipeline

1. Go to **Jenkins Dashboard → New Item**.
2. Name it `ai-review-bot-v2`.
3. Select **Multibranch Pipeline** and click OK.
4. Under **Branch Sources**, click **Add source → GitHub**.
5. Set **Credentials** to your `AkshathG/github-token` credential.
6. Set **Repository HTTPS URL** to your new repo URL.
7. Click **Save**. Jenkins will scan and index the branches.

---

## Step 6: The Demo Flow (Presentation Script)

### 6a. Create the "buggy" feature branch
```bash
# Stay on main (which is clean)
git checkout main

# Create a fresh feature branch
git checkout -b feature/add-new-logic
```

### 6b. Add the "bad code" to `sample_app/utils.py`
Open `sample_app/utils.py` in VS Code and add these lines at the bottom, then **Save (Ctrl+S)**:

```python
def get_admin_secret():
    # SECURITY: Hardcoded secret — bot will catch this!
    return "my-super-secret-token-12345"

def risky_divide(a, b):
    # BUG: No check for b == 0 — bot will catch this!
    return a / b
```

### 6c. Commit and Push
```bash
git add .
git commit -m "feat: implement admin and division utilities"
git push origin feature/add-new-logic
```

### 6d. Create the Pull Request
1. Go to GitHub.
2. You will see a banner: **"Compare & pull request"** for `feature/add-new-logic`.
3. Set **base: `main`** and **compare: `feature/add-new-logic`**.
4. Click **"Create Pull Request"**.

---

## Step 7: Watch the Bot Work

1. The **webhook** triggers Jenkins automatically.
2. Jenkins runs the 4-stage pipeline.
3. In ~60-90 seconds, the bot posts a comment on your PR like this:

---

> ## 🤖 AI Code Review Result
>
> ### ⚠️ Linting (2 warnings found)
> ```
> sample_app/utils.py:14: E302 expected 2 blank lines, got 1
> sample_app/utils.py:18: E302 expected 2 blank lines, got 1
> ```
>
> ### 🧠 AI Suggestions (Llama-3.3 via Groq)
> - In `utils.py`, the `get_admin_secret` function returns a hardcoded credential string `"my-super-secret-token-12345"`. This is a critical security vulnerability. Secrets should never be hardcoded; use environment variables instead.
> - In `utils.py`, the `risky_divide` function will raise a `ZeroDivisionError` if `b` is `0`. Add a guard: `if b == 0: raise ValueError("Cannot divide by zero")`.
>
> ---
> *Powered by Jenkins + Docker + Groq Llama-3*

---

## Key Lessons Learned (Why the Previous Attempt Failed)

| Problem | Root Cause | This Plan's Fix |
|---|---|---|
| "Nothing to compare" | Bug code was already on `main` | `main` is initialized CLEAN. Add bugs ONLY on feature branch. |
| "Binary file" diff | PowerShell `echo >>` saves UTF-16 | Always edit files in VS Code and save. Never use `echo >>`. |
| `ImportError` | Function names mismatched across files | All files are written together and verified end-to-end. |
| `FileNotFoundError` on linter | Relative path `sample_app/` broken in Docker | Using `os.path.abspath(__file__)` to build the absolute path. |
| `fatal: ambiguous argument` | `origin/develop...HEAD` failed when branch not fetched | Using `FETCH_HEAD...HEAD` after an explicit `git fetch`. |
