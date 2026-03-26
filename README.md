# 🤖 AI Code Review Bot

Automated CI/CD pipeline that uses **Jenkins + Docker + Groq (Llama-3.3-70b)** to review Pull Requests and post AI-powered feedback as GitHub comments — automatically, on every PR.

---

## 🏗️ Architecture

```
GitHub PR → Webhook → Jenkins (Windows) → Docker Container → Groq AI → GitHub PR Comment
```

| Component | Role |
|---|---|
| **Jenkins** | Orchestrates the pipeline (Windows-native, not Docker) |
| **Docker** | Runs the Python review bot in isolation |
| **Groq / Llama-3.3-70b** | AI that reviews the code diff |
| **Flake8** | Static linter for Python style issues |
| **GitHub API** | Posts the review comment back on the PR |

---

## 📁 Project Structure

```
review-bot/
├── Jenkinsfile           ← 4-stage CI/CD pipeline
├── Dockerfile.bot        ← Docker image for the Python bot
├── sample_app/
│   ├── __init__.py
│   └── utils.py          ← The app being reviewed (clean on main)
└── bot/
    ├── requirements.txt
    ├── main.py           ← Orchestrator
    ├── linter.py         ← Runs flake8
    ├── ai_reviewer.py    ← Calls Groq API
    ├── github_client.py  ← Posts PR comment
    └── report.py         ← Formats markdown report
```

---

## 🎬 PRESENTATION DEMO — Step by Step

> **Starting condition**: Only `main` branch exists. `utils.py` is clean. Jenkins is running. Docker is running.

---

### ✅ Step 1 — Confirm you are on main and it's clean

```bash
git checkout main
git status
```
Expected output: `nothing to commit, working tree clean`

---

### ✅ Step 2 — Create the feature branch

```bash
git checkout -b feature/add-new-logic
```

You are now on the feature branch. Main is untouched.

---

### ✅ Step 3 — Add buggy code to `sample_app/utils.py`

Open `sample_app/utils.py` in VS Code and **append** these lines at the bottom, then **Save (Ctrl+S)**:

```python
def get_admin_secret():
    # SECURITY: Hardcoded secret — bot will catch this!
    return "my-super-secret-token-12345"


def risky_divide(a, b):
    # BUG: No check for b == 0 — bot will catch this!
    return a / b
```

> ⚠️ Always edit in VS Code. Never use PowerShell `echo >>` (it saves as UTF-16 which breaks the diff).

---

### ✅ Step 4 — Commit and push the feature branch

```bash
git add .
git commit -m "feat: implement admin and division utilities"
git push origin feature/add-new-logic
```

---

### ✅ Step 5 — Create the Pull Request on GitHub

1. Go to 👉 `https://github.com/Akshath019/review-bot`
2. Click **"Compare & pull request"** (banner appears automatically)
3. Confirm: **base: `main`** ← compare: `feature/add-new-logic`
4. Click **"Create Pull Request"**

---

### ✅ Step 6 — Watch Jenkins trigger automatically

1. The webhook fires → Jenkins picks it up in seconds
2. Jenkins runs **4 stages**:
   - `Checkout` → Pulls the PR branch
   - `Generate Diff` → `git diff FETCH_HEAD...HEAD > pr_diff.txt`
   - `Build Bot Image` → `docker build -t review-bot:latest -f Dockerfile.bot .`
   - `Run Review` → Docker container runs, Groq reviews, comment is posted
3. In **~60–90 seconds**, check the PR on GitHub — the bot has commented ✅

---

### 🎯 Expected Bot Output on the PR

```
## 🤖 AI Code Review Result

### ⚠️ Linting (1 warnings found)
/app/sample_app/utils.py:16:1: E302 expected 2 blank lines, found 1

### 🧠 AI Suggestions (Llama-3.3 via Groq)
- `get_admin_secret` hardcodes a sensitive token — critical security risk. Use env vars.
- `risky_divide` will raise ZeroDivisionError when b=0 — add a guard.

---
*Powered by Jenkins + Docker + Groq Llama-3*
```

---

## 🔄 Reset After Demo (to repeat the demo)

```bash
# Delete the feature branch locally
git checkout main
git branch -D feature/add-new-logic

# Delete the feature branch on GitHub
git push origin --delete feature/add-new-logic

# Restore utils.py to clean state (if needed)
git checkout -- sample_app/utils.py
```

Now you're back to the starting condition. Repeat from Step 2.

---

## 🔧 Troubleshooting

| Issue | Fix |
|---|---|
| Jenkins not triggered | Check GitHub webhook is set to `http://<jenkins-ip>:8080/github-webhook/` |
| Empty diff / "nothing to review" | Make sure bugs were added AFTER creating feature branch |
| Docker build fails | Ensure Docker Desktop is running |
| `groq-api-key` error | Verify credential exists in Jenkins → Manage Jenkins → Credentials |
| Bot can't post comment | Verify `github-token` credential has `repo` scope on GitHub |
