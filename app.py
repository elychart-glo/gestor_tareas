"""
Aplicación Flask simple - esqueleto base.
Lista global de tareas con id incremental. Persistencia en JSON.
"""
import json
import os
from flask import Flask, request, jsonify, render_template, redirect, url_for

app = Flask(__name__)

# Archivo donde se guardan las tareas (junto a app.py)
ARCHIVO_TAREAS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tareas.json")

# Lista global de tareas: [{ "id": int, "texto": str, "completada": bool }, ...]
tareas = []
# Contador para id incremental
_siguiente_id = 1


def cargar_tareas():
    """Carga tareas desde el archivo JSON. Si no existe, deja la lista vacía."""
    global tareas, _siguiente_id
    if not os.path.isfile(ARCHIVO_TAREAS):
        tareas = []
        _siguiente_id = 1
        return
    try:
        with open(ARCHIVO_TAREAS, "r", encoding="utf-8") as f:
            tareas = json.load(f)
        _siguiente_id = max((t["id"] for t in tareas), default=0) + 1
    except (json.JSONDecodeError, KeyError):
        tareas = []
        _siguiente_id = 1


def guardar_tareas():
    """Guarda la lista de tareas en el archivo JSON."""
    with open(ARCHIVO_TAREAS, "w", encoding="utf-8") as f:
        json.dump(tareas, f, ensure_ascii=False, indent=2)


def agregar_tarea(texto: str) -> int:
    """Añade una tarea y devuelve su id."""
    global _siguiente_id
    tarea = {"id": _siguiente_id, "texto": str(texto), "completada": False}
    tareas.append(tarea)
    _siguiente_id += 1
    guardar_tareas()
    return tarea["id"]


def completar_tarea(id: int) -> bool:
    """Marca la tarea con el id dado como completada. Devuelve True si existía."""
    for t in tareas:
        if t["id"] == id:
            t["completada"] = True
            guardar_tareas()
            return True
    return False


# Cargar tareas al iniciar la aplicación
cargar_tareas()


@app.route("/", methods=["GET", "POST"])
def index():
    """Ruta principal: lista de tareas y formulario para añadir. POST crea tarea y redirige aquí."""
    if request.method == "POST":
        texto = (request.form.get("texto") or "").strip()
        if texto:
            agregar_tarea(texto)
        return redirect(url_for("index"))
    return render_template("index.html", tareas=tareas)


@app.route("/agregar", methods=["GET", "POST"])
def agregar():
    """Ruta para agregar tarea: GET muestra el formulario, POST crea la tarea y redirige a /."""
    if request.method == "POST":
        texto = (request.form.get("texto") or "").strip()
        if texto:
            agregar_tarea(texto)
        return redirect(url_for("index"))
    return render_template("agregar.html")


@app.route("/health")
def health():
    return {"estado": "ok"}


@app.route("/tareas", methods=["GET"])
def listar_tareas():
    return jsonify(tareas)


@app.route("/tareas", methods=["POST"])
def api_agregar_tarea():
    data = request.get_json() or {}
    texto = data.get("texto", "").strip()
    if not texto:
        return jsonify({"error": "Falta 'texto'"}), 400
    id_ = agregar_tarea(texto)
    return jsonify({"id": id_, "texto": texto, "completada": False}), 201


@app.route("/tareas/<int:id>/completar", methods=["GET", "POST"])
def completar(id):
    """Marca la tarea como completada. GET redirige a /, POST devuelve JSON (API)."""
    if completar_tarea(id):
        if request.method == "GET":
            return redirect(url_for("index"))
        return jsonify({"ok": True})
    if request.method == "GET":
        return redirect(url_for("index"))  # id no existe, volver a lista
    return jsonify({"error": "Tarea no encontrada"}), 404


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)

