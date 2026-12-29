"""Cria uma imagem pelo Codex, na conta ChatGPT da pessoa.

  imagem.py --pedido pedido.txt --saida quadros/01.png [--ref ana.png --ref padaria.png]
"""
import argparse, shutil, subprocess, sys, tempfile
from pathlib import Path

from PIL import Image

a = argparse.ArgumentParser(); a.add_argument("--pedido", required=True); a.add_argument("--saida", required=True); a.add_argument("--ref", action="append", default=[]); a = a.parse_args()
codex = shutil.which("codex")
if not codex: sys.exit("O Codex não está instalado. Ver guias/instalar.md, ou gerar no chatgpt.com.")
saida = Path(a.saida).resolve()
if saida.exists(): sys.exit(f"{saida} já existe. Guardar a antiga com outro nome antes de refazer.")
refs = [Path(r).resolve() for r in a.ref]
for r in refs:
    if not r.is_file(): sys.exit(f"Não achei a referência {r}")
with tempfile.TemporaryDirectory() as t:
    cmd = [codex, "exec", "--skip-git-repo-check", "--sandbox", "workspace-write", "-C", t]
    for r in refs: cmd += ["-i", str(r)]
    pedido = ("Use your built-in image generation tool to create exactly one image. Do not draw it with code. "
              "The attached images, if any, are references: keep the same faces, outfits, objects and place. "
              "After generating, copy the original generated file to ./imagem.png in the current folder.\n\n" + Path(a.pedido).read_text(encoding="utf-8"))
    r = subprocess.run(cmd + ["-"], input=pedido, capture_output=True, text=True, encoding="utf-8", errors="replace")
    f = Path(t) / "imagem.png"
    if not f.is_file(): sys.exit("A imagem não saiu. O Codex respondeu:\n" + (r.stdout + r.stderr)[-1200:])
    im = Image.open(f); im.load(); saida.parent.mkdir(parents=True, exist_ok=True); im.convert("RGB").save(saida); print(f"{saida}  {im.width}x{im.height}")
