import os
import subprocess
import json
import sys
from flask import Flask, request, jsonify
from flask_cors import CORS

# Reconfigurar codificación para evitar errores de Unicode en consolas de Windows
try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
except Exception:
    pass  # gunicorn/entornos sin reconfigure

# ============================================================
# OPEN CODE BRIDGE — El Músculo de Antigravity (cloud-ready)
# ============================================================
# Corre igual en local (python opencode_bridge.py) y en Render
# (gunicorn opencode_bridge:app). Las acciones que dependen de
# scripts locales se parametrizan por variables de entorno; si
# la variable no está definida, la acción responde con un error
# honesto en vez de colgarse o apuntar a rutas de Windows.
#
#   VEO_SCRIPT_PATH   ruta a generar_video_veo.py   (solo local)
#   PROJECT_DIR       carpeta del proyecto           (solo local)
#   GRAPH_SCRIPT_PATH ruta a analyze_script_graph.py (default:
#                     junto a este archivo → cloud-ready si el
#                     .py se incluye en el repo del deploy)
# ============================================================

app = Flask(__name__)
CORS(app)  # Permitir que la app web hable con este servidor

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VEO_SCRIPT_PATH = os.environ.get('VEO_SCRIPT_PATH', '')
PROJECT_DIR = os.environ.get('PROJECT_DIR', '')
GRAPH_SCRIPT_PATH = os.environ.get(
    'GRAPH_SCRIPT_PATH',
    os.path.join(BASE_DIR, 'analyze_script_graph.py')
)


@app.route('/', methods=['GET'])
@app.route('/health', methods=['GET'])
def health():
    """Healthcheck para Render y prueba rápida en el navegador."""
    return jsonify({
        "status": "ok",
        "service": "opencode-bridge",
        "acciones": {
            "generate_video_veo": bool(VEO_SCRIPT_PATH),
            "analyze_files": bool(PROJECT_DIR),
            "generate_script_graph": os.path.isfile(GRAPH_SCRIPT_PATH)
        }
    })


def _ejecutar(data):
    agent = data.get('agent', 'Unknown')
    action = data.get('action', '')
    params = data.get('params', {})

    print(f"[OPEN CODE] Recibida orden de {agent}: {action}")

    try:
        if action == 'generate_video_veo':
            if not VEO_SCRIPT_PATH or not os.path.isfile(VEO_SCRIPT_PATH):
                return jsonify({
                    "status": "error",
                    "message": "Acción 'generate_video_veo' solo disponible en el bridge LOCAL "
                               "(define VEO_SCRIPT_PATH apuntando a generar_video_veo.py)."
                })
            result = subprocess.run(
                [sys.executable, VEO_SCRIPT_PATH],
                capture_output=True, text=True
            )
            return jsonify({
                "status": "success",
                "output": result.stdout,
                "message": "Video generado exitosamente a través de Veo."
            })

        elif action == 'analyze_files':
            if not PROJECT_DIR or not os.path.isdir(PROJECT_DIR):
                return jsonify({
                    "status": "error",
                    "message": "Acción 'analyze_files' solo disponible en el bridge LOCAL "
                               "(define PROJECT_DIR apuntando a la carpeta del proyecto)."
                })
            files = os.listdir(PROJECT_DIR)
            return jsonify({"status": "success", "files": files})

        elif action == 'generate_script_graph':
            if not os.path.isfile(GRAPH_SCRIPT_PATH):
                return jsonify({
                    "status": "error",
                    "message": "No encuentro analyze_script_graph.py: inclúyelo junto al bridge "
                               "o define GRAPH_SCRIPT_PATH."
                })
            text = params.get('text', '')
            result = subprocess.run(
                [sys.executable, GRAPH_SCRIPT_PATH],
                input=text, capture_output=True, text=True, encoding='utf-8'
            )
            try:
                payload = json.loads(result.stdout)
                return jsonify({"status": "success", "graph": payload})
            except Exception as parse_err:
                return jsonify({
                    "status": "error",
                    "message": f"Fallo al parsear JSON del script: {parse_err}. "
                               f"Stdout: {result.stdout}. Stderr: {result.stderr}"
                })

        else:
            return jsonify({"status": "error", "message": "Acción no reconocida por Open Code."})

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})


@app.route('/execute', methods=['POST'])
def execute_workflow():
    return _ejecutar(request.json or {})


@app.route('/', methods=['POST'])
def execute_alias():
    """Alias retrocompatible: clientes viejos llamaban a la raíz sin /execute."""
    return _ejecutar(request.json or {})


if __name__ == '__main__':
    host = os.environ.get('HOST', '0.0.0.0')
    port = int(os.environ.get('PORT', 5000))
    print("===========================================")
    print(f"OPEN CODE BRIDGE ACTIVO ({host}:{port})")
    print("Antigravity está listo para dar órdenes.")
    print("===========================================")
    app.run(host=host, port=port)

