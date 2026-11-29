# ============================================================
# SEMÁFORO INTELIGENTE: tradicional (fijo) vs inteligente (adaptativo)
# Programación de Computadoras - UTP | Python 3 + matplotlib
# ============================================================
import csv
import os
import unicodedata
import matplotlib

if os.environ.get("SEMAFORO_SIN_VENTANA") == "1":
    matplotlib.use("Agg")          # modo sin ventana (solo guarda imágenes)
import matplotlib.pyplot as plt

# ---------------- Parámetros de la simulación ----------------
DURACION = 600       # segundos simulados
CICLO = 60           # duración del ciclo (s)
VERDE_FIJO = 30      # verde fijo por vía (s)
MINIMO = 10          # verde mínimo adaptativo (s)
MAXIMO = 50          # verde máximo adaptativo (s)
ATENCION = 3         # 1 vehículo cada 3 s
CARPETA = "resultados"


# ---------------- Lógica de la simulación ----------------
def generar_llegadas(cantidad):
    """Reparte las llegadas uniformemente en DURACION segundos."""
    llegadas = []
    for i in range(cantidad):
        llegadas.append(int(i * DURACION / cantidad))
    return llegadas


def calcular_verde_adaptativo(qa, qb):
    """Devuelve (verde_A, verde_B) según las colas: TA = 60 * QA/(QA+QB)."""
    if qa + qb == 0:
        return VERDE_FIJO, CICLO - VERDE_FIJO
    ta = CICLO * (qa / (qa + qb))
    ta = max(MINIMO, min(MAXIMO, ta))
    ta = round(ta)
    return ta, CICLO - ta


def simular_semaforo(n_a, n_b, adaptativo):
    """Simula 600 s y devuelve un diccionario con los indicadores."""
    llegadas_a = generar_llegadas(n_a)
    llegadas_b = generar_llegadas(n_b)
    i_a = 0
    i_b = 0
    cola_a = []          # tuplas (segundo_llegada, numero_vehiculo)
    cola_b = []
    esperas = []
    cola_maxima = 0
    proximo_a = 0        # primer segundo en que A puede atender otro
    proximo_b = 0
    verde_a = VERDE_FIJO

    for t in range(DURACION):
        # llegadas
        while i_a < len(llegadas_a) and llegadas_a[i_a] <= t:
            cola_a.append((llegadas_a[i_a], i_a + 1))
            i_a += 1
        while i_b < len(llegadas_b) and llegadas_b[i_b] <= t:
            cola_b.append((llegadas_b[i_b], i_b + 1))
            i_b += 1

        # inicio de ciclo: definir verde de A
        posicion = t % CICLO
        if posicion == 0:
            if adaptativo:
                verde_a, _ = calcular_verde_adaptativo(len(cola_a), len(cola_b))
            else:
                verde_a = VERDE_FIJO

        # atención: A primero, luego B
        if posicion < verde_a:
            if cola_a and t >= proximo_a:
                vehiculo = cola_a.pop(0)
                esperas.append(t - vehiculo[0])
                proximo_a = t + ATENCION
        else:
            if cola_b and t >= proximo_b:
                vehiculo = cola_b.pop(0)
                esperas.append(t - vehiculo[0])
                proximo_b = t + ATENCION

        cola_maxima = max(cola_maxima, len(cola_a) + len(cola_b))

    atendidos = len(esperas)
    promedio = sum(esperas) / atendidos if atendidos > 0 else 0
    resultados = {
        "atendidos": atendidos,
        "espera_promedio": round(promedio, 2),
        "cola_maxima": cola_maxima,
        "pendientes": len(cola_a) + len(cola_b),
    }
    return resultados


def comparar_resultados(fijo, adapt):
    """Devuelve 'Adaptativo', 'Fijo' o 'Similares' según 3 indicadores."""
    puntos_adapt = 0
    if adapt["espera_promedio"] < fijo["espera_promedio"]:
        puntos_adapt += 1
    if adapt["atendidos"] > fijo["atendidos"]:
        puntos_adapt += 1
    if adapt["cola_maxima"] < fijo["cola_maxima"]:
        puntos_adapt += 1
    if puntos_adapt >= 2:
        return "Adaptativo"
    elif puntos_adapt == 0 and adapt != fijo:
        return "Fijo"
    return "Similares"


