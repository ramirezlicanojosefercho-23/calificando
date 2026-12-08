"""Sistema de Control de Calificaciones.

Permite registrar, consultar y eliminar alumnos.
Los datos se guardan en el archivo alumnos.json.
"""

import json
import os

ARCHIVO = "alumnos.json"
MINIMA_APROBATORIA = 70


def cargar_datos():
    """Lee los alumnos guardados. Si no hay archivo, empieza vacío."""
    if not os.path.exists(ARCHIVO):
        return {}
    try:
        with open(ARCHIVO, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        print("No se pudo leer el archivo. Se guardará una copia.")
        os.replace(ARCHIVO, ARCHIVO + ".respaldo")
        return {}


def guardar_datos(alumnos):
    """Guarda los alumnos en el archivo."""
    with open(ARCHIVO, "w", encoding="utf-8") as f:
        json.dump(alumnos, f, indent=4, ensure_ascii=False)


def pedir_texto(mensaje):
    """Pide un texto que no esté vacío."""
    while True:
        texto = input(mensaje).strip()
        if texto:
            return texto
        print("Este dato no puede quedar vacío.")


def pedir_calificacion(numero):
    """Pide una calificación entre 0 y 100."""
    while True:
        try:
            nota = float(input(f"Calificación {numero} (0-100): "))
            if 0 <= nota <= 100:
                return nota
            print("Debe estar entre 0 y 100.")
        except ValueError:
            print("Escribe un número válido.")


def promedio(notas):
    """Calcula el promedio de una lista de calificaciones."""
    return sum(notas) / len(notas)


def mostrar_alumno(matricula, datos):
    """Muestra la información de un alumno."""
    prom = promedio(datos["notas"])
    estado = "APROBADO" if prom >= MINIMA_APROBATORIA else "REPROBADO"
    print(f"{matricula:<12}{datos['nombre']:<30}{prom:>8.2f}  {estado}")


def registrar(alumnos):
    matricula = pedir_texto("Matrícula: ")
    if matricula in alumnos:
        print("Esa matrícula ya está registrada.")
        return
    nombre = pedir_texto("Nombre completo: ")
    notas = [pedir_calificacion(i) for i in range(1, 4)]
    alumnos[matricula] = {"nombre": nombre, "notas": notas}
    guardar_datos(alumnos)
    print("Alumno registrado correctamente.")


def listar(alumnos):
    if not alumnos:
        print("No hay alumnos registrados.")
        return
    print(f"\n{'Matrícula':<12}{'Nombre':<30}{'Promedio':>8}  Estado")
    print("-" * 62)
    for matricula, datos in alumnos.items():
        mostrar_alumno(matricula, datos)


def buscar(alumnos):
    matricula = pedir_texto("Matrícula a buscar: ")
    if matricula not in alumnos:
        print("Alumno no encontrado.")
        return
    mostrar_alumno(matricula, alumnos[matricula])
    print("Calificaciones:", alumnos[matricula]["notas"])


def eliminar(alumnos):
    matricula = pedir_texto("Matrícula a eliminar: ")
    if matricula not in alumnos:
        print("Alumno no encontrado.")
        return
    respuesta = input(f"¿Eliminar a {alumnos[matricula]['nombre']}? (s/n): ")
    if respuesta.strip().lower() == "s":
        del alumnos[matricula]
        guardar_datos(alumnos)
        print("Alumno eliminado.")
    else:
        print("Operación cancelada.")


def estadisticas(alumnos):
    if not alumnos:
        print("No hay alumnos registrados.")
        return
    promedios = [promedio(d["notas"]) for d in alumnos.values()]
    aprobados = sum(p >= MINIMA_APROBATORIA for p in promedios)
    print("Total de alumnos:", len(promedios))
    print(f"Promedio del grupo: {promedio(promedios):.2f}")
    print("Aprobados:", aprobados)
    print("Reprobados:", len(promedios) - aprobados)


def main():
    alumnos = cargar_datos()
    opciones = {
        "1": registrar,
        "2": listar,
        "3": buscar,
        "4": eliminar,
        "5": estadisticas,
    }
    while True:
        print("\n===== CONTROL DE CALIFICACIONES =====")
        print("1. Registrar alumno")
        print("2. Ver todos los alumnos")
        print("3. Buscar alumno")
        print("4. Eliminar alumno")
        print("5. Estadísticas del grupo")
        print("6. Salir")
        opcion = input("Elige una opción: ").strip()
        if opcion == "6":
            print("¡Hasta luego!")
            break
        if opcion in opciones:
            opciones[opcion](alumnos)
        else:
            print("Opción no válida.")


if __name__ == "__main__":
    main()
