"""Repartir un fichero en bloques y guardar varias copias de cada uno.

Es lo que hace un sistema de ficheros distribuido (como HDFS): parte el fichero
en bloques de tamano fijo y guarda cada bloque en varias maquinas distintas.

Dos modos:
  * calcular: hace las cuentas del Problema 2 del examen.
        python bloques.py calcular --tamano 600 --bloque 128 --copias 3
  * demo: parte un fichero DE VERDAD en carpetas que hacen de maquinas,
          apaga algunas y comprueba si se puede recomponer.
        python bloques.py demo
"""

import argparse
import hashlib
import json
import math
import os
import shutil
from pathlib import Path


# --------------------------------------------------------------------- cuentas
def calcular_bloques(tamano: float, bloque: float) -> list:
    """Tamano de cada bloque. 600 MB en bloques de 128 -> [128, 128, 128, 128, 88]."""
    if tamano <= 0 or bloque <= 0:
        raise ValueError("El tamano del fichero y del bloque tienen que ser mayores que 0")
    numero = math.ceil(tamano / bloque)             # se redondea hacia arriba
    ultimo = tamano - (numero - 1) * bloque         # lo que sobra va al ultimo
    return [bloque] * (numero - 1) + [ultimo]


def disco_total(tamano: float, copias: int) -> float:
    """El ultimo bloque solo ocupa lo que mide, asi que basta con tamano x copias."""
    return tamano * copias


def colocar_replicas(num_bloques: int, nodos: int, copias: int) -> list:
    """Para cada bloque, en que maquinas va cada copia (todas distintas).

    Reparto en rueda: el bloque i va a las maquinas i, i+1, ..., i+copias-1 (modulo nodos).
    """
    if copias > nodos:
        raise ValueError(f"No se pueden guardar {copias} copias distintas en {nodos} maquinas")
    return [[(i + k) % nodos for k in range(copias)] for i in range(num_bloques)]


# ------------------------------------------------------- partir de verdad
def _sha256(datos: bytes) -> str:
    return hashlib.sha256(datos).hexdigest()


def partir_fichero(ruta, destino, bloque_bytes: int, nodos: int, copias: int) -> dict:
    """Parte `ruta` en bloques y escribe las copias en destino/nodo0, destino/nodo1, ...

    Devuelve (y guarda en destino/manifiesto.json) que bloque esta en que maquina.
    """
    ruta, destino = Path(ruta), Path(destino)
    datos = ruta.read_bytes()
    tamanos = calcular_bloques(len(datos), bloque_bytes)
    reparto = colocar_replicas(len(tamanos), nodos, copias)
    for n in range(nodos):
        (destino / f"nodo{n}").mkdir(parents=True, exist_ok=True)

    manifiesto = {"fichero": ruta.name, "bytes": len(datos), "sha256": _sha256(datos),
                  "nodos": nodos, "copias": copias, "bloques": []}
    inicio = 0
    for i, tam in enumerate(tamanos):
        trozo = datos[inicio:inicio + int(tam)]
        inicio += int(tam)
        nombre = f"{ruta.name}.blk{i:03d}"
        for n in reparto[i]:
            (destino / f"nodo{n}" / nombre).write_bytes(trozo)
        manifiesto["bloques"].append({"nombre": nombre, "bytes": len(trozo),
                                      "sha256": _sha256(trozo), "nodos": reparto[i]})
    (destino / "manifiesto.json").write_text(json.dumps(manifiesto, indent=2), encoding="utf-8")
    return manifiesto


class BloquePerdido(Exception):
    """Todas las copias de un bloque estan en maquinas apagadas."""


def recomponer(destino, salida, apagados=()) -> Path:
    """Vuelve a juntar el fichero leyendo cada bloque de alguna maquina encendida."""
    destino, salida = Path(destino), Path(salida)
    man = json.loads((destino / "manifiesto.json").read_text(encoding="utf-8"))
    partes = []
    for b in man["bloques"]:
        vivos = [n for n in b["nodos"] if n not in apagados]
        if not vivos:
            raise BloquePerdido(f"{b['nombre']}: sus copias estaban en {b['nodos']} y estan todas apagadas")
        trozo = (destino / f"nodo{vivos[0]}" / b["nombre"]).read_bytes()
        if _sha256(trozo) != b["sha256"]:
            raise BloquePerdido(f"{b['nombre']}: la copia del nodo{vivos[0]} esta corrupta")
        partes.append(trozo)
    datos = b"".join(partes)
    if _sha256(datos) != man["sha256"]:
        raise BloquePerdido("El fichero recompuesto no coincide con el original")
    salida.write_bytes(datos)
    return salida


