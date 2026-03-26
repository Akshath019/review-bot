# AI Code Review Bot

An automated CI/CD pipeline that uses Jenkins + Docker + Groq (Llama-3.3) to review Pull Requests and post AI-powered feedback as GitHub comments.

---

## Architecture

```
GitHub PR → Webhook → Jenkins (Windows-native) → Docker Container (Python bot) → GitHub PR Comment
```

- **Jenkins**: Windows-native (not Docker)
- **Docker**: Only runs the Python review bot container
- **Groq**: Llama-3.3-70b-versatile for AI suggestions
- **Flake8**: Static linting on changed files

---

## What You Need To Do (Step-by-Step)

### ✅ Step 1: Push the Code to GitHub

Open a terminal in `d:\01Engg\06\DevOps\PJKT` and run:

```bash
git init
git remote add origin https://github.com/Akshath019/review-bot.git
git add .
git commit -m "feat: initial clean baseline for AI review bot"
git branch -M main
git push -u origin main
```

> ⚠️ This pushes the **clean, bug-free** baseline to `main`. Do NOT add any buggy code yet.

---

### ✅ Step 2: Verify Jenkins Credentials Exist

Make sure these two credentials are already in Jenkins (you said they are):
- `groq-api-key`
- `github-token`

If not, go to **Jenkins → Manage Jenkins → Credentials** and add them as **Secret text**.

---

### ✅ Step 3: Create the Jenkins Multibranch Pipeline

1. Go to **Jenkins Dashboard → New Item**
2. Name it: `review-bot`
3. Select **Multibranch Pipeline** → Click **OK**
4. Under **Branch Sources** → Click **Add source → GitHub**
5. Set **Credentials** to your `github-token` credential
6. Set **Repository HTTPS URL**: `https://github.com/Akshath019/review-bot.git`
7. Click **Save** → Jenkins will scan and index branches

---

### ✅ Step 4: Configure the GitHub Webhook

In your GitHub repo (`Akshath019/review-bot`):
1. Go to **Settings → Webhooks → Add webhook**
2. **Payload URL**: `http://<your-jenkins-ip>:8080/github-webhook/`
3. **Content type**: `application/json`
4. **Events**: Select **"Pull requests"** (and optionally "Pushes")
5. Click **Add webhook**

---

### ✅ Step 5: The Demo — Create a Buggy PR

#### 5a. Create a feature branch
```bash
git checkout main
git checkout -b feature/add-new-logic
```

#### 5b. Add buggy code to `sample_app/utils.py`
Open the file in VS Code and **append** these lines at the bottom (use VS Code, NOT PowerShell echo):

```python
def get_admin_secret():
    # SECURITY: Hardcoded secret — bot will catch this!
    return "my-super-secret-token-12345"

def risky_divide(a, b):
    # BUG: No check for b == 0 — bot will catch this!
    return a / b
```

#### 5c. Commit and push
```bash
git add .
git commit -m "feat: implement admin and division utilities"
git push origin feature/add-new-logic
```

#### 5d. Create the Pull Request on GitHub
1. Go to `https://github.com/Akshath019/review-bot`
2. Click **"Compare & pull request"** for `feature/add-new-logic`
3. Set **base: `main`** ← compare: `feature/add-new-logic`
4. Click **Create Pull Request**

---

### ✅ Step 6: Watch It Work

1. The webhook fires → Jenkins picks it up automatically
2. Jenkins runs 4 stages: Checkout → Generate Diff → Build Docker Image → Run Review
3. In ~60–90 seconds, the bot posts a comment on your PR like:

```
## 🤖 AI Code Review Result

### ⚠️ Linting (2 warnings found)
```
sample_app/utils.py:14: E302 expected 2 blank lines, got 1
sample_app/utils.py:18: E302 expected 2 blank lines, got 1
```

### 🧠 AI Suggestions (Llama-3.3 via Groq)
- `get_admin_secret` returns a hardcoded credential — critical security vulnerability. Use env vars.
- `risky_divide` will throw ZeroDivisionError when b=0 — add a guard.

---
*Powered by Jenkins + Docker + Groq Llama-3*
```

---

## Project Structure

```
review-bot/
├── Jenkinsfile           ← CI/CD pipeline definition
├── Dockerfile.bot        ← Docker image for the Python bot
├── sample_app/
│   ├── __init__.py
│   └── utils.py          ← Clean baseline code (bugs added on feature branch)
└── bot/
    ├── requirements.txt
    ├── main.py           ← Entry point (orchestrates everything)
    ├── linter.py         ← Runs flake8
    ├── ai_reviewer.py    ← Calls Groq API
    ├── github_client.py  ← Posts PR comment via GitHub API
    └── report.py         ← Formats the markdown report
```

---

## Troubleshooting

| Issue | Fix |
|---|---|
| Empty diff | Ensure `main` is clean BEFORE adding bugs. Only add bugs on the feature branch. |
| Binary file diff | Always edit files in VS Code. Never use PowerShell `echo >>`. |
| `ImportError` in Docker | All bot files must be in `bot/` directory together |
| `FileNotFoundError` on linter | Already fixed — `linter.py` uses `os.path.abspath(__file__)` |
| `fatal: ambiguous argument` | Already fixed — Jenkinsfile uses `FETCH_HEAD...HEAD` |
