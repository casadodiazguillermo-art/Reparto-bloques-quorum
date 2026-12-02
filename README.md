# reparto-bloques-quorum

Simulador en Python para el **Problema 2 · Repartir un fichero** del modelo de examen de *Herramientas de Almacenamiento Big Data* (2026-27).

Tiene dos partes:

1. **`bloques.py`** parte un fichero en bloques de tamaño fijo y guarda varias copias de cada uno en máquinas distintas, como hace HDFS. Hace las cuentas del examen y además lo hace **de verdad**: reparte un fichero en carpetas que hacen de máquinas, apaga algunas y comprueba si se puede recomponer.
2. **`quorum.py`** comprueba la regla **W + R > N** para leer siempre el último dato. La comprueba de dos formas: con la fórmula y probando todas las combinaciones de máquinas posibles.

## Un poco de teoría

### Bloques y copias

- **Número de bloques** = tamaño del fichero ÷ tamaño de bloque, **redondeando hacia arriba**.
- **Último bloque** = fichero − (bloques − 1) × bloque. Solo ocupa lo que mide, no un bloque entero.
- **Disco total** = fichero × número de copias.
- Cada copia de un bloque va en una **máquina distinta**. Con 3 copias se pueden perder 2 máquinas cualesquiera sin perder datos.

### La regla W + R > N

| Letra | Qué es |
|---|---|
| N | en cuántas máquinas está copiado el dato |
| W | en cuántas se apunta cada cambio antes de darlo por bueno |
| R | a cuántas se pregunta al leer (gana la versión más nueva) |

Si **W + R > N**, las máquinas que tienen el cambio y las que se leen coinciden al menos en una, así que **siempre se lee lo último**. Al escribir se aguantan **N − W** máquinas apagadas. Es un equilibrio: cuanto más alto es W, más seguro es lo que se lee, pero menos máquinas apagadas se aguantan al escribir.

## Cómo usarlo

Necesitas Python 3.9 o superior. No hay que instalar nada más.

```bash
python bloques.py calcular                                  # 600 MB, bloques de 128 MB, 3 copias
python bloques.py calcular --tamano 1000 --bloque 256 --copias 2
python bloques.py demo                                      # parte un fichero real en 4 "máquinas"
python quorum.py                                            # la tabla del examen (N = 3)
python quorum.py --n 5 --todas                              # todas las combinaciones con N = 5
python quorum.py --demo                                     # simulación paso a paso
```

### Las cuentas del examen

```text
Fichero de 600 MB, bloques de 128 MB, 3 copias

a) 600 ÷ 128 = 4,69 → 5 bloques (hacia arriba)
   4 llenos: 4 × 128 = 512 MB
   Último: 600 − 512 = 88 MB
b) Disco total: 600 × 3 = 1.800 MB  (5 bloques × 3 copias = 15 copias de bloque)
```

### La tabla W/R del examen

```text
  W   R   W + R           ¿Lo último?   Apagadas al escribir  Comprobado
------------------------------------------------------------------------
  1   1   2 (no supera 3) No            3 − 1 = 2             ok
  2   2   4 (supera 3)    Sí            3 − 2 = 1             ok
  3   1   4 (supera 3)    Sí            3 − 3 = 0             ok
```

### La demo con un fichero real

Para que vaya rápido, la demo usa la misma proporción pero en pequeño: 600 KB en bloques de 128 KB. Crea la carpeta `demo_cluster/` con `nodo0` … `nodo3`:

```text
  ventas.bin.blk000  128 KB  →  nodo0, nodo1, nodo2
  ventas.bin.blk001  128 KB  →  nodo1, nodo2, nodo3
  ventas.bin.blk002  128 KB  →  nodo2, nodo3, nodo0
  ventas.bin.blk003  128 KB  →  nodo3, nodo0, nodo1
  ventas.bin.blk004   88 KB  →  nodo0, nodo1, nodo2

Apagadas: nodo0, nodo1           → se recompone bien
Apagadas: nodo0, nodo1, nodo2    → NO se puede: ventas.bin.blk000 ...
```

Cada bloque se comprueba con un resumen SHA-256, así que si una copia se estropea, el programa lo detecta.

## Pruebas

```bash
python -m unittest discover -s tests -v
```

Comprueban los números del examen y que la fórmula W + R > N coincide con la prueba de todas las combinaciones para N de 1 a 5. También parten y recomponen un fichero de verdad.

## Estructura

```text
reparto-bloques-quorum/
├── bloques.py             # bloques, copias y demo con un fichero real
├── quorum.py              # regla W + R > N y simulación
├── tests/
│   └── test_reparto.py
├── requirements.txt       # vacío: solo usa la librería estándar
└── README.md
```

## Autor

**Guillermo Casado Diaz**, estudiante de Herramientas de Almacenamiento Big Data (2026-27)  
[LinkedIn](https://www.linkedin.com/in/guillermocasadodiaz)
