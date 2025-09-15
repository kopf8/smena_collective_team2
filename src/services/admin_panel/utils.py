import secrets
import string


def generate_unique_invite_code(length: int = 8) -> str:
    """Генерирует уникальный invite-код."""
    alphabet = string.ascii_letters + string.digits
    return ''.join(
        secrets.choice(alphabet)
        for _ in range(length)
    )
