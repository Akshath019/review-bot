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
