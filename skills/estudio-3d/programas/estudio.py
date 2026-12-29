"""Estúdio 3D: do roteiro.json aos clipes.

  estudio.py checar                                confere a instalação e a chave (não mostra a chave)
  estudio.py novo episodios/NOME                   cria a pasta com um roteiro de exemplo
  estudio.py validar EP                            procura erro no roteiro
  estudio.py vozes EP                              tira silêncio das pontas e vê se cada fala cabe
  estudio.py custo EP [IDS]                        preço dos clipes que faltam (não gasta)
  estudio.py pedido EP ID                          mostra o pedido de um plano (não gasta)
  estudio.py animar EP IDS --aprovado 0.25         GASTA. Trava se custar mais que o valor aprovado
  estudio.py baixar EP ID                          retoma um clipe já pago
  estudio.py folha EP quadros|clipes [IDS]         junta as imagens pra conferir mão, rosto e boca
"""
import json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from base import *

ROTA = "alibaba/happy-wan/reference-to-video"
ESTILO = ("polished 3D animated feature film look, big expressive eyes, stylized cartoon proportions, "
          "soft skin shading, cinematic lighting, shallow depth of field")
MODELO = {
    "titulo": "Exemplo", "resolucao": "720p", "estilo": ESTILO,
    "personagens": {"ANA": "young woman with short curly red hair, round glasses, yellow raincoat, green boots"},
    "planos": [
        {"id": "01", "segundos": 4, "personagens": ["ANA"], "lugar": "small cozy bakery at sunrise, warm light",
         "camera": "moving in very slowly and smoothly", "nao_muda": "The bread stays on the counter.",
         "acao": "ANA looks at the bread, lifts her head and speaks, proud and happy.", "som": "quiet bakery",
         "fala": {"quem": "ANA", "jeito": "proud, happy", "texto": "Eu fiz esse pão sozinha!"},
         "zoom": [1.0, 1.12], "foco": [0.5, 0.4]},
        {"id": "02", "segundos": 3, "personagens": ["ANA"], "lugar": "same bakery", "camera": "locked",
         "acao": "The bread slowly deflates. ANA looks at it, surprised.", "som": "soft air hiss", "trecho": [0.1, 2.4]}],
    "finais": {"principal": []},
    "musica": {"arquivo": "", "inicio": 0, "volume_db": -16},
    "efeitos": []}


def chave():
    arq = Path(os.environ.get("ESTUDIO3D_CHAVE", Path.home() / "estudio-3d" / "chave.env"))
    if arq.is_file():
        for l in arq.read_text(encoding="utf-8-sig").splitlines():
            if l.strip().startswith("FAL_KEY="):
                k = l.split("=", 1)[1].strip().strip("\"'")
                if len(k) > 20: return k
    return None


def escolher(ep, ids):
    ruim = [i for i in ids if i not in ep.por_id]
    if ruim: sys.exit("Plano que não existe: " + ", ".join(ruim))
    return ids or [p["id"] for p in ep.planos if not ep.clipe(p["id"]).exists() and not ep.clipe(p["id"]).with_suffix(".json").exists()]


def montar_pedido(ep, i):
    p = ep.por_id[i]; f = p.get("fala"); s = p["segundos"]
    gente = "\n".join(f"{q}: {ep.r['personagens'][q]}" for q in p.get("personagens", [])) or "Nobody. Only what is already in Image 1."
    if f:
        fala = (f"Line. Audio 1 has the real voice at the right moment. The lips of {f['quem']} follow Audio 1 exactly and stop when it ends.\n"
                f"{RESPIRO} s, {f['quem']}, {f.get('jeito', 'natural')}: \"{f['texto']}\"\nOnly {f['quem']} speaks. Everybody else keeps the mouth closed.")
    else:
        fala = "Nobody speaks. No voices. All mouths stay closed."
    return f"""Vertical 9:16 video, {s} seconds, one single continuous shot, no cuts. Style: {ep.r.get('estilo', ESTILO)}.{' Spoken language: Brazilian Portuguese.' if f else ''}

Image 1 is the exact first frame. Copy every face, hairstyle, outfit, object, position and place from it and keep them the same during the whole shot.

Camera: {p['camera']}.

People (only these, nobody else appears):
{gente}

Place: {p['lugar']}.

What never changes: {p.get('nao_muda', 'All objects stay where they are.')}

0.0 to {s}.0 s. {p['acao']}

{fala}

Sound: no music. Only soft sounds of what is visible: {p.get('som', 'quiet room')}.

Avoid: music, subtitles, readable text, letters, numbers, logos, extra people, extra fingers, extra hands or arms, faces changing, objects appearing, disappearing or changing hands on their own, sudden zooms, shaky camera."""


