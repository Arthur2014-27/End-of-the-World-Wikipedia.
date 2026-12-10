#!/data/data/com.termux/files/usr/bin/bash
# Instalador da IA Wikipedia offline pro Termux
set -e
REPO="https://raw.githubusercontent.com/Arthur2014-27/ia-wikipedia/main"   # troque Arthur2014-27
PASTA="$HOME/ia-wikipedia"

echo "== Instalando IA Wikipedia offline =="
termux-setup-storage || true
sleep 3
yes | pkg update -y
yes | pkg upgrade -y
pkg install -y python ollama wget procps

mkdir -p "$PASTA" && cd "$PASTA"
for f in servidor_celular.py index.html ia; do wget -q -O "$f" "$REPO/$f"; done
chmod +x ia && cp ia "$PREFIX/bin/ia"

if ! command -v kiwix-serve >/dev/null; then
  echo "Baixando o Kiwix..."
  wget -q -O kiwix.tar.gz https://download.kiwix.org/release/kiwix-tools/kiwix-tools_linux-aarch64.tar.gz
  tar -xzf kiwix.tar.gz
  cp kiwix-tools_linux-aarch64*/kiwix-serve "$PREFIX/bin/"
  rm -rf kiwix.tar.gz kiwix-tools_linux-aarch64*
fi

echo "Baixando a IA (cerca de 1 GB)..."
ollama serve >/dev/null 2>&1 &
sleep 5
ollama pull qwen2.5:1.5b

echo ""
echo "PRONTO! Coloque o arquivo .zim da Wikipedia na pasta Download e digite: ia"
