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