def preparar(ep, i):
    """Quadro cortado em 9:16 e voz já no tempo certo. Devolve (pedido, imagem, som)."""
    p = ep.por_id[i]; d = ep.pasta / "pedidos"; d.mkdir(exist_ok=True)
    if not ep.quadro(i).is_file(): sys.exit(f"Plano {i}: falta a imagem {ep.quadro(i)}")
    img = d / f"{i}.jpg"
    rodar(["-i", ep.quadro(i), "-vf", "crop='min(iw,ih*9/16)':'min(ih,iw*16/9)',scale=1080:1920", "-frames:v", "1", "-q:v", "2", img])
    som = None
    if p.get("fala"):
        if not ep.voz(i).is_file(): sys.exit(f"Plano {i}: falta a voz pronta. Rodar 'vozes' antes.")
        x = ler_som(ep.voz(i))[:, 0]; total = p["segundos"] * SR; ini = int(RESPIRO * SR)
        if ini + len(x) > total: sys.exit(f"Plano {i}: a fala ({len(x)/SR:.1f} s) não cabe em {p['segundos']} s.")
        y = np.zeros(total, np.float32); y[ini:ini + len(x)] = x
        gravar_som(d / f"{i}.wav", y); som = d / f"{i}.mp3"; rodar(["-i", d / f"{i}.wav", "-b:a", "192k", som])
    texto = montar_pedido(ep, i); (d / f"{i}.txt").write_text(texto, encoding="utf-8")
    return texto, img, som


def buscar(fc, reg, destino):
    t = time.time()
    while not isinstance(fc.status(reg["rota"], reg["id"]), fc.Completed):
        if time.time() - t > 3600: return f"ainda gerando. Buscar depois com 'baixar' (já está pago)"
        time.sleep(8)
    tmp = destino.with_suffix(".parte")
    urllib.request.urlretrieve(fc.result(reg["rota"], reg["id"])["video"]["url"], tmp); tmp.replace(destino)
    return "pronto"


def animar(ep, ids, aprovado):
    if ep.erros(): sys.exit("O roteiro tem erro. Rodar 'validar' antes.")
    ids = escolher(ep, ids)
    for i in ids:
        if ep.clipe(i).exists() or ep.clipe(i).with_suffix(".json").exists():
            sys.exit(f"Plano {i} já foi pedido. Pra refazer, guardar o clipe antigo e o .json dele com outro nome.")
    total = sum(custo(ep.por_id[i]["segundos"], ep.res) for i in ids)
    print(f"{len(ids)} clipe(s), US$ {total:.2f}")
    if aprovado is None: sys.exit("Nada foi gerado. Falta --aprovado VALOR, depois de a pessoa dizer que pode.")
    if total > aprovado + 0.006: sys.exit(f"Nada foi gerado. Custa mais que os US$ {aprovado:.2f} aprovados.")
    k = chave()
    if not k: sys.exit("Falta colar a chave da fal.ai no arquivo chave.env.")
    prontos = {i: preparar(ep, i) for i in ids}      # confere tudo antes de gastar
    os.environ["FAL_KEY"] = k
    import fal_client as fc
    ep.clipe("x").parent.mkdir(exist_ok=True)

    def um(i):
        texto, img, som = prontos[i]
        ped = {"prompt": texto, "resolution": ep.res, "aspect_ratio": "9:16", "duration": ep.por_id[i]["segundos"],
               "audio": True, "reference_image_urls": [fc.upload_file(str(img))]}
        if som: ped["reference_audio_urls"] = [fc.upload_file(str(som))]
        h = fc.submit(ROTA, arguments=ped); reg = {"rota": ROTA, "id": h.request_id, "usd": custo(ped["duration"], ep.res)}
        ep.clipe(i).with_suffix(".json").write_text(json.dumps(reg), encoding="utf-8")
        return buscar(fc, reg, ep.clipe(i))

    falhou = False
    with ThreadPoolExecutor(4) as ex:
        for i, t in [(i, ex.submit(um, i)) for i in ids]:
            try: print(f"Plano {i}: {t.result()}", flush=True)
            except Exception as e: falhou = True; print(f"Plano {i}: deu erro. {type(e).__name__}: {str(e)[:300]}", flush=True)
    if falhou: sys.exit("Plano com arquivo .json já foi enviado: usar 'baixar', não mandar de novo.")


