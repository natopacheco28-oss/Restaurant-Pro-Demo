"""Metadatos de la aplicación (versión, marca de demo y contacto)."""

APP_NAME = "Restaurante Pro Demo"
APP_VERSION = "1.16.0"
APP_DESCRIPTION = "Punto de venta y administración para restaurantes (Demo 7 días)"
APP_DESCRIPTION_FULL = "Punto de venta y administración para restaurantes"

# --- Demo -----------------------------------------------------------------
# La demo incluye TODAS las funciones de la versión completa y dura 7 días
# por PC (vinculada al hardware, ver trial.py y app/core/demo_trial.py).
APP_IS_DEMO = True
APP_TRIAL_DAYS = 7

# Contacto del desarrollador (aparece en la demo: login, Ayuda y bloqueos).
# La fuente canónica es trial.py (mismo módulo que aplica la prueba).
DEMO_CONTACT_NAME = "Nathanael Pacheco"
DEMO_CONTACT_WHATSAPP = "9861107921"


def demo_contact_line() -> str:
    return (f"Para solicitar la versión completa contacta al desarrollador: "
            f"{DEMO_CONTACT_NAME} · WhatsApp {DEMO_CONTACT_WHATSAPP}.")
