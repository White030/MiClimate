"""Check direct requests and every HTTP redirect before sending."""
from urllib.parse import urlsplit


def safe(url, domain):
    raw = str(url)
    parsed = urlsplit(raw)
    host = parsed.hostname or ""
    if (parsed.scheme != "https" or parsed.username is not None
            or parsed.password is not None or parsed.port not in (None, 443)
            or "\\" in raw or any(ord(c) <= 32 for c in raw)
            or not (host == domain or host.endswith("." + domain))):
        raise ValueError("Unexpected service URL")
    return url


async def restrict(request, handler):
    for domain in ("account.xiaomi.com", "api.io.mi.com"):
        try:
            safe(request.url, domain)
        except ValueError:
            continue
        return await handler(request)
    raise ValueError("Unexpected service URL")
