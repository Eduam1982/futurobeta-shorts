"""Genera voz con Gemini TTS. Uso: GKEY=... python3 gtts.py <voz> <salida.wav> <archivo_texto> [modelo]
La llave se lee de la variable de entorno GKEY (no se guarda en archivos)."""
import os, sys, json, base64, wave, urllib.request
voice, out, txtf = sys.argv[1], sys.argv[2], sys.argv[3]
model = sys.argv[4] if len(sys.argv) > 4 else "gemini-3.8-flash-tts"
text = open(txtf).read().strip()
prompt = ("Lee en español latinoamericano neutro, como un divulgador de tecnología cercano y con energía, "
          "ritmo ágil y natural, sin pausas largas:\n" + text)
body = {"contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseModalities": ["AUDIO"],
                             "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                             data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GKEY"]})
try:
    r = json.load(urllib.request.urlopen(req, timeout=180))
except urllib.error.HTTPError as e:
    print("ERROR", e.code, e.read().decode()[:400]); sys.exit(1)
part = r["candidates"][0]["content"]["parts"][0]["inlineData"]
pcm = base64.b64decode(part["data"]); rate = 24000
if "rate=" in part.get("mimeType", ""): rate = int(part["mimeType"].split("rate=")[1].split(";")[0])
with wave.open(out, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(pcm)
print("ok", out, round(len(pcm) / 2 / rate, 1), "s", r.get("usageMetadata", {}))
