# Pruebas automáticas del semáforo inteligente (matriz de pruebas del informe).
# Ejecutar:  python pruebas.py
import io
import sys
import semaforo_inteligente as s


def probar(nombre, esperado, obtenido):
    ok = esperado == obtenido
    print(f"[{'OK ' if ok else 'ERR'}] {nombre}\n      esperado={esperado}  obtenido={obtenido}")
    return ok


def leer_con_entradas(entradas):
    """Ejecuta leer_entero() simulando lo que escribe el usuario."""
    original = sys.stdin
    sys.stdin = io.StringIO("\n".join(entradas) + "\n")
    salida = sys.stdout
    sys.stdout = io.StringIO()          # oculta los mensajes de error
    try:
        return s.leer_entero("")
    finally:
        sys.stdin, sys.stdout = original, salida


if __name__ == "__main__":
    r = []
    # 1. Cálculo del verde adaptativo
    r.append(probar("Verde adaptativo, colas vacías (0,0)", (30, 30), s.calcular_verde_adaptativo(0, 0)))
    r.append(probar("Verde adaptativo, colas iguales (30,30)", (30, 30), s.calcular_verde_adaptativo(30, 30)))
    r.append(probar("Verde adaptativo, A muy grande (180,30) -> tope 50", (50, 10), s.calcular_verde_adaptativo(180, 30)))
    r.append(probar("Verde adaptativo, A casi vacía (1,99) -> piso 10", (10, 50), s.calcular_verde_adaptativo(1, 99)))
    r.append(probar("Verde adaptativo, proporción normal (40,20)", (40, 20), s.calcular_verde_adaptativo(40, 20)))
    # 2. Llegadas
    r.append(probar("Llegadas con 0 vehículos", [], s.generar_llegadas(0)))
    r.append(probar("Llegadas con 5 vehículos", [0, 120, 240, 360, 480], s.generar_llegadas(5)))
    # 3. Simulación
    sin = s.simular_semaforo(0, 0, True)
    r.append(probar("Simulación sin vehículos", (0, 0.0, 0), (sin["atendidos"], sin["espera_promedio"], sin["cola_maxima"])))
    ok = True
    for a, b in [(5, 4), (20, 15), (120, 60), (180, 30), (100, 0), (0, 50)]:
        for modo in (False, True):
            x = s.simular_semaforo(a, b, modo)
            ok = ok and (x["atendidos"] + x["pendientes"] == a + b)
    r.append(probar("Conservación: atendidos + pendientes = total (12 simulaciones)", True, ok))
    cap = s.DURACION // s.ATENCION
    x = s.simular_semaforo(500, 500, True)
    r.append(probar("Atendidos nunca superan la capacidad física (200)", True, x["atendidos"] <= cap))
    # 4. Entradas incorrectas
    r.append(probar("Entrada 'abc' y luego '10'", 10, leer_con_entradas(["abc", "10"])))
    r.append(probar("Entrada '-5' y luego '7'", 7, leer_con_entradas(["-5", "7"])))
    r.append(probar("Entrada '3.5' y luego '2'", 2, leer_con_entradas(["3.5", "2"])))
    r.append(probar("Entrada vacía y luego '0'", 0, leer_con_entradas(["", "0"])))
    # 5. Decisiones diferentes
    f, a = s.simular_semaforo(180, 30, False), s.simular_semaforo(180, 30, True)
    r.append(probar("Tráfico desigual -> gana Adaptativo", "Adaptativo", s.comparar_resultados(f, a)))
    f, a = s.simular_semaforo(5, 4, False), s.simular_semaforo(5, 4, True)
    r.append(probar("Tráfico bajo -> Similares", "Similares", s.comparar_resultados(f, a)))
    print(f"\nResultado: {sum(r)}/{len(r)} pruebas correctas")