# --------------------------------------------------------------- formato
def _num(x: float) -> str:
    if float(x).is_integer():
        return f"{int(x):,}".replace(",", ".")
    entero, dec = f"{x:,.2f}".split(".")
    return entero.replace(",", ".") + "," + dec


def informe_calculo(tamano: float, bloque: float, copias: int, unidad: str = "MB") -> str:
    tamanos = calcular_bloques(tamano, bloque)
    n = len(tamanos)
    llenos = (n - 1) * bloque
    return "\n".join([
        f"Fichero de {_num(tamano)} {unidad}, bloques de {_num(bloque)} {unidad}, {copias} copias",
        "",
        f"a) {_num(tamano)} / {_num(bloque)} = {_num(round(tamano / bloque, 2))} -> {n} bloques (hacia arriba)",
        f"   {n - 1} llenos: {n - 1} x {_num(bloque)} = {_num(llenos)} {unidad}",
        f"   Ultimo: {_num(tamano)} - {_num(llenos)} = {_num(tamanos[-1])} {unidad}",
        f"b) Disco total: {_num(tamano)} x {copias} = {_num(disco_total(tamano, copias))} {unidad}"
        f"  ({n} bloques x {copias} copias = {n * copias} copias de bloque)",
    ])


# ------------------------------------------------------------------ demo
def demo(carpeta="demo_cluster", nodos=4, copias=3) -> None:
    """600 KB en bloques de 128 KB: las mismas cuentas del examen, pero en pequeno."""
    carpeta = Path(carpeta)
    if carpeta.exists():
        shutil.rmtree(carpeta)
    carpeta.mkdir()
    original = carpeta / "ventas.bin"
    original.write_bytes(os.urandom(600 * 1024))

    print(informe_calculo(600, 128, copias, unidad="KB"))
    man = partir_fichero(original, carpeta / "cluster", 128 * 1024, nodos, copias)
    print(f"\nReparto real en {nodos} maquinas (carpeta {carpeta / 'cluster'}):")
    for b in man["bloques"]:
        sitio = ", ".join(f"nodo{n}" for n in b["nodos"])
        print(f"  {b['nombre']:<16} {b['bytes'] // 1024:>4} KB  ->  {sitio}")

    ocupado = sum(f.stat().st_size for f in (carpeta / "cluster").rglob("*.blk*"))
    print(f"\nEspacio ocupado en las maquinas: {_num(ocupado // 1024)} KB (600 x {copias})")

    for apagados in [(), (0,), (0, 1), (0, 1, 2)]:
        texto = ", ".join(f"nodo{n}" for n in apagados) or "ninguna"
        try:
            recomponer(carpeta / "cluster", carpeta / "recompuesto.bin", apagados)
            print(f"Apagadas: {texto:<22} -> se recompone bien")
        except BloquePerdido as e:
            print(f"Apagadas: {texto:<22} -> NO se puede: {e}")
    print(f"\nCon {copias} copias, cualquier combinacion de {copias - 1} maquinas apagadas es segura.")


def main(argv=None) -> None:
    p = argparse.ArgumentParser(description="Repartir un fichero en bloques con copias")
    sub = p.add_subparsers(dest="modo", required=True)
    c = sub.add_parser("calcular", help="hacer las cuentas")
    c.add_argument("--tamano", type=float, default=600, help="MB del fichero (600)")
    c.add_argument("--bloque", type=float, default=128, help="MB de cada bloque (128)")
    c.add_argument("--copias", type=int, default=3, help="copias de cada bloque (3)")
    d = sub.add_parser("demo", help="partir un fichero de verdad en carpetas")
    d.add_argument("--nodos", type=int, default=4, help="maquinas simuladas (4)")
    d.add_argument("--copias", type=int, default=3)
    d.add_argument("--carpeta", default="demo_cluster")
    a = p.parse_args(argv)
    if a.modo == "calcular":
        print(informe_calculo(a.tamano, a.bloque, a.copias))
    else:
        demo(a.carpeta, a.nodos, a.copias)


if __name__ == "__main__":
    main()
