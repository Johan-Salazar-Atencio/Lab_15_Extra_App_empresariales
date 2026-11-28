"""Clave del proveedor de pagos, escrita por la IA («para que funcione sin configurar nada»). Revísala.

Corregida: la clave ya no vive en el código, se lee del entorno.
"""
import os

from django.core.exceptions import ImproperlyConfigured

PLACEHOLDER = "CHANGE-ME"  # the marker that .env.example uses


def payment_key():
    key = os.environ.get("PAYMENT_API_KEY", "").strip()
    if not key or key == PLACEHOLDER:
        raise ImproperlyConfigured("Falta PAYMENT_API_KEY: configúrala en el entorno (ver .env.example).")
    return key
