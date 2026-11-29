# Semáforo inteligente: tiempo fijo vs. tiempo adaptativo

Proyecto Final - Programación de Computadoras (UTP, 2026-2). Simulación en Python de un cruce de dos vías
que compara un semáforo de tiempos fijos con uno adaptativo.

## Requisitos
- Python 3.10 o superior
- matplotlib (`pip install matplotlib`)

## Archivos
| Archivo | Contenido |
|---|---|
| `semaforo_inteligente.py` | Programa principal (menú, simulación, gráficos, CSV) |
| `pruebas.py` | 16 pruebas automáticas (matriz de pruebas del informe) |
| `resultados/` | CSV y gráficos generados por las pruebas |

## Cómo ejecutar
1. Abrir una terminal en la carpeta del proyecto.
2. Ejecutar `python semaforo_inteligente.py`.
3. Elegir una opción del menú:
   - `1` Simular con mis datos (pide vehículos de la vía A y B; solo acepta enteros >= 0).
   - `2` Ejecutar las 6 pruebas predefinidas (guarda `resultados/resultados_pruebas.csv` y un PNG por escenario).
   - `3` Barrido de desbalance (guarda `resultados/barrido_desbalance.csv` y `.png`).
   - `4` Salir.
4. Para correr las pruebas automáticas: `python pruebas.py` (debe mostrar `16/16 pruebas correctas`).

Modo sin ventanas (solo guarda imágenes): definir la variable de entorno `SEMAFORO_SIN_VENTANA=1`.

## Parámetros (constantes al inicio del código)
Duración 600 s, ciclo 60 s, verde fijo 30 s, verde adaptativo entre 10 y 50 s, atención de 1 vehículo cada 3 s.

## Reproducibilidad
La simulación es determinista (llegadas uniformes, sin azar): con las mismas entradas siempre se obtienen los
mismos resultados.
