# reparto-bloques-quorum

Simulador en Python para el **Problema 2: Repartir un fichero** del modelo de examen de *Herramientas de Almacenamiento Big Data* (2026-27).

Tiene dos partes:

1. **`bloques.py`** parte un fichero en bloques de tamano fijo y guarda varias copias de cada uno en maquinas distintas, como hace HDFS. Hace las cuentas del examen y ademas lo hace **de verdad**: reparte un fichero en carpetas que hacen de maquinas, apaga algunas y comprueba si se puede recomponer.
2. **`quorum.py`** comprueba la regla **W + R > N** para leer siempre el ultimo dato. La comprueba de dos formas: con la formula y probando todas las combinaciones de maquinas posibles.

## Un poco de teoria

### Bloques y copias

- **Numero de bloques:** `tamano del fichero / tamano de bloque`, redondeando hacia arriba.
- **Ultimo bloque:** `fichero - (bloques - 1) x bloque`. Solo ocupa lo que mide, no un bloque entero.
- **Disco total:** `fichero x numero de copias`.
- Cada copia de un bloque va en una **maquina distinta**. Con 3 copias se pueden perder 2 maquinas cualesquiera sin perder datos.

### La regla W + R > N

| Letra | Que es |
|---|---|
| N | En cuantas maquinas esta copiado el dato |
| W | En cuantas se apunta cada cambio antes de darlo por bueno |
| R | A cuantas se pregunta al leer (gana la version mas nueva) |

Si **W + R > N**, las maquinas que tienen el cambio y las que se leen coinciden al menos en una, asi que **siempre se lee lo ultimo**. Al escribir se aguantan **N - W** maquinas apagadas. Es un equilibrio: cuanto mas alto es W, mas seguro es lo que se lee, pero menos maquinas apagadas se aguantan al escribir.

## Como usarlo

Necesitas Python 3.9 o superior. No hay que instalar nada mas.

```bash
python bloques.py calcular
python bloques.py calcular --tamano 1000 --bloque 256 --copias 2
python bloques.py demo
python quorum.py
python quorum.py --n 5 --todas
python quorum.py --demo
```

- `bloques.py calcular`: las cuentas del examen (600 MB, bloques de 128 MB, 3 copias), o las tuyas si cambias los numeros.
- `bloques.py demo`: parte un fichero real en 4 "maquinas".
- `quorum.py`: la tabla del examen (N = 3). Con `--n 5 --todas` muestra todas las combinaciones para N = 5.
- `quorum.py --demo`: simulacion paso a paso.

### Las cuentas del examen

```text
Fichero de 600 MB, bloques de 128 MB, 3 copias

a) 600 / 128 = 4,69 -> 5 bloques (hacia arriba)
   4 llenos: 4 x 128 = 512 MB
   Ultimo: 600 - 512 = 88 MB
b) Disco total: 600 x 3 = 1.800 MB  (5 bloques x 3 copias = 15 copias de bloque)
```

### La tabla W/R del examen

```text
  W   R   W + R           Lo ultimo?    Apagadas al escribir  Comprobado
------------------------------------------------------------------------
  1   1   2 (no supera 3) No            3 - 1 = 2             ok
  2   2   4 (supera 3)    Si            3 - 2 = 1             ok
  3   1   4 (supera 3)    Si            3 - 3 = 0             ok
```

### La demo con un fichero real

Para que vaya rapido, la demo usa la misma proporcion pero en pequeno: 600 KB en bloques de 128 KB. Crea la carpeta `demo_cluster/` con las carpetas `nodo0` a `nodo3`:

```text
  ventas.bin.blk000  128 KB  ->  nodo0, nodo1, nodo2
  ventas.bin.blk001  128 KB  ->  nodo1, nodo2, nodo3
  ventas.bin.blk002  128 KB  ->  nodo2, nodo3, nodo0
  ventas.bin.blk003  128 KB  ->  nodo3, nodo0, nodo1
  ventas.bin.blk004   88 KB  ->  nodo0, nodo1, nodo2

Apagadas: nodo0, nodo1           -> se recompone bien
Apagadas: nodo0, nodo1, nodo2    -> NO se puede: ventas.bin.blk000 ...
```

Cada bloque se comprueba con un resumen SHA-256, asi que si una copia se estropea, el programa lo detecta.

## Pruebas

```bash
python -m unittest discover -s tests -v
```

Comprueban los numeros del examen y que la formula W + R > N coincide con la prueba de todas las combinaciones para N de 1 a 5. Tambien parten y recomponen un fichero de verdad.

## Estructura

- `bloques.py`: bloques, copias y demo con un fichero real.
- `quorum.py`: regla W + R > N y simulacion.
- `tests/test_reparto.py`: pruebas con los numeros del examen.
- `requirements.txt`: vacio, porque solo usa la libreria estandar.
- `README.md`: este documento.

## Autor

**Guillermo Casado Diaz**, estudiante de Herramientas de Almacenamiento Big Data (2026-27)

[LinkedIn](https://www.linkedin.com/in/guillermocasadodiaz)
