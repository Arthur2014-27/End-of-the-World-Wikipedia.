# IA Wikipedia offline pro CELULAR (Termux). Sem pip, só Python puro.
# Precisa rodando antes: "ollama serve" e "kiwix-serve --port 8080 arquivo.zim"
import re, html, json, urllib.request, urllib.parse
import xml.etree.ElementTree as ET
from http.server import HTTPServer, BaseHTTPRequestHandler

KIWIX = "http://localhost:8080"
MODELO = "qwen2.5:1.5b"   # leve pra celular

def baixar(url):
    return urllib.request.urlopen(url, timeout=60).read().decode("utf-8", "ignore")

def limpar(t):
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", t, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip()

def buscar(p):
    xml = baixar(f"{KIWIX}/search?pattern={urllib.parse.quote(p)}&format=xml&pageLength=3")
    artigos = []
    for item in ET.fromstring(xml).iter("item"):
        titulo, link = item.findtext("title"), item.findtext("link")
        artigos.append((titulo, limpar(baixar(KIWIX + link))[:2500]))
    return artigos

def perguntar(p):
    artigos = buscar(p)
    ctx = "\n\n".join(f"### {t}\n{x}" for t, x in artigos) or "Nenhum artigo encontrado."
    corpo = json.dumps({"model": MODELO, "stream": False, "messages": [
        {"role": "system", "content": "Responda em português usando só os artigos fornecidos. Se não estiver neles, diga que não encontrou."},
        {"role": "user", "content": f"Artigos:\n{ctx}\n\nPergunta: {p}"}]}).encode()
    req = urllib.request.Request("http://localhost:11434/api/chat", corpo, {"Content-Type": "application/json"})
    resp = json.loads(urllib.request.urlopen(req, timeout=600).read())
    return {"resposta": resp["message"]["content"], "fontes": [t for t, _ in artigos]}

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()
        self.wfile.write(open("index.html", "rb").read())
    def do_POST(self):
        p = json.loads(self.rfile.read(int(self.headers["Content-Length"])))["pergunta"]
        try: dados = perguntar(p)
        except Exception as e: dados = {"resposta": f"Erro: {e}. Confira se o Ollama e o kiwix-serve estão rodando.", "fontes": []}
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
        self.wfile.write(json.dumps(dados).encode())

print("Abra no navegador: http://localhost:8000"); HTTPServer(("0.0.0.0", 8000), H).serve_forever()