def vozes(ep):
    ruim = 0
    for p in ep.planos:
        i = p["id"]
        if not ep.dito(i): continue
        f = ep.voz_crua(i); entra = RESPIRO if p.get("fala") else p["narracao"].get("em", RESPIRO)
        if not f: print(f"Plano {i}: falta a voz (vozes/{i}.mp3)"); ruim += 1; continue
        x = ler_som(f)[:, 0]; a, b = bordas(x); x = x[int(max(0, a - .02) * SR):int((b + .05) * SR)]
        e = envelope(x); x = x * min(0.1 / max(np.sqrt((e[e > e.max() * .1] ** 2).mean()), 1e-4), .95 / max(np.abs(x).max(), 1e-4))
        n = min(240, len(x) // 4); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
        gravar_som(ep.voz(i), x); d = len(x) / SR; quer = int(np.ceil(d + entra + .3)); cabe = d + entra + (0 if p.get("fala") else .2) <= p["segundos"]
        ruim += not cabe
        print(f"Plano {i}: {d:.2f} s em {p['segundos']} s. " + ("ok" if quer == p["segundos"] else f"sugestão: {max(2, quer)} s" if cabe else f"NÃO CABE, usar {quer} s"))
    return ruim


def folha(ep, tipo, ids):
    import cv2
    from PIL import Image, ImageDraw
    ids = ids or [p["id"] for p in ep.planos]; saida = ep.pasta / "conferir"; saida.mkdir(exist_ok=True); L, A = 360, 640
    if tipo == "quadros":
        ims = [(i, Image.open(ep.quadro(i)).convert("RGB")) for i in ids if ep.quadro(i).is_file()]; grupos = [("quadros", ims)]
    else:
        grupos = []
        for i in ids:
            if not ep.clipe(i).is_file(): continue
            c = cv2.VideoCapture(str(ep.clipe(i))); n = int(c.get(7)); fps = c.get(5) or 24; ims = []
            for k in np.linspace(0, max(0, n - 2), 10).astype(int):
                c.set(1, int(k)); ok, q = c.read()
                if ok: ims.append((f"{i}  {k / fps:.1f}s", Image.fromarray(q[..., ::-1])))
            grupos.append((f"clipe-{i}", ims))
    for nome, ims in grupos:
        if not ims: continue
        col = min(5, len(ims)); f = Image.new("RGB", (col * L, -(-len(ims) // col) * A)); d = ImageDraw.Draw(f)
        for k, (t, im) in enumerate(ims):
            im.thumbnail((L, A)); x, y = k % col * L, k // col * A; f.paste(im, (x, y)); d.rectangle((x, y, x + 74, y + 16), fill="black"); d.text((x + 4, y + 2), t, fill="white")
        a = saida / f"{nome}.jpg"; f.save(a, quality=90); print(a)


def main():
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == "checar":
        import subprocess                  # cada peça à parte, pra não misturar avisos do Mac
        for m in ("cv2", "faster_whisper", "fal_client", "PIL"):
            if subprocess.run([sys.executable, "-c", f"import {m}"], capture_output=True).returncode: sys.exit(f"Falta instalar: {m}. Refazer o passo 3 de guias/instalar.md.")
        print("Programas: tudo certo."); ffmpeg(); print("Vídeo: tudo certo.")
        print("Chave da fal.ai:", "encontrada." if chave() else "ainda não colada."); return
    if len(a) < 2: sys.exit(__doc__)
    if a[0] == "novo":
        p = Path(a[1])
        if (p / "roteiro.json").exists(): sys.exit("Esse episódio já existe.")
        for s in ("quadros", "vozes", "clipes", "musica", "efeitos", "saida"): (p / s).mkdir(parents=True, exist_ok=True)
        (p / "roteiro.json").write_text(json.dumps(MODELO, ensure_ascii=False, indent=2), encoding="utf-8"); print("Criado:", p); return
    ep = Episodio(a[1]); resto = a[2:]; aprovado = None
    if "--aprovado" in resto:
        k = resto.index("--aprovado")
        try: aprovado = float(resto[k + 1].replace(",", "."))
        except (IndexError, ValueError): sys.exit("Depois de --aprovado vem o valor em dólar. Exemplo: --aprovado 0.25")
        del resto[k:k + 2]
    if a[0] == "validar":
        e = ep.erros(); print("\n".join(e) if e else f"Roteiro certo: {len(ep.planos)} planos, {sum(p['segundos'] for p in ep.planos)} s de clipe."); sys.exit(bool(e))
    elif a[0] == "vozes": sys.exit(bool(vozes(ep)))
    elif a[0] == "custo":
        ids = escolher(ep, resto); s = sum(ep.por_id[i]["segundos"] for i in ids)
        print(f"{len(ids)} clipe(s), {s} s em {ep.res}: US$ {custo(s, ep.res):.2f}")
    elif a[0] == "pedido" and resto:
        escolher(ep, resto); print(montar_pedido(ep, resto[0]))
    elif a[0] == "animar": animar(ep, resto, aprovado)
    elif a[0] == "baixar" and resto:
        r = ep.clipe(resto[0]).with_suffix(".json")
        if not r.is_file(): sys.exit("Esse plano não tem pedido pago guardado.")
        if not chave(): sys.exit("Falta colar a chave da fal.ai no arquivo chave.env.")
        os.environ["FAL_KEY"] = chave(); import fal_client as fc
        print(buscar(fc, json.loads(r.read_text(encoding="utf-8")), ep.clipe(resto[0])))
    elif a[0] == "folha" and resto and resto[0] in ("quadros", "clipes"): folha(ep, resto[0], resto[1:])
    else: sys.exit(__doc__)


if __name__ == "__main__":
    main()
