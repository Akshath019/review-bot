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

    repo      = os.getenv("GITHUB_REPO")
    pr_number = os.getenv("GITHUB_PR_NUMBER")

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
