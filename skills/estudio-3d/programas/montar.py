"""Monta o vídeo: voz na boca, cortes, aproximação, efeitos, música e legenda.

  montar.py EP info                 tempos de cada plano, sem gerar vídeo
  montar.py EP foto FINAL T1 T2..   fotos do vídeo com legenda nesses segundos
  montar.py EP tudo [FINAL]         gera com e sem legenda em saida/
  montar.py EP conferir             ouve os vídeos prontos e compara com o roteiro
"""
import difflib, json, re, subprocess, sys, tempfile
from pathlib import Path

import cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from base import *

W, H, FPS = 1080, 1920, 24
LARGURA_TEXTO, CENTRO_TEXTO = 864, 1395      # dentro da área livre do Reels
db = lambda v: 10 ** (v / 20)
_zap = None


def ouvir(som16, prompt=None):
    global _zap
    if _zap is None:
        from faster_whisper import WhisperModel
        _zap = WhisperModel("small", device="cpu", compute_type="int8")
    seg, _ = _zap.transcribe(som16, language="pt", word_timestamps=True, initial_prompt=prompt)
    return [(w.word.strip(), w.start, w.end) for s in seg for w in s.words]


def tempos(ep, i):
    """Tempo de cada palavra do roteiro dentro da voz pronta (guarda pra não ouvir de novo)."""
    texto = ep.dito(i)["texto"]; g = ep.voz(i).with_suffix(".json"); x = ler_som(ep.voz(i))[:, 0]
    if g.is_file():
        d = json.loads(g.read_text(encoding="utf-8"))
        if d["texto"] == texto and abs(d["dur"] - len(x) / SR) < .01: return d["palavras"]
    alvo = texto.split(); ouv = ouvir(x[::3], texto); t = [None] * len(alvo)
    for b in difflib.SequenceMatcher(None, [limpo(p) for p in alvo], [limpo(o[0]) for o in ouv], autojunk=False).get_matching_blocks():
        for k in range(b.size): t[b.a + k] = [float(ouv[b.b + k][1]), float(ouv[b.b + k][2])]
    dur = len(x) / SR; k = 0
    while k < len(alvo):                      # palavra que não foi entendida: divide o espaço pelo tamanho
        if t[k]: k += 1; continue
        f = k
        while f < len(alvo) and not t[f]: f += 1
        a = t[k - 1][1] if k else 0.0; b = t[f][0] if f < len(alvo) else dur; b = max(b, a + .05 * (f - k))
        peso = np.cumsum([0] + [len(p) for p in alvo[k:f]]) / sum(len(p) for p in alvo[k:f])
        if (b - a) / (f - k) < .1:             # não sobrou tempo pra elas: a escuta falhou, vale o tamanho das palavras
            t = pelo_tamanho(x, alvo); break
        for n in range(k, f): t[n] = [a + (b - a) * peso[n - k], a + (b - a) * peso[n - k + 1]]
        k = f
    r = [[p, round(a, 3), round(b, 3)] for p, (a, b) in zip(alvo, t)]
    g.write_text(json.dumps({"texto": texto, "dur": dur, "palavras": r}, ensure_ascii=False), encoding="utf-8"); return r


def pelo_tamanho(x, alvo):
    """Divide a fala pelo tamanho das palavras, contando só onde há voz e pulando as pausas."""
    e = envelope(x); on = np.flatnonzero(e > e.max() * .03); corte = np.cumsum([0] + [len(p) for p in alvo]) / sum(map(len, alvo)) * (len(on) - 1)
    return [[float(on[int(a) + (k > 0)]) / 100, float(on[int(b)] + 1) / 100] for k, (a, b) in enumerate(zip(corte, corte[1:]))]


def frases(v):
    """Pedaços da voz separados por pausa, em centésimos de segundo. Pedaço curtinho gruda no vizinho."""
    k = np.where(v > v.max() * .02)[0]; g = [[k[0], k[0] + 1]]
    for j in k[1:]:
        if j - g[-1][1] > 8 and g[-1][1] - g[-1][0] >= 30: g.append([j, j + 1])
        else: g[-1][1] = j + 1
    if len(g) > 1 and g[-1][1] - g[-1][0] < 30: g[-2][1] = g.pop()[1]
    return [(int(a), int(b)) for a, b in g]


