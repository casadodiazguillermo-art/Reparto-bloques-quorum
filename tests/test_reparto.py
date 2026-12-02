"""Pruebas con los números del Problema 2 del examen."""

import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import bloques  # noqa: E402
import quorum  # noqa: E402


class CuentasDelExamen(unittest.TestCase):
    def test_600_mb_en_bloques_de_128(self):
        tamanos = bloques.calcular_bloques(600, 128)
        self.assertEqual(len(tamanos), 5)
        self.assertEqual(tamanos[-1], 88)

    def test_disco_total_con_tres_copias(self):
        self.assertEqual(bloques.disco_total(600, 3), 1800)

    def test_division_exacta_no_crea_bloque_vacio(self):
        self.assertEqual(bloques.calcular_bloques(512, 128), [128, 128, 128, 128])


class Replicas(unittest.TestCase):
    def test_cada_copia_en_una_maquina_distinta(self):
        for sitio in bloques.colocar_replicas(5, 4, 3):
            self.assertEqual(len(set(sitio)), 3)

    def test_no_caben_mas_copias_que_maquinas(self):
        with self.assertRaises(ValueError):
            bloques.colocar_replicas(5, 2, 3)

    def test_partir_y_recomponer_un_fichero_real(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            original = tmp / "datos.bin"
            original.write_bytes(os.urandom(600 * 1024))
            bloques.partir_fichero(original, tmp / "cluster", 128 * 1024, nodos=4, copias=3)

            ocupado = sum(f.stat().st_size for f in (tmp / "cluster").rglob("*.blk*"))
            self.assertEqual(ocupado, 600 * 1024 * 3)

            # Con 2 máquinas apagadas (de 4, con 3 copias) siempre se puede recomponer
            salida = bloques.recomponer(tmp / "cluster", tmp / "r.bin", apagados={0, 1})
            self.assertEqual(salida.read_bytes(), original.read_bytes())

            # Con 3 apagadas algún bloque se pierde
            with self.assertRaises(bloques.BloquePerdido):
                bloques.recomponer(tmp / "cluster", tmp / "r.bin", apagados={0, 1, 2})


class TablaWR(unittest.TestCase):
    def test_filas_del_examen(self):
        esperado = {(1, 1): (False, 2), (2, 2): (True, 1), (3, 1): (True, 0)}
        for (w, r), (ultimo, apagadas) in esperado.items():
            self.assertEqual(quorum.lee_siempre_lo_ultimo(3, w, r), ultimo)
            self.assertEqual(quorum.apagadas_al_escribir(3, w), apagadas)

    def test_la_regla_coincide_con_la_prueba_a_lo_bruto(self):
        for n in range(1, 6):
            for w in range(1, n + 1):
                for r in range(1, n + 1):
                    self.assertEqual(quorum.comprobar_a_lo_bruto(n, w, r),
                                     quorum.lee_siempre_lo_ultimo(n, w, r), (n, w, r))

    def test_simulacion_w1_r1_puede_leer_un_dato_viejo(self):
        c = quorum.Cluster(3)
        c.escribir("viejo", w=3)
        c.escribir("nuevo", w=1)
        self.assertEqual(c.leer(1)[0], "viejo")

    def test_simulacion_w2_r2_lee_lo_ultimo(self):
        c = quorum.Cluster(3)
        c.escribir("viejo", w=3)
        c.escribir("nuevo", w=2)
        self.assertEqual(c.leer(2)[0], "nuevo")

    def test_w3_no_aguanta_ninguna_apagada(self):
        c = quorum.Cluster(3)
        c.apagar(0)
        with self.assertRaises(quorum.EscrituraFallida):
            c.escribir("x", w=3)


if __name__ == "__main__":
    unittest.main()