# ---------------- Salidas: consola, gráficos y archivos ----------------
def mostrar_resultado(nombre, r):
    print(f"  {nombre:<11} | Atendidos: {r['atendidos']:>4} | "
          f"Espera prom.: {r['espera_promedio']:>7.2f} s | "
          f"Cola máx.: {r['cola_maxima']:>3} | Pendientes: {r['pendientes']:>3}")


def mostrar_graficos(nombre, fijo, adapt, archivo=None):
    """Gráficos de barras: semáforo tradicional (fijo) vs inteligente (adaptativo)."""
    indicadores = [
        ("Vehículos atendidos", "atendidos"),
        ("Espera promedio (s)", "espera_promedio"),
        ("Cola máxima (veh.)", "cola_maxima"),
        ("Vehículos pendientes", "pendientes"),
    ]
    fig, ejes = plt.subplots(1, 4, figsize=(16, 4))
    fig.suptitle(f"{nombre}: Tradicional (fijo) vs Inteligente (adaptativo)")
    for eje, (titulo, clave) in zip(ejes, indicadores):
        valores = [fijo[clave], adapt[clave]]
        barras = eje.bar(["Fijo", "Adaptativo"], valores, color=["tab:red", "tab:green"])
        eje.set_title(titulo)
        eje.bar_label(barras, padding=2)
        eje.set_ylim(0, max(valores + [1]) * 1.15)
    plt.tight_layout()
    if archivo:
        plt.savefig(archivo, dpi=110)
    if os.environ.get("SEMAFORO_SIN_VENTANA") != "1":
        plt.show()
    plt.close(fig)


