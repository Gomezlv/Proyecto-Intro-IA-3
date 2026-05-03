import unittest

from motor_inferencia import ejecutar_inferencia
from utils import cargar_kb


class TestMotorInferencia(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reglas = cargar_kb("kb.json")

    def test_caso_exitoso_neumonia_bacteriana(self):
        hechos = {"fiebre", "tos", "dificultad_respiratoria", "dolor_toracico", "escalofrios"}
        objetivo = "dx_neumonia_bacteriana"
        res = ejecutar_inferencia(hechos, objetivo, self.reglas)
        self.assertTrue(res.exito)
        self.assertIn(objetivo, res.hechos_finales)
        self.assertGreaterEqual(len(res.traza), 3)  # debe haber encadenamiento real

    def test_multiples_inferencias_shock_septico(self):
        hechos = {"fiebre", "tos", "escalofrios", "confusion", "taquicardia", "hipotension"}
        objetivo = "dx_shock_septico"
        res = ejecutar_inferencia(hechos, objetivo, self.reglas)
        self.assertTrue(res.exito)
        self.assertIn("sepsis_probable", res.hechos_finales)
        self.assertIn(objetivo, res.hechos_finales)
        self.assertGreaterEqual(len(res.traza), 2)

    def test_caso_fallido_objetivo_no_derivable(self):
        hechos = {"congestion_nasal", "estornudos"}  # sólo rinitis/resfriado
        objetivo = "dx_infarto_miocardio"
        res = ejecutar_inferencia(hechos, objetivo, self.reglas)
        self.assertFalse(res.exito)
        self.assertNotIn(objetivo, res.hechos_finales)


if __name__ == "__main__":
    unittest.main()

