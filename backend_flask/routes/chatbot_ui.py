from flask import Blueprint, render_template, send_from_directory, current_app
import os
from importlib import import_module

chatbot_ui = Blueprint('chatbot_ui', __name__)


@chatbot_ui.route('/chatbot', methods=['GET'])
def chatbot_page():
    # Render the local template which references /model_static/* for assets
    return render_template('chatbot_index.html')


@chatbot_ui.route('/model_static/<path:filename>')
def model_static(filename):
    # Serve static files from the top-level `model/static` directory
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    model_static_dir = os.path.join(project_root, '..', 'model', 'static')
    model_static_dir = os.path.normpath(model_static_dir)
    return send_from_directory(model_static_dir, filename)


# Proxy root routes so the chatbot UI can POST to `/chat` and `/upload` (the UI expects those paths)
try:
    ml_mod = import_module('backend_flask.routes.ml')
except Exception:
    ml_mod = None


@chatbot_ui.route('/chat', methods=['POST'])
def chat_root():
    if ml_mod and hasattr(ml_mod, 'chat_proxy'):
        return ml_mod.chat_proxy()
    return ('Not available', 500)


@chatbot_ui.route('/upload', methods=['POST'])
def upload_root():
    if ml_mod and hasattr(ml_mod, 'upload_proxy'):
        return ml_mod.upload_proxy()
    return ('Not available', 500)
