"""Verifica que una voz generada diga SOLO el texto del guion (sin instrucciones leídas en voz alta).
Transcribe el audio completo con Gemini y lo compara con el texto esperado.
Uso: GKEY=... python3 verificar_voz.py textos.txt N voz/SN.wav
Sale con código 1 si encuentra instrucciones o si la transcripción se parece poco al guion.
La llave se lee de la variable de entorno GKEY (nunca se guarda en archivos)."""
import os, sys, json, base64, subprocess, urllib.request, re, difflib, time, unicodedata

PROHIBIDAS = ["lee en", "lee este texto", "divulgador", "ritmo agil", "pausa larga", "solo genera",
              "espanol latinoamericano", "al final de cada linea", "en voz alta"]

def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9 ]+", " ", s)

def transcribir(wav):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-ac", "1", "-ar", "16000", "-b:a", "48k", "/tmp/_v.mp3"], check=True)
    b = base64.b64encode(open("/tmp/_v.mp3", "rb").read()).decode()
    body = {"contents": [{"parts": [{"text": "Transcribe exactamente, palabra por palabra, todo lo que se dice en este audio en español. Escribe los números con palabras. Solo la transcripción."},
                                    {"inlineData": {"mimeType": "audio/mp3", "data": b}}]}]}
    for intento in range(4):
        for m in ["gemini-flash-lite-latest", "gemini-flash-latest"]:
            try:
                r = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                                           data=json.dumps(body).encode(),
                                           headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GKEY"]})
                j = json.load(urllib.request.urlopen(r, timeout=180))
                return j["candidates"][0]["content"]["parts"][0]["text"]
            except Exception:
                pass
        time.sleep(20)
    raise SystemExit("No se pudo transcribir")

if __name__ == "__main__":
    txt, n, wav = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    esperado = open(txt).read().strip().split("\n")[n - 1]
    t = transcribir(wav)
    tn, en = norm(t), norm(esperado)
    malas = [p for p in PROHIBIDAS if p in tn and p not in en]
    sim = difflib.SequenceMatcher(None, en.split(), tn.split()).ratio()
    print(f"S{n}: parecido {sim:.2f} | inicio: {t.strip()[:80]}")
    if malas:
        print("  INSTRUCCIONES LEIDAS EN VOZ ALTA:", malas); sys.exit(1)
    if sim < 0.75:
        print("  PARECIDO BAJO: revisar a mano"); sys.exit(1)
    print("  OK")
