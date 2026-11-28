"""TU manejo de secretos (tarea 5a). Un secreto no se escribe en el código."""
import os

from django.core.exceptions import ImproperlyConfigured

# The marker that .env.example uses: it means "nobody filled this in".
PLACEHOLDER = "CHANGE-ME"


def payment_key():
    """Return the payment provider key from the PAYMENT_API_KEY environment variable.

    It fails with a clear message when the variable is missing, empty or still the placeholder.
    """
    key = os.environ.get("PAYMENT_API_KEY", "").strip()
    if not key or key == PLACEHOLDER:
        raise ImproperlyConfigured(
            "Falta PAYMENT_API_KEY: copia .env.example a .env, escribe ahí la clave real del proveedor "
            "y carga el .env en el entorno antes de arrancar."
        )
    return key
