from uuid import uuid4


def generate_unique_email():
    return f"qa_{uuid4().hex}@example.com"
