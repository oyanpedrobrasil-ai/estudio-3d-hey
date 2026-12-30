"""Peças usadas pelos outros programas: ler o roteiro, som, imagem e preço."""
import datetime, json, re, subprocess, sys, unicodedata, wave
from pathlib import Path

import numpy as np

SR = 48000
RESPIRO = 0.2          # a voz entra 0,2 s depois do começo do clipe
PRECO = {"480p": 0.05, "720p": 0.10, "1080p": 0.20}   # US$ por segundo, Happy Wan na fal.ai
FIM_DESCONTO = datetime.datetime(2027, 1, 14, tzinfo=datetime.timezone.utc)   # metade do preço até aqui

for s in (sys.stdout, sys.stderr):
    if hasattr(s, "reconfigure"):
        s.reconfigure(encoding="utf-8")


def ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def rodar(args, **k):
    return subprocess.run([ffmpeg(), "-hide_banner", "-loglevel", "error", "-y", *map(str, args)], check=True, **k)


def ler_som(arq, canais=1):
    """Som de qualquer arquivo. Clipe sem trilha de som devolve vazio."""
    r = subprocess.run([ffmpeg(), "-v", "error", "-i", str(arq), "-vn", "-ac", str(canais), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, canais).copy()


def gravar_som(arq, x):
    Path(arq).parent.mkdir(parents=True, exist_ok=True)
    x = np.atleast_2d(x.T).T
    with wave.open(str(arq), "wb") as w:
        w.setnchannels(x.shape[1]); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def envelope(x, passo=480):
    """Volume do som a cada 10 ms."""
    x = x.mean(1) if x.ndim > 1 else x
    n = len(x) // passo
    return np.sqrt((x[: n * passo].reshape(n, passo) ** 2).mean(1) + 1e-12)


def bordas(x, corte_db=-38):
    """Começo e fim da fala, em segundos."""
    e = envelope(x)
    if not len(e):
        return 0.0, 0.0
    i = np.where(e > e.max() * 10 ** (corte_db / 20))[0]
    return i[0] / 100, (i[-1] + 1) / 100


def custo(segundos, res="720p"):
    metade = datetime.datetime.now(datetime.timezone.utc) < FIM_DESCONTO
    return round(segundos * PRECO[res] * (0.5 if metade else 1), 4)


def limpo(p):
    p = unicodedata.normalize("NFD", p.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in p if unicodedata.category(c) != "Mn"))


class Episodio:
    def __init__(self, pasta):
        self.pasta = Path(pasta)
        if not (self.pasta / "roteiro.json").is_file() and (Path("episodios") / pasta / "roteiro.json").is_file():
            self.pasta = Path("episodios") / pasta
        arq = self.pasta / "roteiro.json"
        if not arq.is_file():
            sys.exit(f"Não achei {arq}")
        try:
            self.r = json.loads(arq.read_text(encoding="utf-8-sig"))
        except json.JSONDecodeError as e:
            sys.exit(f"O roteiro.json tem um erro de escrita na linha {e.lineno}: {e.msg}")
        self.planos = self.r.get("planos", [])
        self.por_id = {p["id"]: p for p in self.planos}
        self.res = self.r.get("resolucao", "720p")

    def dito(self, i):
        """O que se ouve no plano: a fala de quem está na cena ou a narração por cima dela."""
        return self.por_id[i].get("fala") or self.por_id[i].get("narracao")

    def quadro(self, i): return self.pasta / "quadros" / f"{i}.png"
    def voz_crua(self, i): return next((f for e in ("mp3", "wav", "m4a") if (f := self.pasta / "vozes" / f"{i}.{e}").is_file()), None)
    def voz(self, i): return self.pasta / "vozes" / "prontas" / f"{i}.wav"
    def clipe(self, i): return self.pasta / "clipes" / f"{i}.mp4"

    def finais(self):
        return self.r.get("finais") or {"final": []}

    def ordem(self, final):
        """Planos comuns + os planos só deste final."""
        so_final = {i for l in self.finais().values() for i in l}
        return [p["id"] for p in self.planos if p["id"] not in so_final] + list(self.finais()[final])

    def erros(self):
        e = []; vistos = set(); gente = self.r.get("personagens", {})
        if not self.planos: e.append("O roteiro não tem planos.")
        if self.res not in PRECO: e.append(f"Resolução {self.res} não existe. Usar 480p, 720p ou 1080p.")
        for p in self.planos:
            i = p.get("id", "?")
            if i in vistos: e.append(f"Plano {i} repetido.")
            vistos.add(i)
            if not re.fullmatch(r"[A-Za-z0-9_-]+", str(i)): e.append(f"Plano {i}: usar só letras, números e traço no id.")
            for c in ("segundos", "lugar", "camera", "acao"):
                if not p.get(c): e.append(f"Plano {i}: falta '{c}'.")
            s = p.get("segundos", 0)
            if not isinstance(s, int) or not 2 <= s <= 15: e.append(f"Plano {i}: 'segundos' tem que ser número inteiro, de 2 a 15.")
            if "dura" in p and (not isinstance(p["dura"], (int, float)) or not 0 < p["dura"] <= s): e.append(f"Plano {i}: 'dura' tem que ser maior que 0 e no máximo {s}, igual a 'segundos'.")
            for q in p.get("personagens", []):
                if q not in gente: e.append(f"Plano {i}: personagem '{q}' não está descrito em 'personagens'.")
            if p.get("fala") and p.get("narracao"): e.append(f"Plano {i}: usar 'fala' ou 'narracao', não os dois.")
            f = p.get("fala") or p.get("narracao")
            if f:
                if p.get("fala") and f.get("quem") not in p.get("personagens", []): e.append(f"Plano {i}: quem fala não está na cena. Se a voz vem de fora, usar 'narracao' no lugar de 'fala'.")
                if not f.get("texto"): e.append(f"Plano {i}: fala sem texto.")
                elif len(f["texto"].split()) / max(s, 1) > 3.8: e.append(f"Plano {i}: texto comprido demais pra {s} s.")
        for n, l in self.finais().items():
            for i in l:
                if i not in vistos: e.append(f"Final '{n}': plano {i} não existe.")
        return e
