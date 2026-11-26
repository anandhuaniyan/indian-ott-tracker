"""Credential-safe logging at record creation, including future handlers/child loggers."""
import logging
import posixpath
import re
import traceback
from urllib.parse import unquote, urlsplit

# Withhold the whole diagnostic rather than guessing where a credential ends.
_SENSITIVE = re.compile(
    r"(?:graph\.facebook\.com|facebook\.com/.*/dialog/oauth|"
    r"\b(?:authorization|cookie|set-cookie|access_token|input_token|client_secret|"
    r"fb_exchange_token|authorization_code|oauth_state|code|state|secret)"
    r"(?:['\"\s:=]|%3[dD]))", re.I)


def is_oauth_callback(value):
    value = str(value)
    for _ in range(3):
        decoded = unquote(value)
        if decoded == value:
            break
        value = decoded
    try:
        path = urlsplit(value).path
    except ValueError:
        path = value.split("?", 1)[0]
    path = posixpath.normpath("/" + path.lstrip("/")).casefold()
    return "/instagram/callback" in path or ("instagram" in value.casefold() and "callback" in value.casefold())


def sanitize_record(record):
    if record.name == "uvicorn.access" and isinstance(record.args, tuple) and len(record.args) == 5:
        args = list(record.args)
        path = str(args[2])
        args[2] = "/api/v1/instagram/callback?[REDACTED]" if is_oauth_callback(path) else path.split("?", 1)[0]
        record.args = tuple(args)
    try:
        message = record.getMessage()
        exception = "".join(traceback.format_exception(*record.exc_info)) if record.exc_info else ""
    except Exception:
        message, exception = "secret=unformattable diagnostic", ""
    if (_SENSITIVE.search(message) or _SENSITIVE.search(exception)
            or is_oauth_callback(message) or is_oauth_callback(exception)):
        # Keep safe callback method/path/status records; no arguments can contain
        # attacker-controlled address/version strings or secret values.
        if record.name == "uvicorn.access" and isinstance(record.args, tuple) and len(record.args) == 5:
            status = record.args[4]
            record.msg = "OAuth callback response status=%s"
            record.args = (status if isinstance(status, int) else "unknown",)
        else:
            record.msg = "Sensitive HTTP diagnostic withheld"
            record.args = ()
        record.exc_info = None
        record.exc_text = None
        record.stack_info = None
    return record


class OAuthLogFilter(logging.Filter):
    def filter(self, record):
        sanitize_record(record)
        return True


def install_oauth_log_filters():
    factory = logging.getLogRecordFactory()
    if getattr(factory, "_ott_oauth_safe", False):
        return

    def safe_factory(*args, **kwargs):
        return sanitize_record(factory(*args, **kwargs))

    safe_factory._ott_oauth_safe = True
    logging.setLogRecordFactory(safe_factory)
    # Also handles pre-created/replayed records reaching currently installed handlers.
    for name in ("uvicorn.access", "uvicorn.error", "httpx", "httpcore", "app.services.instagram.client"):
        logging.getLogger(name).addFilter(OAuthLogFilter())
    for handler in logging.getLogger().handlers:
        handler.addFilter(OAuthLogFilter())