def guardar_csv(archivo, filas):
    """Guarda la lista de diccionarios 'filas' en un archivo CSV."""
    os.makedirs(CARPETA, exist_ok=True)
    columnas = list(filas[0].keys())
    with open(os.path.join(CARPETA, archivo), "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=columnas)
        escritor.writeheader()
        escritor.writerows(filas)


def nombre_archivo(nombre):
    """Convierte 'Prueba 1 - Bajo' en 'prueba_1_bajo' para nombrar archivos."""
    sin_tildes = unicodedata.normalize("NFD", nombre.lower())
    sin_tildes = "".join(c for c in sin_tildes if unicodedata.category(c) != "Mn")
    limpio = ""
    for c in sin_tildes:
        limpio += c if c.isalnum() else "_"
    while "__" in limpio:
        limpio = limpio.replace("__", "_")
    return limpio.strip("_")


# ---------------- Escenarios y pruebas ----------------
def ejecutar_escenario(nombre, n_a, n_b, guardar=False):
    print(f"\n=== {nombre}: Vía A = {n_a}, Vía B = {n_b} ===")
    fijo = simular_semaforo(n_a, n_b, False)
    adapt = simular_semaforo(n_a, n_b, True)
    mostrar_resultado("Fijo", fijo)
    mostrar_resultado("Adaptativo", adapt)
    archivo = None
    if guardar:
        os.makedirs(CARPETA, exist_ok=True)
        archivo = os.path.join(CARPETA, nombre_archivo(nombre) + ".png")
    mostrar_graficos(nombre, fijo, adapt, archivo)
    mejor = comparar_resultados(fijo, adapt)
    print(f"\n  Mejor sistema: {mejor}")
    return fijo, adapt, mejor


def ejecutar_pruebas():
    """Ejecuta 6 escenarios y guarda resultados/resultados_pruebas.csv."""
    escenarios = [
        ("Prueba 1 - Bajo", 5, 4),
        ("Prueba 2 - Moderado", 20, 15),
        ("Prueba 3 - Alto", 120, 60),
        ("Prueba 4 - Desigual", 180, 30),
        ("Prueba 5 - Límite (vía B vacía)", 100, 0),
        ("Prueba 6 - Límite (sin vehículos)", 0, 0),
    ]
    filas = []
    for nombre, a, b in escenarios:
        fijo, adapt, mejor = ejecutar_escenario(nombre, a, b, guardar=True)
        for sistema, r in (("Fijo", fijo), ("Adaptativo", adapt)):
            fila = {"escenario": nombre, "via_a": a, "via_b": b, "sistema": sistema}
            fila.update(r)
            fila["mejor_sistema"] = mejor
            filas.append(fila)
    guardar_csv("resultados_pruebas.csv", filas)
    print(f"\n  Resultados guardados en {CARPETA}/resultados_pruebas.csv")


def ejecutar_barrido(total=120):
    """Experimento extra: total fijo de vehículos, se aumenta el desbalance A/B.
    Permite ver en qué condiciones aparece la ventaja del sistema adaptativo."""
    filas = []
    print(f"\n=== Barrido de desbalance (total = {total} vehículos) ===")
    for porcentaje_a in range(50, 100, 5):
        n_a = round(total * porcentaje_a / 100)
        n_b = total - n_a
        fijo = simular_semaforo(n_a, n_b, False)
        adapt = simular_semaforo(n_a, n_b, True)
        filas.append({
            "porcentaje_via_a": porcentaje_a, "via_a": n_a, "via_b": n_b,
            "espera_fijo": fijo["espera_promedio"],
            "espera_adaptativo": adapt["espera_promedio"],
            "atendidos_fijo": fijo["atendidos"],
            "atendidos_adaptativo": adapt["atendidos"],
            "cola_max_fijo": fijo["cola_maxima"],
            "cola_max_adaptativo": adapt["cola_maxima"],
        })
        print(f"  A={porcentaje_a:>2}% ({n_a:>3}/{n_b:>3}) | espera fijo {fijo['espera_promedio']:>6.2f} "
              f"vs adapt {adapt['espera_promedio']:>6.2f} | atendidos {fijo['atendidos']:>3} vs {adapt['atendidos']:>3}")
    guardar_csv("barrido_desbalance.csv", filas)

    x = [f["porcentaje_via_a"] for f in filas]
    fig, ejes = plt.subplots(1, 2, figsize=(11, 4))
    ejes[0].plot(x, [f["espera_fijo"] for f in filas], "o-", color="tab:red", label="Fijo")
    ejes[0].plot(x, [f["espera_adaptativo"] for f in filas], "o-", color="tab:green", label="Adaptativo")
    ejes[0].set_title("Espera promedio (s)")
    ejes[1].plot(x, [f["atendidos_fijo"] for f in filas], "o-", color="tab:red", label="Fijo")
    ejes[1].plot(x, [f["atendidos_adaptativo"] for f in filas], "o-", color="tab:green", label="Adaptativo")
    ejes[1].set_title("Vehículos atendidos")
    for eje in ejes:
        eje.set_xlabel("% de vehículos en la vía A")
        eje.grid(alpha=0.3)
        eje.legend()
    fig.suptitle(f"Barrido de desbalance ({total} vehículos en total)")
    plt.tight_layout()
    plt.savefig(os.path.join(CARPETA, "barrido_desbalance.png"), dpi=110)
    if os.environ.get("SEMAFORO_SIN_VENTANA") != "1":
        plt.show()
    plt.close(fig)
    print(f"\n  Resultados guardados en {CARPETA}/barrido_desbalance.csv")


# ---------------- Entrada de datos y menú ----------------
def leer_entero(mensaje):
    """Pide un entero >= 0 y repite hasta que sea válido."""
    while True:
        texto = input(mensaje).strip()
        if texto.isdigit():
            return int(texto)
        print("  Entrada inválida: ingrese un número entero mayor o igual a 0.")


def menu_principal():
    while True:
        print("\n===== SEMÁFORO INTELIGENTE =====")
        print("1. Simular con mis datos")
        print("2. Ejecutar pruebas predefinidas")
        print("3. Barrido de desbalance (experimento)")
        print("4. Salir")
        opcion = input("Opción: ").strip()
        if opcion == "1":
            a = leer_entero("Vehículos en la vía A: ")
            b = leer_entero("Vehículos en la vía B: ")
            ejecutar_escenario("Simulación personalizada", a, b)
        elif opcion == "2":
            ejecutar_pruebas()
        elif opcion == "3":
            ejecutar_barrido()
        elif opcion == "4":
            print("Fin del programa.")
            break
        else:
            print("  Opción no válida.")


if __name__ == "__main__":
    menu_principal()
