"""Tests: python -m unittest discover -s tests"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/verifactu/scripts"))
sys.path.insert(0, str(ROOT / "skills/validar-identificadores-es/scripts"))

import validar as v  # noqa: E402
import verifactu as vf  # noqa: E402

H1 = "3C464DAF61ACB827C65FDA19F352A4E3BDC2C640E9E9FC4CC058073F38F12F60"
H2 = "F7B94CFD8924EDFF273501B01EE5153E4CE8F259766F88CF6ACB8935802A2B97"


class TestVerifactu(unittest.TestCase):
    base = dict(nif="89890001K", fecha="01-01-2024", tipo="F1", cuota_total="12.35", importe_total="123.45")

    def test_ejemplo_oficial_primer_registro(self):
        self.assertEqual(vf.huella_alta(num_serie="12345678/G33", huella_anterior="",
                                        ts="2024-01-01T19:20:30+01:00", **self.base), H1)

    def test_ejemplo_oficial_encadenado(self):
        self.assertEqual(vf.huella_alta(num_serie="12345679/G34", huella_anterior=H1,
                                        ts="2024-01-01T19:20:35+01:00", **self.base), H2)

    def test_cadena(self):
        regs = [
            dict(registro="alta", nif="89890001K", num_serie="12345678/G33", fecha="01-01-2024", tipo_factura="F1",
                 cuota_total="12.35", importe_total="123.45", ts="2024-01-01T19:20:30+01:00", huella=H1),
            dict(registro="alta", nif="89890001K", num_serie="12345679/G34", fecha="01-01-2024", tipo_factura="F1",
                 cuota_total="12.35", importe_total="123.45", ts="2024-01-01T19:20:35+01:00", huella=H2),
        ]
        self.assertEqual(vf.verificar_cadena(regs), [])
        regs[1]["importe_total"] = "999.99"
        self.assertEqual(len(vf.verificar_cadena(regs)), 1)

    def test_qr(self):
        self.assertEqual(vf.url_qr("89890001K", "12345678/G33", "01-01-2024", "241.4"),
                         "https://www2.agenciatributaria.gob.es/wlpl/TIKE-CONT/ValidarQR"
                         "?nif=89890001K&numserie=12345678%2FG33&fecha=01-01-2024&importe=241.40")


class TestValidar(unittest.TestCase):
    def test_dni_nie(self):
        self.assertTrue(v.validar_dni("12345678Z")["valido"])
        self.assertFalse(v.validar_dni("12345678A")["valido"])
        self.assertTrue(v.validar_nie("X1234567L")["valido"])
        self.assertTrue(v.validar_nif("y-1234567-x")["valido"])
        self.assertEqual(v.letra_dni(12345678), "Z")

    def test_cif(self):
        for ok in ("B12345674", "A58818501", "Q2826000H", "P0800000B"):
            self.assertTrue(v.validar_cif(ok)["valido"], ok)
        self.assertFalse(v.validar_cif("B12345675")["valido"])
        self.assertFalse(v.validar_cif("Q2826000I")["valido"])

    def test_iban_ccc(self):
        self.assertTrue(v.validar_iban("ES91 2100 0418 4502 0005 1332")["valido"])
        self.assertFalse(v.validar_iban("ES9121000418450200051333")["valido"])
        self.assertTrue(v.validar_ccc("21000418450200051332")["valido"])
        self.assertEqual(v.iban_desde_ccc("2100-0418-45-0200051332"), "ES9121000418450200051332")

    def test_cp(self):
        self.assertEqual(v.validar_codigo_postal("08001")["provincia"], "Barcelona")
        self.assertFalse(v.validar_codigo_postal("53001")["valido"])


if __name__ == "__main__":
    unittest.main()
