"""Desmonta um vídeo de referência: acha cada corte, tira a foto de cada plano e escreve o que é falado.

  referencia.py VIDEO_OU_LINK episodios/NOME [--idioma en]
  referencia.py VIDEO episodios/NOME --cortes 1.9,3.83,4.83     refaz com os cortes certos (segundo em que cada plano começa)

Cria em episodios/NOME/referencia/: NN.jpg e NN-fim.jpg de cada plano, planos.json, folha.jpg
e tempo-1.jpg, tempo-2.jpg... (4 fotos por segundo do vídeo inteiro, pra conferir os cortes).
"""
import json, re, shutil, sys
from pathlib import Path

import cv2
from PIL import Image, ImageDraw

from base import *


def cortes(video):
    """Quadros onde a cena troca. Corte = mudança bem maior que a dos quadros vizinhos."""
    c = cv2.VideoCapture(str(video)); fps = c.get(5) or 30; ant = None; D = [0.0]; n = 0
    while True:
        ok, q = c.read()
        if not ok: break
        q = cv2.resize(q, (64, 112)); hsv = cv2.cvtColor(q, cv2.COLOR_BGR2HSV); h = cv2.calcHist([hsv], [0, 1], None, [16, 8], [0, 180, 0, 256]); cv2.normalize(h, h, 1, 0, cv2.NORM_L1); g = cv2.cvtColor(q, cv2.COLOR_BGR2GRAY).astype(np.float32)
        if ant: D.append(float(np.abs(g - ant[0]).mean() / 255 + .5 * cv2.compareHist(h, ant[1], cv2.HISTCMP_BHATTACHARYYA)))
        ant = (g, h); n += 1
    if not n: sys.exit("Não consegui abrir o vídeo.")
    D = np.array(D); R = [0]
    for k in range(1, n):
        viz = np.concatenate([D[max(0, k - 8):k], D[k + 1:k + 9]]); base = np.median(viz) if len(viz) else 0
        if D[k] > .16 and D[k] > 3 * base + .05 and D[k] == D[max(0, k - 3):k + 4].max() and k - R[-1] >= fps * .3: R.append(k)
    return R + [n], fps


def baixar(link, ep):
    """Baixa o vídeo do link com o yt-dlp, sem login."""
    ep.mkdir(parents=True, exist_ok=True); destino = ep / "original.mp4"
    if destino.exists(): sys.exit(f"Já existe {destino}. Usar esse arquivo no lugar do link.")
    uvx = shutil.which("uvx") or next((str(p) for n in ("uvx", "uvx.exe") if (p := Path.home() / ".local" / "bin" / n).is_file()), None)
    if not uvx: sys.exit("Não achei o uvx. Pedir o arquivo do vídeo pra pessoa.")
    r = subprocess.run([uvx, "yt-dlp", "--no-playlist", "--ffmpeg-location", ffmpeg(), "-S", "ext:mp4:m4a", "--remux-video", "mp4", "-o", str(ep / "original.%(ext)s"), "--", link])
    if r.returncode or not destino.is_file(): sys.exit("Não consegui baixar por esse link. Pedir o arquivo do vídeo pra pessoa.")
    return destino


