import os
import subprocess
import json
from flask import Flask, request, jsonify
from flask_cors import CORS

# ============================================================
# OPEN CODE BRIDGE — El Músculo de Antigravity
# ============================================================
# Este script actúa como el ejecutor de código abierto.
# Escucha peticiones de GenNarrativa y ejecuta scripts locales.
# ============================================================

app = Flask(__name__)
CORS(app)  # Permitir que la app web hable con este servidor local

@app.route('/execute', methods=['POST'])
def execute_workflow():
    data = request.json
    agent = data.get('agent', 'Unknown')
    action = data.get('action', '')
    params = data.get('params', {})

    print(f"🚀 [OPEN CODE] Recibida orden de {agent}: {action}")

    try:
        if action == 'generate_video_veo':
            # Ejecutar el script de Veo que ya tienes configurado
            script_path = r"C:\Users\Charly\Documents\AGvty\Manuales\Las Magas de Ilgül\generar_video_veo.py"
            result = subprocess.run(['python', script_path], capture_output=True, text=True)
            return jsonify({
                "status": "success",
                "output": result.stdout,
                "message": "Video generado exitosamente a través de Veo."
            })
        
        elif action == 'analyze_files':
            # Ejemplo: Listar archivos del proyecto para el arquitecto
            files = os.listdir(r"C:\Users\Charly\Documents\AGvty\GenNarrativa")
            return jsonify({
                "status": "success",
                "files": files
            })

        else:
            return jsonify({"status": "error", "message": "Acción no reconocida por Open Code."})

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

if __name__ == '__main__':
    print("===========================================")
    print("OPEN CODE BRIDGE ACTIVO (Puerto 5000)")
    print("Antigravity está listo para dar órdenes.")
    print("===========================================")
    app.run(port=5000)
