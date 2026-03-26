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