def tempo(video, pasta, fps, n):
    """Folhas com 4 fotos por segundo. É nelas que aparece o corte que o programa perdeu."""
    c = cv2.VideoCapture(str(video)); L, A, col, por = 135, 240, 12, 72; quer = [int(k * fps / 4) for k in range(int(n / fps * 4) + 1) if int(k * fps / 4) < n]; ims = []; q = -1
    for alvo in quer:
        while q < alvo:
            ok, im = c.read(); q += 1
            if not ok: break
        if not ok: break
        im = Image.fromarray(im[..., ::-1]); im.thumbnail((L, A)); ims.append((f"{alvo / fps:.2f}", im))
    for f in range(0, len(ims), por):
        g = ims[f:f + por]; folha = Image.new("RGB", (col * L, -(-len(g) // col) * A)); d = ImageDraw.Draw(folha)
        for k, (t, im) in enumerate(g):
            x, y = k % col * L, k // col * A; folha.paste(im, (x, y)); d.rectangle((x, y, x + 36, y + 14), fill="black"); d.text((x + 3, y + 1), t, fill="white")
        folha.save(pasta / f"tempo-{f // por + 1}.jpg", quality=88)


def main():
    a = sys.argv[1:]
    if len(a) < 2: sys.exit(__doc__)
    pasta = Path(a[1]) / "referencia"; idioma = a[a.index("--idioma") + 1] if "--idioma" in a else None
    certos = None
    if "--cortes" in a:
        try: certos = sorted({float(t) for t in a[a.index("--cortes") + 1].split(",") if t.strip()})
        except (IndexError, ValueError): sys.exit("Depois de --cortes vão os segundos com ponto, separados por vírgula. Exemplo: --cortes 1.9,3.83")
    video = baixar(a[0], Path(a[1])) if re.match(r"https?://", a[0]) else Path(a[0])
    if not video.is_file(): sys.exit(f"Não achei {video}")
    pasta.mkdir(parents=True, exist_ok=True); R, fps = cortes(video)
    if certos is not None:
        n = R[-1]; R = sorted({0, n} | {q for t in certos if 0 < (q := round(t * fps)) < n})
        fora = [t for t in certos if round(t * fps) >= n]
        if fora: sys.exit(f"Corte depois do fim do vídeo ({n / fps:.2f} s): {fora}")
    for v in pasta.iterdir():                 # fotos da rodada anterior
        if re.fullmatch(r"\d+(-fim)?\.jpg|tempo-\d+\.jpg", v.name): v.unlink()
    tempo(video, pasta, fps, R[-1]); som = ler_som(video); pal = []
    if len(som) > SR // 2:
        from faster_whisper import WhisperModel
        seg, info = WhisperModel("small", device="cpu", compute_type="int8").transcribe(som[::3, 0], language=idioma, word_timestamps=True)
        pal = [(w.word.strip(), max(w.start, w.end - .06)) for s in seg for w in s.words]; print("Idioma:", info.language)
    c = cv2.VideoCapture(str(video)); P = []; ims = []
    for k, (i, f) in enumerate(zip(R, R[1:]), 1):
        fotos = []
        for nome, q in ((f"{k:02d}.jpg", min(i + 2, f - 1)), (f"{k:02d}-fim.jpg", max(i, f - 3))):
            c.set(1, q); ok, im = c.read()
            if ok: cv2.imwrite(str(pasta / nome), im); fotos.append(Image.fromarray(im[..., ::-1]))
        t0, t1 = i / fps, f / fps
        P.append({"plano": f"{k:02d}", "comeca": round(t0, 2), "dura": round(t1 - t0, 2), "fala": " ".join(p for p, t in pal if t0 <= t < t1)})
        ims += [(f"{k:02d}  {t1 - t0:.1f}s", x) for x in fotos]
    (pasta / "planos.json").write_text(json.dumps(P, ensure_ascii=False, indent=1), encoding="utf-8")
    L, A, col = 216, 384, 8; folha = Image.new("RGB", (col * L, -(-len(ims) // col) * A)); d = ImageDraw.Draw(folha)
    for k, (t, im) in enumerate(ims):
        im.thumbnail((L, A)); x, y = k % col * L, k // col * A; folha.paste(im, (x, y)); d.rectangle((x, y, x + 62, y + 15), fill="black"); d.text((x + 3, y + 2), t, fill="white")
    folha.save(pasta / "folha.jpg", quality=88)
    print(f"{len(P)} planos em {R[-1] / fps:.1f} s")
    for p in P: print(f"{p['plano']}  {p['comeca']:6.2f}  {p['dura']:.2f} s  {p['fala']}" + ("   << LONGO, CONFERIR" if certos is None and p["dura"] > 3 else ""))
    if certos is None: print("Conferir os cortes nas folhas tempo-N.jpg. Faltou ou sobrou corte: rodar de novo com --cortes.")


if __name__ == "__main__":
    main()
