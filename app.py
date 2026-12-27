import requests
import uuid
import time
import os
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)


def borning(text, api_key):
    url = "https://api.sign-speak.com/v1/sign/generations"
    cabeceras = {"Authorization": f"Bearer {api_key}", "Idempotency-Key": str(uuid.uuid4())}
    cuerpo = {"model": "slg.3.sm", "input": {"text": text}, "avatar": "default-male"}
    respuesta = requests.post(url, headers=cabeceras, json=cuerpo)
    return respuesta.json()


def get_gen(generation_id, api_key):
    url = f"https://api.sign-speak.com/v1/sign/generations/{generation_id}"
    cabeceras = {"Authorization": f"Bearer {api_key}"}
    respuesta = requests.get(url, headers=cabeceras)
    return respuesta.json()


def respond(text, api_key):
    if not text:
        return None
    generacion = borning(text, api_key)
    generacion_id = generacion.get("id")
    if not generacion_id:
        return None
    while True:
        resultado = get_gen(generacion_id, api_key)
        if resultado["status"] == "completed":
            return resultado["output"]["url"]
        if resultado["status"] in ("failed", "canceled"):
            return None
        time.sleep(0.5)


def upload_video(video_path, api_key):
    url = "https://api.sign-speak.com/v1/files"
    cabeceras = {"Authorization": f"Bearer {api_key}"}
    with open(video_path, "rb") as archivo:
        archivos = {"file": archivo}
        datos = {"purpose": "input"}
        respuesta = requests.post(url, headers=cabeceras, data=datos, files=archivos)
    return respuesta.json()


def get_file(file_id, api_key):
    url = f"https://api.sign-speak.com/v1/files/{file_id}"
    cabeceras = {"Authorization": f"Bearer {api_key}"}
    respuesta = requests.get(url, headers=cabeceras)
    return respuesta.json()


def start_translation(file_id, api_key):
    url = "https://api.sign-speak.com/v1/sign/translations"
    cabeceras = {"Authorization": f"Bearer {api_key}", "Idempotency-Key": str(uuid.uuid4())}
    cuerpo = {"model": "iris.5.glance", "input": {"file_id": file_id}}
    respuesta = requests.post(url, headers=cabeceras, json=cuerpo)
    return respuesta.json()


def get_translation(translation_id, api_key):
    url = f"https://api.sign-speak.com/v1/sign/translations/{translation_id}"
    cabeceras = {"Authorization": f"Bearer {api_key}"}
    respuesta = requests.get(url, headers=cabeceras)
    return respuesta.json()


def understand(video_path, api_key):
    subido = upload_video(video_path, api_key)
    file_id = subido["id"]
    while True:
        archivo = get_file(file_id, api_key)
        if archivo["status"] == "ready":
            break
        if archivo["status"] == "rejected":
            return None
        time.sleep(0.5)
    traduccion = start_translation(file_id, api_key)
    traduccion_id = traduccion["id"]
    while True:
        resultado = get_translation(traduccion_id, api_key)
        if resultado["status"] == "completed":
            return resultado["text"]
        if resultado["status"] in ("failed", "canceled"):
            return None
        time.sleep(0.5)


def ask_ai(text, api_key):
    url = "https://api.groq.com/openai/v1/chat/completions"
    cabeceras = {"Authorization": f"Bearer {api_key}"}
    cuerpo = {
        "model": "openai/gpt-oss-120b",
        "max_tokens": 120,
        "messages": [
                                    {"role": "system", "content": "You are deAIf, an AI assistant for Deaf and hard-of-hearing people who sign. Your name is deAIf. If asked who you are, always say you are deAIf. Never say you are ChatGPT or made by OpenAI. You understand Deaf culture and ASL. Reply in one or two short, plain sentences, because your reply will be signed by an avatar."},
            {"role": "user", "content": text},
        ],
    }
    respuesta = requests.post(url, headers=cabeceras, json=cuerpo)
    return respuesta.json()["choices"][0]["message"]["content"]


def chismosear(query, api_key):
    url = "https://api.tavily.com/search"
    cuerpo = {"api_key": api_key, "query": query, "max_results": 3}
    respuesta = requests.post(url, json=cuerpo)
    resultados = respuesta.json().get("results", [])
    return " ".join(item["content"] for item in resultados)[:2000]


def ask_ai_live(text, gkey, tkey):
    contexto = chismosear(text, tkey)
    url = "https://api.groq.com/openai/v1/chat/completions"
    cabeceras = {"Authorization": f"Bearer {gkey}"}
    cuerpo = {
        "model": "openai/gpt-oss-120b",
        "max_tokens": 400,
        "messages": [
            {"role": "system", "content": "You are deAIf, an AI assistant for Deaf people who sign. Your name is deAIf. If asked who you are or your name, always say you are deAIf. Never say you are ChatGPT, GPT, or made by OpenAI. Reply in one or two short, plain sentences. Use the web results below only if relevant to the question, otherwise ignore them. Web results: " + contexto},
            {"role": "user", "content": text},
        ],
    }
    respuesta = requests.post(url, headers=cabeceras, json=cuerpo)
    return respuesta.json()["choices"][0]["message"]["content"]


