"""Cierre de prueba de 7 días de la DEMO (puerta de arranque).

La demo de Restaurante Pro incluye TODAS las funciones de la versión
completa, con una única diferencia: dura 7 días por PC. La verificación se
hace ANTES de abrir cualquier interfaz (ni siquiera la base de datos se crea
si la prueba venció) usando la misma seguridad por HWID de ABCell Pro Demo:

- `trial.Trial.require_active()` comprueba el registro firmado (HMAC), la
  huella de hardware, la inscripción de la PC y el reloj.
- Si la prueba venció o el registro no es válido, la aplicación NO arranca:
  se muestra el mensaje de prueba concluida con el contacto del desarrollador
  (Nathanael Pacheco · WhatsApp 9861107921) y se sale con código 1.

La inscripción de la PC se guarda en TRES lugares, para que borrar carpetas
no reinicie la prueba:
1. `%LOCALAPPDATA%\\RestauranteProDemo7Dias\\enrollment.json` (perfil).
2. Registro de Windows `HKCU\\Software\\RestaurantePro\\RestauranteProDemo7Dias`.
3. Copia oculta junto a los datos: `data\\.restpro_enroll.json`.
4. Copia adicional en `%APPDATA%\\RestauranteProDemo\\enrollment.json`.

Modo diagnóstico (CI/smoke, jamás producción): `RESTPRO_SMOKE` o
`RESTPRO_SKIP_LOGIN=1` omiten la puerta para poder empaquetar y probar la
interfaz sin iniciar una prueba en el equipo de compilación.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

from trial import CONTACT_LINE, CONTACT_NAME, CONTACT_WHATSAPP, Trial, TrialBlocked

TRIAL_DAYS = 7

def is_diagnostic_mode() -> bool:
    """True en CI/smoke: no iniciar ni verificar la prueba en el runner."""
    return bool(os.environ.get("RESTPRO_SMOKE")) \
        or os.environ.get("RESTPRO_SKIP_LOGIN") == "1"


def roaming_enrollment_path() -> Path:
    """Copia de inscripción adicional en %APPDATA% (Roaming)."""
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming")
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    return base / "RestauranteProDemo" / "enrollment.json"


def create_trial() -> Trial:
    """Crea la prueba configurada para las rutas portables de Restaurante Pro.

    `data_check` apunta a la base de datos: si la BD ya existe y falta el
    registro de la prueba, NO se concede una prueba nueva (se borró el
    registro, no la obligación). La inscripción además se replica en la
    carpeta de datos (oculta) y en %APPDATA%.
    """
    from app.core.paths import database_path, data_dir

    extra_data = data_dir() / ".restpro_enroll.json"
    return Trial(
        data_check=database_path(),
        enrollment_extra=[extra_data, roaming_enrollment_path()],
    )


def expired_message(detail: str) -> str:
    """Mensaje completo para cualquier bloqueo, con el contacto incluido."""
    return (
        f"{detail}\n\n"
        f"— {CONTACT_LINE}\n\n"
        "Esta demo incluye todas las funciones y dura 7 días por PC. "
        "Tus datos no se han borrado."
    )


def enforce_before_start() -> tuple[bool, Trial | None]:
    """Puerta de arranque de la demo. Devuelve (ok, trial).

    - ok=False: la prueba venció o el registro no es válido → el llamador
      muestra el mensaje y CIERRA la aplicación sin abrir la interfaz.
    - ok=True: devuelve la prueba activa para monitorearla en la interfaz.
    """
    if is_diagnostic_mode():
        return True, None
    trial = create_trial()
    try:
        trial.require_active()
    except TrialBlocked as exc:
        _show_blocked_dialog(exc)
        return False, None
    return True, trial


def _show_blocked_dialog(exc: TrialBlocked) -> None:
    """Mensaje de prueba concluida (no arranca la aplicación)."""
    try:
        from PySide6.QtWidgets import QApplication, QMessageBox

        if QApplication.instance() is None:
            QApplication([])
        QMessageBox.warning(
            None,
            "Restaurante Pro Demo — Prueba vencida",
            expired_message(str(exc)),
        )
    except Exception:  # noqa: BLE001 — sin Qt, avisar por consola
        print("=" * 60)
        print("RESTAURANTE PRO DEMO — PRUEBA VENCIDA")
        print(expired_message(str(exc)))
        print("=" * 60)
