"""Prueba de 7 días con HWID: reloj y almacenamiento aislados, nunca del perfil real."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from trial import (CONTACT_LINE, CONTACT_NAME, CONTACT_WHATSAPP,
                   Trial, TrialBlocked, FileRecord, DURATION,
                   decode_record, encode_record)


class MemoryRecord:
    def __init__(self):
        self.raw = None

    def read(self):
        return self.raw

    def write(self, raw):
        self.raw = raw


class FullTrialTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.now = 1800000000
        self.tick = 1000
        self.hwid = "hwid-pc-ejemplo"
        self.record = FileRecord(self.root / "trial.json")
        self.enroll = FileRecord(self.root / "enrollment.json")
        self.mirror = MemoryRecord()
        self.enroll_mirror = MemoryRecord()
        self.trial = self.new_trial()

    def new_trial(self, hwid=None, data_check=None, enrollment_extra=None):
        return Trial(
            self.root, clock=lambda: self.now, monotonic=lambda: self.tick,
            records=[self.record, self.mirror], hwid_fn=lambda: (hwid or self.hwid),
            data_check=data_check,
            enrollment_records=[self.enroll, self.enroll_mirror,
                                *[FileRecord(p) for p in (enrollment_extra or [])]],
        )

    def advance(self, seconds):
        self.now += seconds
        self.tick += seconds

    def test_start_only_on_first_check_and_preserve_on_reopen(self):
        self.assertFalse((self.root / "trial.json").exists())
        first = self.trial.require_active()
        self.assertEqual(first.remaining_seconds, DURATION)
        self.assertEqual(first.days_left, 7)
        # La inscripción de la PC se escribe al primer inicio.
        self.assertTrue((self.root / "enrollment.json").exists())
        self.advance(3 * 86400)
        other = self.new_trial().require_active()
        self.assertEqual(other.started_at, first.started_at)
        self.assertEqual(other.days_left, 4)

    def test_expires_exactly_after_168_hours_while_closed(self):
        self.trial.require_active()
        self.advance(DURATION - 1)
        self.assertEqual(self.new_trial().require_active().remaining_seconds, 1)
        self.advance(1)
        with self.assertRaisesRegex(TrialBlocked, "ha concluido"):
            self.new_trial().require_active()
        self.now -= 86400
        with self.assertRaises(TrialBlocked):
            self.new_trial().require_active()

    def test_expired_message_carries_developer_contact(self):
        self.trial.require_active()
        self.advance(DURATION + 1)
        with self.assertRaises(TrialBlocked) as ctx:
            self.new_trial().require_active()
        message = str(ctx.exception)
        self.assertIn(CONTACT_NAME, message)
        self.assertIn(CONTACT_WHATSAPP, message)
        self.assertEqual(CONTACT_LINE.strip(), (
            "Para solicitar la versión completa contacta al desarrollador: "
            "Nathanael Pacheco · WhatsApp 9861107921."))

    def test_rollback_and_frozen_clock_are_blocked(self):
        self.trial.require_active()
        self.now -= 3600
        with self.assertRaisesRegex(TrialBlocked, "atraso"):
            self.trial.require_active()
        self.now += 3600
        self.tick += 600
        with self.assertRaisesRegex(TrialBlocked, "atraso"):
            self.trial.require_active()

    def test_small_clock_adjustment_does_not_extend_deadline(self):
        first = self.trial.require_active()
        self.advance(600)
        self.trial.require_active()
        self.now -= 120
        status = self.trial.require_active()
        self.assertEqual(status.expires_at, first.expires_at)
        self.assertEqual(status.remaining_seconds, DURATION - 600)

    def test_hwid_mismatch_on_existing_trial_blocks(self):
        self.trial.require_active()
        # Intentar usar la misma prueba en otra PC.
        with self.assertRaisesRegex(TrialBlocked, "otra PC"):
            self.new_trial(hwid="hwid-otra-pc").require_active()

    def test_deleting_trial_record_does_not_restart_because_enrollment_exists(self):
        first = self.trial.require_active()
        self.advance(86400)
        self.record.path.unlink()
        self.mirror.raw = None
        with self.assertRaisesRegex(TrialBlocked, "ya se inició"):
            self.new_trial().require_active()
        # La inscripción sigue intacta.
        self.assertEqual(json.loads(self.enroll.path.read_text())["record"]["hwid"], self.hwid)
        self.assertEqual(json.loads(self.enroll.path.read_text())["record"]["started_at"], first.started_at)

    def test_deleting_every_program_folder_does_not_restart_with_data_check(self):
        """El cliente borra TODA la carpeta del programa (incluida data/):
        la inscripción en el perfil sigue viva → la prueba NO se reinicia."""
        import shutil

        db = self.root / "programa" / "data" / "restaurante.db"
        db.parent.mkdir(parents=True, exist_ok=True)
        extra_data = db.parent / ".restpro_enroll.json"
        # Primer arranque (aún no hay BD: la crea la app tras pasar la puerta).
        started = self.new_trial(data_check=db, enrollment_extra=[extra_data]).require_active()
        self.assertTrue(extra_data.exists())
        # La aplicación crea la BD durante el uso de la demo.
        db.write_bytes(b"sqlite")
        # «Borrar las carpetas del programa»: desaparece la BD y la copia oculta.
        shutil.rmtree(db.parent)
        self.assertFalse(db.exists())
        self.assertFalse(extra_data.exists())
        # El registro del perfil sigue vivo → la prueba CONTINÚA sin reiniciar
        # (mismo started_at; no se concede un plazo nuevo).
        first = self.new_trial(data_check=db, enrollment_extra=[extra_data]).require_active()
        self.assertEqual(first.started_at, started.started_at)
        self.assertEqual(first.days_left, 7)
        # Si además borra el registro principal del perfil, la INSCRIPCIÓN
        # (enrollment.json del perfil) impide reiniciar la prueba.
        self.record.path.unlink()
        self.mirror.raw = None
        with self.assertRaisesRegex(TrialBlocked, "ya se inició"):
            self.new_trial(data_check=db).require_active()

    def test_database_without_record_blocks_restart(self):
        """Con la BD presente y sin registros, no se concede una prueba nueva."""
        db = self.root / "data" / "restaurante.db"
        db.parent.mkdir(parents=True, exist_ok=True)
        db.write_bytes(b"sqlite")
        with self.assertRaisesRegex(TrialBlocked, "Falta el registro"):
            self.new_trial(data_check=db).require_active()

    def test_enrollment_from_other_pc_blocks_on_this_pc(self):
        # Inscripción hecha en PC A; esta PC tiene otra HWID.
        self.enroll.write(encode_record(
            {"version": 2, "started_at": self.now - 86400, "enrolled_at": self.now - 86400,
             "hwid": "hwid-pc-A"}
        ))
        with self.assertRaisesRegex(TrialBlocked, "otro equipo"):
            self.new_trial().require_active()

    def test_enrollment_extra_copies_written(self):
        extra_data = self.root / "data" / ".restpro_enroll.json"
        roaming = self.root / "roaming" / "RestauranteProDemo" / "enrollment.json"
        self.new_trial(enrollment_extra=[extra_data, roaming]).require_active()
        self.assertTrue(extra_data.exists())
        self.assertTrue(roaming.exists())
        self.assertEqual(
            json.loads(roaming.read_text())["record"]["hwid"], self.hwid)

    def test_tampered_record_is_rejected(self):
        self.trial.require_active()
        raw = json.loads(self.record.path.read_text())
        raw["record"]["last_seen"] += 10 * 86400      # «extender» la prueba
        self.record.path.write_text(json.dumps(raw))
        with self.assertRaisesRegex(TrialBlocked, "inválido"):
            self.new_trial().require_active()


if __name__ == "__main__":
    unittest.main()