def glossary_asl(text, api_key):
    url = "https://api.groq.com/openai/v1/chat/completions"
    cabeceras = {"Authorization": f"Bearer {api_key}"}
    cuerpo = {
        "model": "openai/gpt-oss-120b",
        "max_tokens": 300,
        "messages": [
            {"role": "system", "content": "You convert English to ASL gloss. Output ONLY the gloss: uppercase words, ASL word order (topic-comment, time first), no articles, no 'to be'. Example: 'I am going to the store tomorrow' -> 'TOMORROW STORE ME GO'. No explanation."},
            {"role": "user", "content": text},
        ],
    }
    respuesta = requests.post(url, headers=cabeceras, json=cuerpo)
    return respuesta.json()["choices"][0]["message"]["content"].strip()


def mint_client_secret(api_key):
    url = "https://api.sign-speak.com/v1/realtime/client_secrets"
    cabeceras = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json", "Sign-Speak-Beta": "sign-activity-detection"}
    cuerpo = {"session": {"modalities": ["slr"], "slr": {"model": "iris.5.glance", "sign_activity_detection": {"enabled": True, "autotrigger": True}}}}
    respuesta = requests.post(url, headers=cabeceras, json=cuerpo)
    return respuesta.json()


def converse(video_path, sign_key, ai_key):
    texto_señado = understand(video_path, sign_key)
    if texto_señado is None:
        return None
    respuesta_ia = ask_ai(texto_señado, ai_key)
    return texto_señado, respuesta_ia


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/live")
def live():
    return render_template("live.html")


@app.route("/interpreter")
def interpreter():
    return render_template("interpreter.html")


@app.route("/compare")
def compare():
    return render_template("compare.html")


@app.route("/parce")
def parce():
    return "deAIf hecho en Colombia con toda. Un abrazo, parcero."


@app.route("/converse", methods=["POST"])
def converse_route():
    video = request.files["video"]
    video.save("temp_upload.mp4")
    skey = os.environ["SIGN_SPEAK_API_KEY"]
    gkey = os.environ["GROQ_API_KEY"]
    resultado = converse("temp_upload.mp4", skey, gkey)
    if resultado is None:
        texto_señado, respuesta_ia = "Could not read the video.", ""
    else:
        texto_señado, respuesta_ia = resultado
    return render_template("index.html", signed_text=texto_señado, reply=respuesta_ia)


@app.route("/api/converse", methods=["POST"])
def api_converse():
    video = request.files["video"]
    video.save("temp_live.mp4")
    skey = os.environ["SIGN_SPEAK_API_KEY"]
    gkey = os.environ["GROQ_API_KEY"]
    resultado = converse("temp_live.mp4", skey, gkey)
    if resultado is None:
        return jsonify({"signed": "Could not read the video.", "reply": "", "avatar_url": ""})
    texto_señado, respuesta_ia = resultado
    avatar_url = respond(respuesta_ia, skey)
    return jsonify({"signed": texto_señado, "reply": respuesta_ia, "avatar_url": avatar_url or ""})


@app.route("/api/session", methods=["POST"])
def api_session():
    skey = os.environ["SIGN_SPEAK_API_KEY"]
    return jsonify(mint_client_secret(skey))


@app.route("/api/sign", methods=["POST"])
def api_sign():
    text = request.json["text"]
    skey = os.environ["SIGN_SPEAK_API_KEY"]
    return jsonify({"avatar_url": respond(text, skey) or ""})


@app.route("/api/recognize", methods=["POST"])
def api_recognize():
    video = request.files["video"]
    video.save("temp_interp.mp4")
    skey = os.environ["SIGN_SPEAK_API_KEY"]
    text = understand("temp_interp.mp4", skey)
    return jsonify({"text": text or ""})


@app.route("/api/respond", methods=["POST"])
def api_respond():
    text = request.json["text"]
    skey = os.environ["SIGN_SPEAK_API_KEY"]
    gkey = os.environ["GROQ_API_KEY"]
    tkey = os.environ["TAVILY_API_KEY"]
    respuesta_ia = ask_ai_live(text, gkey, tkey)
    avatar_url = respond(respuesta_ia, skey)
    return jsonify({"reply": respuesta_ia, "avatar_url": avatar_url or ""})


@app.route("/api/compare", methods=["POST"])
def api_compare():
    text = request.json["text"]
    skey = os.environ["SIGN_SPEAK_API_KEY"]
    gkey = os.environ["GROQ_API_KEY"]
    gloss = glossary_asl(text, gkey) or text
    english_url = respond(text, skey)
    gloss_url = respond(gloss, skey)
    return jsonify({"english_url": english_url or "", "gloss_url": gloss_url or "", "gloss_text": gloss})


if __name__ == "__main__":
    debug = os.environ.get("FLASK_DEBUG") == "1"
    app.run(debug=debug)