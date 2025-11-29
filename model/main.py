# ==========================================================
# main.py — Chatbot con GPT + RAG + FAISS (2025)
# ==========================================================

from flask import Flask, render_template, request, jsonify
import os
import random
# Variables de entorno
from dotenv import load_dotenv
# Modelos previos (clusters del usuario)
from model.chatbot.data import training_data
from model.chatbot.model import build_and_train_model, load_model, predict_cluster

# Procesamiento de documentos
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, TextLoader, Docx2txtLoader
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS

dotenv_path = os.path.join(os.path.dirname(__file__), ".env")
load_dotenv(dotenv_path, override=True)
# OpenAI SDK nuevo (2025)
from openai import OpenAI

client = OpenAI()

#VECTOR_PATH = "vector_db" #localhost
VECTOR_PATH = "/tmp/vector_db" #render

print("API KEY DETECTADA:", os.getenv("OPENAI_API_KEY"))

# ==========================================================
# 🔧 Prueba automática de API
# ==========================================================
try:
    test = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Hola, ¿funcionas?"}]
    )
    print("OpenAI funcionando →", test.choices[0].message.content)
except Exception as e:
    print("❌ Error al probar OpenAI:", e)


# ==========================================================
# 🤖 Modelo de clusters
# ==========================================================
app = Flask(__name__)
model, vectorizer = load_model()
if model is None:
    model, vectorizer = build_and_train_model(training_data, n_clusters=6)


RESPUESTAS = {
    0: ["¡Hola! 😊 ¿Cómo estás?", "¡Qué gusto saludarte!", "¿En qué puedo ayudarte hoy?"],
    1: ["Hasta luego 👋", "Nos vemos pronto.", "¡Cuídate! 😊"],
    2: ["Soy un asistente virtual creado para ayudarte 💻", "Pregúntame lo que quieras 😉"],
    3: ["¡Claro! ¿En qué puedo ayudarte?", "Cuéntame tu problema 🤖"],
    4: ["¡Gracias a ti! ❤️", "Me alegra ser de ayuda 😄"],
    5: ["Lamento eso 😔, puedo intentarlo nuevamente.", "Parece que algo no salió bien 😅"],
}


# ==========================================================
# 🌐 Rutas Flask
# ==========================================================

@app.route("/")
def home():
    return render_template("index.html")


# Note: file upload handling removed per request (we won't accept document uploads here).
# If you'd like a document ingestion pipeline later, we can add a secure admin-only endpoint
# that accepts files and triggers vectorization.


# --- CHAT ---
@app.route("/chat", methods=["POST"])
def chat():
    user_text = request.form.get("message", "").strip()

    if not user_text:
        return jsonify({"response": "Por favor escribe algo 😅"})

    # ==========================================================
    # 1️⃣ RAG: Responder con GPT usando el documento como contexto
    # ==========================================================
    if os.path.exists(VECTOR_PATH):
        try:
            embeddings = OpenAIEmbeddings()
            vector_db = FAISS.load_local(
                VECTOR_PATH,
                embeddings,
                allow_dangerous_deserialization=True
            )
            retriever = vector_db.as_retriever(search_kwargs={"k": 3})

            # 🔥 Nueva forma en LangChain 2025
            docs = retriever.invoke(user_text)

            contexto = "\n\n".join([d.page_content for d in docs])

            # GPT responde usando el documento
            prompt = f"""
Eres un asistente experto. Responde usando ÚNICAMENTE el siguiente contexto
proveniente del documento, sin inventar nada.

Si la respuesta no está en el contexto, dilo claramente.

--- CONTEXTO ---
{contexto}
----------------

Pregunta del usuario:
{user_text}
"""

            ai_response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "Eres un asistente útil y preciso."},
                    {"role": "user", "content": prompt}
                ]
            )

            respuesta_gpt = ai_response.choices[0].message.content
            return jsonify({"response": respuesta_gpt})

        except Exception as e:
            print("⚠ Error en RAG:", e)

    # ==========================================================
    # 2️⃣ Si no hay documento → usar GPT normal
    # ==========================================================
    try:
        ai_response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Eres un asistente amable y útil."},
                {"role": "user", "content": user_text}
            ]
        )
        respuesta_gpt = ai_response.choices[0].message.content
        # If client requested audio output, try to produce TTS
        audio = request.form.get('audio') or request.args.get('audio')
        if audio and audio.lower() in ('1', 'true', 'yes'):
            # Try OpenAI TTS first
            try:
                speech = client.audio.speech.create(model='gpt-4o-mini-tts', input=respuesta_gpt)
                # speech should be bytes-like; encode to base64 for JSON transport
                import base64
                audio_b64 = base64.b64encode(speech).decode('utf-8')
                return jsonify({"response": respuesta_gpt, "audio_base64": audio_b64})
            except Exception:
                # fallback to gTTS if available
                try:
                    from gtts import gTTS
                    import io, base64
                    tts = gTTS(respuesta_gpt, lang='es')
                    bio = io.BytesIO()
                    tts.write_to_fp(bio)
                    audio_b64 = base64.b64encode(bio.getvalue()).decode('utf-8')
                    return jsonify({"response": respuesta_gpt, "audio_base64": audio_b64})
                except Exception:
                    # final fallback: return text only
                    return jsonify({"response": respuesta_gpt})
        return jsonify({"response": respuesta_gpt})

    except Exception as e:
        print("⚠ Error con OpenAI:", e)

    # ==========================================================
    # 3️⃣ Backup: Modelo de Clústers
    # ==========================================================
    cluster = predict_cluster(model, vectorizer, user_text)
    response = random.choice(
        RESPUESTAS.get(cluster, ["No estoy seguro de entender 😅, pero puedo intentarlo otra vez."])
    )
    return jsonify({"response": response})


# ==========================================================
# 🚀 Ejecutar servidor
# ==========================================================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
