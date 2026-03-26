def add(a, b):
    return a + b


def subtract(a, b):
    return a - b


def divide(a, b):
    return a / b


def to_uppercase(text):
    return text.upper()


def get_admin_secret():
    # SECURITY: Hardcoded secret — bot will catch this!
    return "my-super-secret-token-12345"


def risky_divide(a, b):
    # BUG: No check for b == 0 — bot will catch this!
    return a / b
