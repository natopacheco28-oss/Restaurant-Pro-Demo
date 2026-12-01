"""Cierre de prueba de la demo: diagnóstico, mensajes y configuración."""
from pathlib import Path
import tempfile
import unittest

from trial import CONTACT_NAME, CONTACT_WHATSAPP, TrialBlocked

from app.core.demo_trial import (
    expired_message,
    is_diagnostic_mode,
    roaming_enrollment_path,
    TRIAL_DAYS,
)
from app.version import APP_IS_DEMO, APP_NAME, APP_TRIAL_DAYS


class DemoGateTests(unittest.TestCase):
    def test_branding_is_demo(self):
        self.assertEqual(APP_NAME, "Restaurante Pro Demo")
        self.assertTrue(APP_IS_DEMO)
        self.assertEqual(APP_TRIAL_DAYS, 7)
        self.assertEqual(TRIAL_DAYS, 7)

    def test_contact_constants(self):
        self.assertEqual(CONTACT_NAME, "Nathanael Pacheco")
        self.assertEqual(CONTACT_WHATSAPP, "9861107921")

    def test_expired_message_includes_contact(self):
        message = expired_message("Tu prueba gratis ha concluido.")
        self.assertIn("Tu prueba gratis ha concluido.", message)
        self.assertIn(CONTACT_NAME, message)
        self.assertIn(CONTACT_WHATSAPP, message)
        self.assertIn("Tus datos no se han borrado.", message)

    def test_diagnostic_mode_bypasses_gate(self):
        import os

        old = {k: os.environ.get(k) for k in ("RESTPRO_SMOKE", "RESTPRO_SKIP_LOGIN")}
        try:
            os.environ.pop("RESTPRO_SMOKE", None)
            os.environ.pop("RESTPRO_SKIP_LOGIN", None)
            self.assertFalse(is_diagnostic_mode())
            os.environ["RESTPRO_SKIP_LOGIN"] = "1"
            self.assertTrue(is_diagnostic_mode())
            os.environ.pop("RESTPRO_SKIP_LOGIN", None)
            os.environ["RESTPRO_SMOKE"] = "/tmp/captura.png"
            self.assertTrue(is_diagnostic_mode())
        finally:
            for key, value in old.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value

    def test_roaming_enrollment_path_is_outside_program_folder(self):
        path = roaming_enrollment_path()
        self.assertIn("RestauranteProDemo", str(path))
        self.assertEqual(path.name, "enrollment.json")

    def test_enforce_blocks_expired_trial(self):
        """Con la prueba vencida, la puerta bloquea el arranque de la app."""
        from unittest.mock import patch

        import app.core.demo_trial as gate
        from trial import FileRecord

        shown = {}

        def fake_dialog(exc):
            shown["message"] = str(exc)

        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)

        def fake_trial_factory():
            fake_trial = _original_create_trial()
            # Almacenes aislados (memoria/temporal), HWID y reloj de prueba.
            fake_trial.records = [FileRecord(root / "trial.json")]
            fake_trial.enrollment_records = [FileRecord(root / "enrollment.json")]
            fake_trial.hwid_fn = lambda: "hwid-pc"
            fake_trial.clock = clock
            return fake_trial

        _original_create_trial = gate.create_trial
        clock = lambda: 1800000000  # noqa: E731
        with patch.object(gate, "create_trial", fake_trial_factory), \
                patch.object(gate, "_show_blocked_dialog", side_effect=fake_dialog):
            ok, trial = gate.enforce_before_start()
            self.assertTrue(ok)
            self.assertIsNotNone(trial)
        self.assertNotIn("message", shown)   # prueba recién iniciada: sin bloqueo

        # Pasados 7 días, la puerta impide el arranque y muestra el contacto.
        clock = lambda: 1800000000 + gate.TRIAL_DAYS * 86400 + 10  # noqa: E731
        with patch.object(gate, "create_trial", fake_trial_factory), \
                patch.object(gate, "_show_blocked_dialog", side_effect=fake_dialog):
            ok, trial = gate.enforce_before_start()
            self.assertFalse(ok)
            self.assertIsNone(trial)
        self.assertIn("ha concluido", shown["message"])
        self.assertIn(CONTACT_NAME, shown["message"])
        self.assertIn(CONTACT_WHATSAPP, shown["message"])


if __name__ == "__main__":
    unittest.main()
