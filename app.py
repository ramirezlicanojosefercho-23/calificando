"""Control de Calificaciones: página web hecha con Python y Flask."""

import json
import os

from flask import Flask, redirect, render_template_string, request, url_for

app = Flask(__name__)
ARCHIVO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "alumnos.json")
MINIMA = 70

PAGINA = """
<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Control de Calificaciones</title>
<style>
  body { font-family: system-ui, sans-serif; background: #f3f6f4; color: #17241f;
         max-width: 760px; margin: auto; padding: 16px; }
  section { background: white; border: 1px solid #d3ddd8; border-radius: 8px;
            padding: 16px; margin-bottom: 16px; overflow-x: auto; }
  input { padding: 8px; margin: 4px; border: 1px solid #d3ddd8; border-radius: 6px; }
  button { padding: 8px 14px; border: 0; border-radius: 6px; background: #146b4f;
           color: white; cursor: pointer; }
  table { width: 100%; border-collapse: collapse; }
  th, td { text-align: left; padding: 8px; border-bottom: 1px solid #d3ddd8; }
  .ok { color: #146b4f; font-weight: bold; }
  .no { color: #b3261e; font-weight: bold; }
</style>
</head>
<body>
<h1>Control de Calificaciones</h1>

<section>
  <b>Alumnos:</b> {{ total }} &nbsp; <b>Promedio del grupo:</b> {{ grupo }} &nbsp;
  <b>Aprobados:</b> {{ aprobados }} &nbsp; <b>Reprobados:</b> {{ total - aprobados }}
</section>

<section>
  <h2>Registrar alumno</h2>
  {% if mensaje %}<p><b>{{ mensaje }}</b></p>{% endif %}
  <form method="post" action="{{ url_for('registrar') }}">
    <input name="matricula" placeholder="Matrícula" required>
    <input name="nombre" placeholder="Nombre completo" required>
    {% for i in (1, 2, 3) %}
    <input name="n{{ i }}" type="number" min="0" max="100" step="any"
           placeholder="Calificación {{ i }}" required>
    {% endfor %}
    <button>Registrar</button>
  </form>
</section>

<section>
  <h2>Alumnos</h2>
  <form method="get" action="{{ url_for('inicio') }}">
    <input name="q" value="{{ q }}" placeholder="Matrícula o nombre">
    <button>Buscar</button>
    <a href="{{ url_for('inicio') }}">Ver todos</a>
  </form>
  <table>
    <tr><th>Matrícula</th><th>Nombre</th><th>Promedio</th><th>Estado</th><th></th></tr>
    {% for a in filas %}
    <tr>
      <td>{{ a.matricula }}</td>
      <td>{{ a.nombre }}</td>
      <td>{{ "%.2f"|format(a.promedio) }}</td>
      <td class="{{ 'ok' if a.promedio >= minima else 'no' }}">
        {{ 'Aprobado' if a.promedio >= minima else 'Reprobado' }}</td>
      <td>
        <form method="post" action="{{ url_for('eliminar') }}"
              onsubmit="return confirm('¿Eliminar a este alumno?')">
          <input type="hidden" name="matricula" value="{{ a.matricula }}">
          <button>Eliminar</button>
        </form>
      </td>
    </tr>
    {% else %}
    <tr><td colspan="5">No hay alumnos para mostrar.</td></tr>
    {% endfor %}
  </table>
</section>
</body>
</html>
"""


def cargar_datos():
    """Lee los alumnos guardados."""
    if not os.path.exists(ARCHIVO):
        return {}
    with open(ARCHIVO, "r", encoding="utf-8") as f:
        return json.load(f)


def guardar_datos(alumnos):
    """Guarda los alumnos en el archivo."""
    with open(ARCHIVO, "w", encoding="utf-8") as f:
        json.dump(alumnos, f, indent=4, ensure_ascii=False)


def promedio(notas):
    return sum(notas) / len(notas)


@app.route("/")
def inicio():
    """Muestra la página principal, con búsqueda y estadísticas."""
    alumnos = cargar_datos()
    q = request.args.get("q", "").strip()
    todos = [
        {"matricula": m, "nombre": d["nombre"], "promedio": promedio(d["notas"])}
        for m, d in alumnos.items()
    ]
    filas = [a for a in todos
             if q.lower() in (a["matricula"] + " " + a["nombre"]).lower()]
    promedios = [a["promedio"] for a in todos]
    return render_template_string(
        PAGINA,
        filas=filas,
        q=q,
        minima=MINIMA,
        mensaje=request.args.get("mensaje", ""),
        total=len(todos),
        grupo=f"{promedio(promedios):.2f}" if promedios else "-",
        aprobados=sum(p >= MINIMA for p in promedios),
    )


@app.route("/registrar", methods=["POST"])
def registrar():
    """Valida el formulario y guarda un alumno nuevo."""
    alumnos = cargar_datos()
    matricula = request.form.get("matricula", "").strip()
    nombre = request.form.get("nombre", "").strip()
    try:
        notas = [float(request.form.get(f"n{i}", "")) for i in (1, 2, 3)]
    except ValueError:
        notas = []

    if not matricula or not nombre:
        mensaje = "Escribe la matrícula y el nombre."
    elif not notas or not all(0 <= n <= 100 for n in notas):
        mensaje = "Las calificaciones deben ser números entre 0 y 100."
    elif matricula in alumnos:
        mensaje = "Esa matrícula ya está registrada."
    else:
        alumnos[matricula] = {"nombre": nombre, "notas": notas}
        guardar_datos(alumnos)
        mensaje = "Alumno registrado."
    return redirect(url_for("inicio", mensaje=mensaje))


@app.route("/eliminar", methods=["POST"])
def eliminar():
    """Borra un alumno por su matrícula."""
    alumnos = cargar_datos()
    if alumnos.pop(request.form.get("matricula", ""), None):
        guardar_datos(alumnos)
    return redirect(url_for("inicio", mensaje="Alumno eliminado."))


if __name__ == "__main__":
    app.run()
