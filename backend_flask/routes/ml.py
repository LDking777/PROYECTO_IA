from flask import Blueprint, request, jsonify
import os
from importlib import import_module
try:
    main_mod = import_module('model.main')
except Exception:
    main_mod = None
    import traceback
    main_import_error = traceback.format_exc()
else:
    main_import_error = None

ml_bp = Blueprint('ml', __name__)

# Try to import the chatbot model from the top-level `model` package
try:
    chatbot_model = import_module('model.chatbot.model')
    chatbot_data = import_module('model.chatbot.data')
except Exception:
    import traceback
    chatbot_model = None
    chatbot_data = None
    chatbot_import_error = traceback.format_exc()
else:
    chatbot_import_error = None

# Load or build model lazily
_model = None
_vectorizer = None

def ensure_model():
    global _model, _vectorizer
    global chatbot_model, chatbot_data, chatbot_import_error
    if _model is None or _vectorizer is None:
        # If chatbot package wasn't importable at module import time, try now
        if chatbot_model is None:
            try:
                chatbot_model = import_module('model.chatbot.model')
                chatbot_data = import_module('model.chatbot.data')
                chatbot_import_error = None
            except Exception:
                import traceback
                chatbot_import_error = traceback.format_exc()
                return False
        m, v = chatbot_model.load_model()
        if m is None:
            # fall back to training with provided training_data
            train_texts = []
            if chatbot_data and hasattr(chatbot_data, 'training_data'):
                train_texts = chatbot_data.training_data
            m, v = chatbot_model.build_and_train_model(train_texts)
        _model, _vectorizer = m, v
    return True


def ensure_main_mod():
    """Try to (re)import `model.main` lazily and record import error."""
    global main_mod, main_import_error
    if main_mod is not None:
        return True
    try:
        main_mod = import_module('model.main')
        main_import_error = None
        return True
    except Exception:
        import traceback
        main_mod = None
        main_import_error = traceback.format_exc()
        return False


@ml_bp.route('/model/status', methods=['GET'])
def status():
    ok = ensure_model()
    payload = {'model_loaded': ok}
    if chatbot_import_error:
        payload['chatbot_import_error'] = chatbot_import_error
    # attempt to (re)import model.main lazily and report
    main_ok = ensure_main_mod()
    payload['model_main_available'] = bool(main_ok)
    if main_import_error:
        payload['model_main_import_error'] = main_import_error
    return jsonify(payload), (200 if ok else 500)


@ml_bp.route('/model/predict', methods=['POST'])
def predict():
    if not ensure_model():
        return jsonify({'message': 'model not available'}), 500
    data = request.get_json() or {}
    text = data.get('text') or data.get('message')
    if not text:
        return jsonify({'message': 'text required'}), 400
    try:
        cluster = chatbot_model.predict_cluster(_model, _vectorizer, text)
        # try to load RESPUESTAS mapping from model.main if available
        try:
            main_mod = import_module('model.main')
            RESPUESTAS = getattr(main_mod, 'RESPUESTAS', None)
        except Exception:
            RESPUESTAS = None

        response = None
        if RESPUESTAS and cluster in RESPUESTAS:
            import random
            response = random.choice(RESPUESTAS[cluster])

        return jsonify({'cluster': int(cluster), 'response': response}), 200
    except Exception as e:
        return jsonify({'message': 'prediction error', 'error': str(e)}), 500


@ml_bp.route('/model/retrain', methods=['POST'])
def retrain():
    # optional: accept `texts` array in body
    data = request.get_json() or {}
    texts = data.get('texts')
    n_clusters = int(data.get('n_clusters', 6))
    if texts is None:
        # fallback to default training data
        if chatbot_data and hasattr(chatbot_data, 'training_data'):
            texts = chatbot_data.training_data
        else:
            return jsonify({'message': 'no training texts provided'}), 400
    try:
        m, v = chatbot_model.build_and_train_model(texts, n_clusters=n_clusters)
        global _model, _vectorizer
        _model, _vectorizer = m, v
        return jsonify({'message': 'model retrained', 'n_clusters': n_clusters}), 200
    except Exception as e:
        return jsonify({'message': 'retrain error', 'error': str(e)}), 500


# --- Proxy endpoints to existing model/main.py routes ---
@ml_bp.route('/chat', methods=['POST'])
def chat_proxy():
    # Prefer delegating to model.main if available (it implements RAG/OpenAI logic)
    if main_mod is not None:
        try:
            return main_mod.chat()
        except Exception:
            # fall back to local cluster predictor below
            pass

    # Fallback: use the lightweight cluster predictor from chatbot_model
    if not ensure_model():
        return jsonify({'message': 'model not available'}), 500
    # accept either form or json
    text = None
    if request.form:
        text = request.form.get('message')
    if not text:
        data = request.get_json(silent=True) or {}
        text = data.get('message') or data.get('text')
    if not text:
        return jsonify({'response': 'Por favor escribe algo 😅'}), 200

    try:
        cluster = chatbot_model.predict_cluster(_model, _vectorizer, text)
        # try to load RESPUESTAS mapping from model.main if available
        try:
            main_mod_local = import_module('model.main')
            RESPUESTAS = getattr(main_mod_local, 'RESPUESTAS', None)
        except Exception:
            RESPUESTAS = None

        response = None
        if RESPUESTAS and cluster in RESPUESTAS:
            import random
            response = random.choice(RESPUESTAS[cluster])
        # default fallback
        if not response:
            response = 'Lo siento, no tengo una respuesta preparada para eso.'

        return jsonify({'response': response}), 200
    except Exception as e:
        return jsonify({'message': 'prediction error', 'error': str(e)}), 500


@ml_bp.route('/upload', methods=['POST'])
def upload_proxy():
    # File uploads have been disabled per configuration / request
    return jsonify({'message': 'file uploads are not supported'}), 404