def achar_boca(ep, i):
    """Em que segundo do clipe entra cada frase. Compara a nossa voz com a voz que saiu no clipe.
    Devolve ([(começo na voz, fim na voz, segundo no clipe)], nota de 0 a 1)."""
    p = ep.por_id[i]; liso = lambda x: np.convolve(x, np.ones(7) / 7, "same"); cru = envelope(ler_som(ep.voz(i))); s = ler_som(ep.clipe(i))
    F = frases(cru); em = p.get("voz_em")
    if isinstance(em, list):                  # um tempo pra cada frase
        if len(em) != len(F): sys.exit(f"Plano {i}: 'voz_em' tem {len(em)} tempo(s), mas a voz tem {len(F)} frase(s).")
        return [(a / 100, b / 100, float(k)) for (a, b), k in zip(F, em)], 1.0
    if em is not None: return [(0.0, len(cru) / 100, float(em))], 1.0
    if len(s) < SR // 2: return [(0.0, len(cru) / 100, RESPIRO)], 0.0
    c = liso(np.concatenate([envelope(s), np.zeros(60)])); cru = liso(cru); R = []; notas = []; desvio = None; livre = 0
    for a, b in F:
        v = cru[a:b] - cru[a:b].mean(); melhor = (None, -1.0)
        faixa = range(0, 120) if desvio is None else range(max(livre - 4, a + desvio - 45), a + desvio + 46)
        for k in faixa:
            if k < 0 or k + len(v) > len(c): continue
            q = c[k:k + len(v)]; q = q - q.mean(); n = np.sqrt((q ** 2).sum() * (v ** 2).sum())
            if n > 0 and (r := float((q * v).sum() / n)) > melhor[1]: melhor = (k, r)
        k = melhor[0] if melhor[1] > .5 else a + (desvio if desvio is not None else int(RESPIRO * 100))
        k = max(k, livre); desvio = k - a; livre = k + b - a; notas.append(melhor[1]); R.append((a / 100, b / 100, k / 100))
    if min(notas) < .6 and (P := pelas_palavras(ep, i, F, s)): return P
    return R, min(notas)


def pelas_palavras(ep, i, F, s):
    """O clipe falou em outro ritmo: ouve o clipe e encaixa cada frase pelas palavras dela."""
    pal = tempos(ep, i); ouv = ouvir(s[::3, 0], ep.dito(i)["texto"]); par = {}
    for b in difflib.SequenceMatcher(None, [limpo(p[0]) for p in pal], [limpo(o[0]) for o in ouv], autojunk=False).get_matching_blocks():
        for k in range(b.size): par[b.a + k] = ouv[b.b + k]
    if len(par) < .7 * len(pal): return None
    R = []; livre = 0
    for a, b in ((a / 100, b / 100) for a, b in F):
        d = [(o[1] + o[2] - p[1] - p[2]) / 2 for k, p in enumerate(pal) if (o := par.get(k)) and a <= (p[1] + p[2]) / 2 <= b]
        if not d: return None
        k = max(livre, a + float(np.median(d))); livre = k + b - a; R.append((a, b, k))
    return R, len(par) / len(pal)


def no_clipe(R, t):
    """Leva um tempo da voz pro tempo do clipe."""
    a, b, k = next((x for x in R if t <= x[1]), R[-1]); return k + max(0, t - a)


def duracao(arq):
    c = cv2.VideoCapture(str(arq)); return c.get(7) / (c.get(5) or 24)


def linha(ep, final, _g={}):
    """Onde cada plano entra no vídeo e que pedaço do clipe usa."""
    L = []; quadro = 0
    for i in ep.ordem(final):
        p = ep.por_id[i]; antes, depois = p.get("folga", [.08, .12])
        if not ep.clipe(i).is_file(): sys.exit(f"Falta o clipe do plano {i}.")
        if i not in _g:
            dur = duracao(ep.clipe(i)); boca = nota = None
            if p.get("fala"):
                if not ep.voz(i).is_file(): sys.exit(f"Falta a voz pronta do plano {i}.")
                boca, nota = achar_boca(ep, i); u = boca[-1]; a, b = boca[0][2] - antes, u[2] + u[1] - u[0] + depois
            elif p.get("narracao"):              # voz de fora: não procura boca, e o plano dura o bastante pra ela caber
                if not ep.voz(i).is_file(): sys.exit(f"Falta a voz pronta do plano {i}.")
                v = len(ler_som(ep.voz(i))) / SR; em = p["narracao"].get("em", RESPIRO); a, b = p.get("trecho", [.1, 0]); b = max(b, a + em + v + depois)
                if a + em + v > dur: sys.exit(f"Plano {i}: a narração não cabe no clipe. Diminuir 'em' ou o começo do 'trecho', ou encurtar o texto.")
                boca, nota = [(0.0, v, a + em)], 1.0
            else: a, b = p.get("trecho", [.1, dur - .1])
            falta = p.get("dura", 0) - (b - a)
            if p.get("dura") and "folga" not in p and "trecho" not in p:   # mesma duração do vídeo original, sem cortar a voz
                if boca is None: b = min(dur, a + p["dura"])
                elif falta > 0: b = min(dur, b + falta); a = max(0, min(a, b - p["dura"]))
            _g[i] = (max(0, a), min(dur, b), boca, nota)
        a, b, boca, nota = _g[i]; n = max(1, round((b - a) * FPS))
        L.append(dict(id=i, p=p, a=a, n=n, q0=quadro, t=quadro / FPS, boca=boca, nota=nota)); quadro += n
    return L


