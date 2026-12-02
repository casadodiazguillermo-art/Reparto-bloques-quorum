"""Leer y escribir un dato que esta copiado en N maquinas: la regla W + R > N.

  N = en cuantas maquinas esta el dato
  W = en cuantas se apunta cada cambio antes de darlo por bueno
  R = a cuantas se pregunta al leer (se queda con la version mas nueva)

Si W + R > N, las maquinas que escribieron y las que se leen coinciden al menos
en una, asi que siempre se lee lo ultimo. Al escribir se aguantan N - W apagadas.

Uso:
    python quorum.py                 # la tabla del examen (N = 3)
    python quorum.py --n 5 --todas   # todas las combinaciones para N = 5
    python quorum.py --demo          # simulacion paso a paso
"""

import argparse
from itertools import combinations


# --------------------------------------------------------------- la regla
def lee_siempre_lo_ultimo(n: int, w: int, r: int) -> bool:
    return w + r > n


def apagadas_al_escribir(n: int, w: int) -> int:
    return n - w


def apagadas_al_leer(n: int, r: int) -> int:
    return n - r


def comprobar_a_lo_bruto(n: int, w: int, r: int) -> bool:
    """Prueba TODAS las formas de elegir W maquinas para escribir y R para leer.

    Devuelve True si en todas ellas coinciden en al menos una maquina, es decir,
    si nunca se puede leer un dato viejo. Sirve para comprobar la regla sin fiarse de ella.
    """
    maquinas = range(n)
    return all(set(esc) & set(lee)
               for esc in combinations(maquinas, w)
               for lee in combinations(maquinas, r))


# ------------------------------------------------------------ simulacion
class EscrituraFallida(Exception):
    pass


class Cluster:
    """N maquinas que guardan (version, valor) de un mismo dato."""

    def __init__(self, n: int):
        self.n = n
        self.datos = [(0, None) for _ in range(n)]
        self.encendida = [True] * n
        self.version = 0

    def apagar(self, *maquinas):
        for m in maquinas:
            self.encendida[m] = False

    def encender(self, *maquinas):
        for m in maquinas:
            self.encendida[m] = True

    def vivas(self):
        return [m for m in range(self.n) if self.encendida[m]]

    def escribir(self, valor, w: int) -> list:
        """Apunta el cambio en las W primeras maquinas encendidas."""
        vivas = self.vivas()
        if len(vivas) < w:
            raise EscrituraFallida(f"Hacen falta {w} maquinas encendidas y solo hay {len(vivas)}")
        self.version += 1
        destino = vivas[:w]
        for m in destino:
            self.datos[m] = (self.version, valor)
        return destino

    def leer(self, r: int, desde_el_final: bool = True):
        """Pregunta a R maquinas encendidas y se queda con la version mas nueva.

        Por defecto pregunta a las ultimas, que es el peor caso: las que menos
        probabilidad tienen de haber recibido el cambio.
        """
        vivas = self.vivas()
        if len(vivas) < r:
            raise EscrituraFallida(f"Hacen falta {r} maquinas encendidas para leer y solo hay {len(vivas)}")
        origen = vivas[-r:] if desde_el_final else vivas[:r]
        version, valor = max(self.datos[m] for m in origen)
        return valor, origen


# --------------------------------------------------------------- salida
FILAS_EXAMEN = [(1, 1), (2, 2), (3, 1)]


def tabla(n: int, filas) -> str:
    cab = f"{'W':>3}{'R':>4}   {'W + R':<16}{'Lo ultimo?':<14}{'Apagadas al escribir':<22}{'Comprobado':<10}"
    lineas = [f"N = {n} maquinas", "", cab, "-" * len(cab)]
    for w, r in filas:
        supera = "supera" if w + r > n else "no supera"
        ultimo = "Si" if lee_siempre_lo_ultimo(n, w, r) else "No"
        bruto = "ok" if comprobar_a_lo_bruto(n, w, r) == lee_siempre_lo_ultimo(n, w, r) else "FALLA!"
        lineas.append(f"{w:>3}{r:>4}   {f'{w + r} ({supera} {n})':<16}{ultimo:<14}"
                      f"{f'{n} - {w} = {apagadas_al_escribir(n, w)}':<22}{bruto:<10}")
    lineas += ["", "Regla: se lee siempre lo ultimo si W + R > N; al escribir se aguantan N - W apagadas.",
               "'Comprobado' = probadas todas las combinaciones de maquinas posibles."]
    return "\n".join(lineas)


def demo() -> None:
    print("Simulacion con N = 3. Se escribe en las primeras maquinas y se lee de las ultimas.\n")
    for w, r in FILAS_EXAMEN:
        c = Cluster(3)
        c.escribir("direccion vieja", w=3)
        escritas = c.escribir("direccion NUEVA", w=w)
        valor, leidas = c.leer(r)
        marca = "OK" if valor == "direccion NUEVA" else "MAL (dato viejo)"
        print(f"W={w}, R={r}: cambio apuntado en {escritas}, se lee de {leidas} -> '{valor}' {marca}")

    print("\nQue pasa si se apagan maquinas al escribir?")
    for w in (1, 2, 3):
        c = Cluster(3)
        c.apagar(0, 1)  # dos apagadas
        try:
            c.escribir("x", w=w)
            print(f"W={w} con 2 apagadas -> se escribe")
        except EscrituraFallida as e:
            print(f"W={w} con 2 apagadas -> falla: {e}")


def main(argv=None) -> None:
    p = argparse.ArgumentParser(description="Regla W + R > N")
    p.add_argument("--n", type=int, default=3, help="maquinas con el dato (3)")
    p.add_argument("--todas", action="store_true", help="todas las combinaciones de W y R")
    p.add_argument("--demo", action="store_true", help="simulacion paso a paso")
    a = p.parse_args(argv)
    if a.demo:
        demo()
        return
    filas = ([(w, r) for w in range(1, a.n + 1) for r in range(1, a.n + 1)]
             if a.todas or a.n != 3 else FILAS_EXAMEN)
    print(tabla(a.n, filas))


if __name__ == "__main__":
    main()
