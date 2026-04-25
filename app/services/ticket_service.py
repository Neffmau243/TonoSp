from secrets import token_urlsafe


def generate_ticket_code() -> str:
    return token_urlsafe(12)