def fonte():
    f = ImageFont.truetype(str(Path(__file__).parent / "fonte" / "Montserrat-Variable.ttf"), 68); f.set_variation_by_axes([750]); return f


FONTE = fonte()
largura = lambda t: FONTE.getbbox(t)[2] - FONTE.getbbox(t)[0]


def blocos(pal):
    """Junta de 1 a 3 palavras, quebrando na pontuação e no limite da tela."""
    B = []; g = []
    for k, (p, a, b) in enumerate(pal):
        g.append((p, a, b)); cheio = len(g) == 3 or p[-1] in ".,!?…:;"
        if not cheio and k + 1 < len(pal): cheio = largura(" ".join([q[0] for q in g] + [pal[k + 1][0]]).upper()) > LARGURA_TEXTO
        if cheio or k + 1 == len(pal): B.append([g[0][1], g[-1][2], re.sub(r"[.,;:]+$", "", " ".join(q[0] for q in g)).upper()]); g = []
    return B


def legendas(ep, L):
    C = []
    for l in L:
        if not ep.dito(l["id"]) or l["p"].get("legenda") is False: continue
        pal = tempos(ep, l["id"]); d = l["t"] - l["a"]; fim = l["t"] + l["n"] / FPS
        X = [[d + no_clipe(l["boca"], a), d + no_clipe(l["boca"], b), t] for a, b, t in blocos(pal)]
        X[0][0] = d + l["boca"][0][2]
        for k, x in enumerate(X): x[1] = X[k + 1][0] if k + 1 < len(X) and X[k + 1][0] - x[1] < .35 else min(x[1] + .12, fim)
        C += X
    return C


_arte = {}
def escrever(q, t, C):
    c = next((c for c in C if c[0] <= t < c[1]), None)
    if not c: return q
    if c[2] not in _arte:
        x0, _, x1, _ = FONTE.getbbox(c[2]); im = Image.new("L", (x1 - x0 + 80, 150)); ImageDraw.Draw(im).text((40 - x0, 34), c[2], font=FONTE, fill=255)
        im = im if im.width <= W else im.resize((W, 150))
        s = np.asarray(im.filter(ImageFilter.GaussianBlur(7)), np.float32) / 255; _arte[c[2]] = (np.asarray(im, np.float32) / 255, np.clip(s * 1.2, 0, .8))
    a, s = _arte[c[2]]; k = min(1, (t - c[0] + .03) / .13); h, w = a.shape; x, y = (W - w) // 2, CENTRO_TEXTO - h // 2
    z = q[y:y + h, x:x + w].astype(np.float32) * (1 - s * k)[..., None]; q[y:y + h, x:x + w] = (z * (1 - a * k)[..., None] + 255 * (a * k)[..., None]).astype(np.uint8); return q


