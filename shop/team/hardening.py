"""TUS ajustes de producción (tarea 5b): HTTPS, cookies, hosts y clave."""
from django.core.exceptions import ImproperlyConfigured

MIN_KEY_LENGTH = 32
ONE_YEAR = 31536000  # seconds


def production_settings(env):
    """Build the production settings from the environment (a dict). Nothing secret lives in the code."""
    key = env.get("DJANGO_SECRET_KEY", "")
    if len(key) < MIN_KEY_LENGTH or key.startswith("dev-"):
        raise ImproperlyConfigured(
            "DJANGO_SECRET_KEY debe venir del entorno, tener al menos 32 caracteres y no ser la clave de desarrollo."
        )
    hosts = [h.strip() for h in env.get("DJANGO_ALLOWED_HOSTS", "").split(",") if h.strip()]
    if not hosts or "*" in hosts:
        raise ImproperlyConfigured("DJANGO_ALLOWED_HOSTS debe listar los dominios reales, sin comodín.")
    return {
        "DEBUG": False,  # no stack traces or settings shown to the visitor
        "SECRET_KEY": key,
        "ALLOWED_HOSTS": hosts,  # blocks Host-header attacks
        "SECURE_SSL_REDIRECT": True,  # plain HTTP is redirected to HTTPS
        "SECURE_PROXY_SSL_HEADER": ("HTTP_X_FORWARDED_PROTO", "https"),  # TLS ends at the proxy in front
        "SESSION_COOKIE_SECURE": True,  # the session cookie never travels over HTTP
        "CSRF_COOKIE_SECURE": True,  # the CSRF cookie never travels over HTTP
        "SECURE_HSTS_SECONDS": ONE_YEAR,  # the browser insists on HTTPS for a year
        "SECURE_CONTENT_TYPE_NOSNIFF": True,  # the browser does not guess content types
    }
