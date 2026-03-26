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