def quadros(ep, l):
    """Quadros do plano, já com a aproximação lenta. Defeito na borda se esconde com zoom e foco."""
    p = l["p"]; z0, z1 = p.get("zoom", [1.0, 1.1]); fx, fy = p.get("foco", [.5, .42]); fx1, fy1 = p.get("foco_fim", [fx, fy])
    c = cv2.VideoCapture(str(ep.clipe(l["id"]))); fps = c.get(5) or 24; lido = -1; q = None
    for k in range(l["n"]):
        alvo = int((l["a"] + k / FPS) * fps + .5)
        while lido < alvo:
            ok, n = c.read()
            if not ok: break
            q = n; lido += 1
        if q is None: sys.exit(f"Não consegui ler o clipe do plano {l['id']}.")
        u = k / max(1, l["n"] - 1); z = max(1, z0 + (z1 - z0) * u); h, w = q.shape[:2]; e = max(W / w, H / h) * z; ww, hh = W / e, H / e
        x = min(max((fx + (fx1 - fx) * u) * w - ww / 2, 0), w - ww); y = min(max((fy + (fy1 - fy) * u) * h - hh / 2, 0), h - hh)
        yield np.ascontiguousarray(cv2.warpAffine(q, np.float32([[e, 0, -x * e], [0, e, -y * e]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)[..., ::-1])


def forca(x):
    e = envelope(x); return float(np.sqrt((e[e >= e.max() * .1] ** 2).mean())) if len(e) else 1e-4


def somar(alvo, x, t):
    p = int(round(t * SR))
    if p < 0: x = x[-p:]; p = 0
    x = x[:len(alvo) - p]; alvo[p:p + len(x)] += x


def som(ep, L):
    N = int((L[-1]["q0"] + L[-1]["n"]) / FPS * SR); voz = np.zeros((N, 2), np.float32); resto = voz.copy(); fala = np.zeros(N // 480 + 1); ref = .1
    for l in L:
        p = l["p"]
        if ep.dito(l["id"]):
            x = np.repeat(ler_som(ep.voz(l["id"])), 2, 1); x *= ref / forca(x)
            for a, b, k in l["boca"]:
                y = x[max(0, int((a - .02) * SR)):int((b + .03) * SR)].copy(); n = min(480, len(y) // 4); y[:n] *= np.linspace(0, 1, n)[:, None]; y[-n:] *= np.linspace(1, 0, n)[:, None]
                t = l["t"] + k - l["a"] - min(a, .02); somar(voz, y, t); fala[max(0, int(t * 100) - 8):int((t + len(y) / SR) * 100) + 8] = 1
        if not p.get("fala") and p.get("som_do_clipe", True):
            x = ler_som(ep.clipe(l["id"]), 2)[int(l["a"] * SR):][:int(l["n"] / FPS * SR)]
            if len(x) > 4800 and forca(x) > 1e-4:
                x = np.clip(x * min(6, .4 * ref / forca(x)), -.5, .5); x[:480] *= np.linspace(0, 1, 480)[:, None]; x[-480:] *= np.linspace(1, 0, 480)[:, None]; somar(resto, x, l["t"])
    onde = {l["id"]: l["t"] for l in L}
    for e in ep.r.get("efeitos", []):
        if e["plano"] not in onde: continue
        x = ler_som(ep.pasta / e["arquivo"], 2)
        if not len(x): sys.exit(f"Não consegui abrir o efeito {e['arquivo']}")
        x = x[:int(e.get("dura", 99) * SR)]; x *= ref * db(e.get("volume_db", -8)) / max(envelope(x).max(), 1e-4); n = min(2400, len(x) // 3); x[len(x) - n:] *= np.linspace(1, 0, n)[:, None]; somar(resto, x, onde[e["plano"]] + e.get("em", 0))
    m = ep.r.get("musica") or {}
    if m.get("arquivo"):
        x = ler_som(ep.pasta / m["arquivo"], 2)[int(m.get("inicio", 0) * SR):]
        if not len(x): sys.exit("Não consegui abrir a música.")
        if len(x) < N: print("Aviso: a música é mais curta que o vídeo e vai acabar antes.")
        x = x[:N]; x = x * ref * db(m.get("volume_db", -16)) / forca(x); baixa = np.convolve(np.pad(1 - .3 * fala, 10, "edge"), np.ones(21) / 21, "valid")
        resto[:len(x)] += x * np.interp(np.arange(len(x)), np.arange(len(baixa)) * 480, baixa)[:, None]
    x = voz + resto; n = min(int(.3 * SR), N); x[-n:] *= np.linspace(1, 0, n)[:, None]; return x * min(1, .95 / max(np.abs(x).max(), 1e-4))


def lufs(arq, antes=""):
    r = subprocess.run([ffmpeg(), "-hide_banner", "-nostats", "-i", str(arq), "-vn", "-af", antes + "ebur128", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])


LIMITE = "alimiter=limit=0.8:level=disabled"


def achar_ganho(wav):
    """Quanto aumentar pra sair em -14 LUFS, já contando o que o limitador segura."""
    g = -14 - lufs(wav)
    for _ in range(3):
        d = -14 - lufs(wav, f"volume={g:.2f}dB,{LIMITE},")
        if abs(d) < .1: break
        g += d
    return g


def gravador():
    """No Mac usa o chip de vídeo, que é bem mais rápido. Sem ele, grava pelo processador."""
    r = subprocess.run([ffmpeg(), "-v", "error", "-f", "lavfi", "-i", f"color=s={W}x{H}:r={FPS}:d=0.3", "-pix_fmt", "yuv420p", "-c:v", "h264_videotoolbox", "-b:v", "12M", "-f", "null", "-"], capture_output=True) if sys.platform == "darwin" else None
    return ["-c:v", "h264_videotoolbox", "-b:v", "12M"] if r and not r.returncode else ["-c:v", "libx264", "-crf", "17", "-preset", "fast"]


def gerar(ep, final):
    L = linha(ep, final); C = legendas(ep, L); out = ep.pasta / "saida"; out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        wav = Path(t) / "som.wav"; gravar_som(wav, som(ep, L)); ganho = achar_ganho(wav); video = gravador(); canos = []
        for nome, caps in (("com", C), ("sem", [])):
            a = out / f"{final}-{nome}-legenda.mp4"
            canos.append((a, caps, subprocess.Popen([ffmpeg(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(wav),
                "-map", "0:v", "-map", "1:a", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                *video, "-af", f"volume={ganho:.2f}dB,{LIMITE},aresample=48000", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(a)], stdin=subprocess.PIPE)))
        for n, l in enumerate(L, 1):
            print(f"{final}: gravando cena {n} de {len(L)}", flush=True)
            for k, q in enumerate(quadros(ep, l)):
                for _, caps, c in canos: c.stdin.write((escrever(q.copy(), (l["q0"] + k) / FPS, caps) if caps else q).tobytes())
        for a, _, c in canos:
            c.stdin.close()
            if c.wait(): sys.exit(f"Deu erro ao gravar {a}")
            print(f"{a}  {duracao(a):.1f} s, volume {lufs(a):.1f} LUFS", flush=True)


def main():
    if len(sys.argv) < 3: sys.exit(__doc__)
    ep = Episodio(sys.argv[1]); acao = sys.argv[2]; resto = sys.argv[3:]
    if ep.erros(): sys.exit("\n".join(ep.erros()))
    if acao in ("foto", "tudo") and resto and resto[0] not in ep.finais(): sys.exit("Finais que existem: " + ", ".join(ep.finais()))
    if acao == "info":
        for f in ep.finais():
            L = linha(ep, f); print(f"\n{f}: {(L[-1]['q0'] + L[-1]['n']) / FPS:.1f} s")
            for l in L: print(f"  {l['t']:6.2f}  plano {l['id']}  {l['n'] / FPS:.2f} s" + (f"  voz em {', '.join(f'{x[2]:.2f}' for x in l['boca'])} s" + ("  CONFERIR A BOCA" if l["nota"] < .6 else "") if l["boca"] is not None else "  sem fala") + (f"  << ORIGINAL TEM {l['p']['dura']:.2f} s" if l["p"].get("dura") and abs(l["n"] / FPS - l["p"]["dura"]) > .3 else ""))
            for a, b, x in legendas(ep, L):
                if not .25 <= b - a <= 2.5: print(f"  CONFERIR A LEGENDA em {a:.2f} s: \"{x}\" fica {b - a:.2f} s na tela")
    elif acao == "foto" and len(resto) > 1:
        L = linha(ep, resto[0]); C = legendas(ep, L); (ep.pasta / "conferir").mkdir(exist_ok=True)
        for t in map(float, resto[1:]):
            l = [l for l in L if l["t"] <= t][-1]; k = min(l["n"] - 1, int((t - l["t"]) * FPS)); q = next(q for n, q in enumerate(quadros(ep, l)) if n == k)
            a = ep.pasta / "conferir" / f"foto-{t:.1f}.jpg"; Image.fromarray(escrever(q, t, C)).save(a, quality=92); print(a)
    elif acao == "tudo":
        for f in resto[:1] or ep.finais(): gerar(ep, f)
    elif acao == "conferir":
        for f in ep.finais():
            a = ep.pasta / "saida" / f"{f}-com-legenda.mp4"
            if not a.is_file(): print(f"{f}: ainda não foi montado."); continue
            quer = [limpo(p) for i in ep.ordem(f) if ep.dito(i) for p in ep.dito(i)["texto"].split()]; foi = [limpo(p[0]) for p in ouvir(ler_som(a)[::3, 0])]
            print(f"{f}: {duracao(a):.1f} s, {lufs(a):.1f} LUFS, falas batendo {difflib.SequenceMatcher(None, quer, foi, autojunk=False).ratio():.0%}\n  Ouvi: {' '.join(foi)}")
    else: sys.exit(__doc__)


if __name__ == "__main__":
    main()
