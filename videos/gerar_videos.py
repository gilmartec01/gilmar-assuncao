#!/usr/bin/env python3
"""Gera os anuncios de 10s para o painel de LED (768x1154) da SunSafe.

Todos os anuncios usam o mesmo layout: a moldura (moldura.png), as mesmas
transicoes, etiquetas, titulos e a barra de chamada. So mudam as midias e
os textos, definidos em anuncios.json.

Uso:
    python3 gerar_videos.py                  # gera todos os anuncios
    python3 gerar_videos.py limpeza_placas   # gera so esse id
    python3 gerar_videos.py --previa         # gera so uma folha de previa (PNG)
"""
import json
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

BASE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- config
W, H = 768, 1154                 # resolucao do painel
WIN_X, WIN_Y = 16, 145           # janela transparente da moldura
WIN_W, WIN_H = 736, 864
FPS = 30
DUR = 10.0
N = int(FPS * DUR)
TRANS = 0.35                     # duracao da transicao entre cenas
ZMAX = 1.14                      # zoom maximo (efeito Ken Burns)

LARANJA = (255, 122, 0)
LARANJA_CLARO = (255, 176, 50)
AMARELO = (255, 205, 60)
BRANCO = (245, 247, 250)
FUNDO = (6, 10, 16)
CORES = {
    "laranja": LARANJA,
    "vermelho": (222, 45, 40),
    "verde": (34, 170, 80),
}

FONTES = "/usr/share/fonts/opentype/inter/"
F_TITULO = FONTES + "InterDisplay-BlackItalic.otf"
F_FORTE = FONTES + "InterDisplay-ExtraBoldItalic.otf"
F_TEXTO = FONTES + "InterDisplay-Bold.otf"


def fonte(caminho, tam):
    return ImageFont.truetype(caminho, tam)


# ---------------------------------------------------------------- easing
def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def prog(t, ini, dur):
    return clamp((t - ini) / dur)


def ease_out_cubic(p):
    return 1 - (1 - p) ** 3


def ease_in_cubic(p):
    return p ** 3


def ease_in_out(p):
    return 3 * p * p - 2 * p * p * p


def ease_out_back(p, s=1.70158):
    p -= 1
    return p * p * ((s + 1) * p + s) + 1


def com_alpha(img, a):
    if a >= 0.999:
        return img
    if a <= 0.001:
        return None
    r, g, b, al = img.split()
    al = al.point(lambda v: int(v * a))
    return Image.merge("RGBA", (r, g, b, al))


def colar(dest, img, x, y, alpha=1.0):
    img = com_alpha(img, alpha)
    if img is None:
        return
    dest.alpha_composite(img, (int(round(x)), int(round(y))))


def escalar(img, esc):
    if abs(esc - 1) < 0.003:
        return img
    return img.resize((max(1, int(img.width * esc)), max(1, int(img.height * esc))),
                      Image.BICUBIC)


# ---------------------------------------------------------------- texto
def medir(txt, f):
    bb = f.getbbox(txt)
    return bb[2] - bb[0], bb[3] - bb[1], bb


def quebrar(txt, f, largura):
    linhas = []
    for parte in txt.split("\n"):
        atual = ""
        for p in parte.split():
            teste = (atual + " " + p).strip()
            if medir(teste, f)[0] <= largura or not atual:
                atual = teste
            else:
                linhas.append(atual)
                atual = p
        if atual:
            linhas.append(atual)
    return linhas


def bloco_texto(txt, caminho, tam_max, largura, max_linhas, cor, tam_min=28,
                entrelinha=1.0):
    """Texto centralizado com sombra forte; diminui a fonte ate caber."""
    tam = tam_max
    while True:
        f = fonte(caminho, tam)
        linhas = quebrar(txt, f, largura)
        cabe = len(linhas) <= max_linhas and all(medir(l, f)[0] <= largura for l in linhas)
        if cabe or tam <= tam_min:
            break
        tam -= 2
    alt_linha = int(tam * entrelinha)
    larg = max(medir(l, f)[0] for l in linhas) + 40
    alt = alt_linha * len(linhas) + 40
    texto = Image.new("RGBA", (larg, alt), (0, 0, 0, 0))
    d = ImageDraw.Draw(texto)
    for i, l in enumerate(linhas):
        w, _, bb = medir(l, f)
        d.text(((larg - w) / 2 - bb[0], 16 + i * alt_linha - bb[1] + (alt_linha - tam) * 0.5),
               l, font=f, fill=cor)
    # sombra para ler bem em cima de foto
    sombra = Image.new("RGBA", texto.size, (0, 0, 0, 0))
    sombra.putalpha(texto.getchannel("A").filter(ImageFilter.MaxFilter(5))
                    .filter(ImageFilter.GaussianBlur(6)).point(lambda v: min(255, v * 2)))
    out = Image.new("RGBA", texto.size, (0, 0, 0, 0))
    out.alpha_composite(sombra, (2, 4))
    out.alpha_composite(texto)
    return out


# ---------------------------------------------------------------- elementos
def etiqueta(txt, cor=LARANJA):
    f = fonte(F_FORTE, 32)
    tw, th, bb = medir(txt.upper(), f)
    w, h = tw + 64, 58
    img = Image.new("RGBA", (w + 10, h + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(16, 6), (w + 14, 6), (w + 0, h + 6), (2, h + 6)], fill=(0, 0, 0, 120))
    d.polygon([(14, 0), (w + 10, 0), (w - 4, h), (0, h)], fill=cor + (255,))
    d.text(((w + 10 - tw) / 2 - bb[0], (h - th) / 2 - bb[1]), txt.upper(),
           font=f, fill=BRANCO + (255,))
    return img


def barra_cta(txt):
    w, h = 668, 88
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 22, fill=LARANJA + (255,))
    d.rounded_rectangle((5, 5, w - 6, h - 6), 18, outline=(255, 200, 120, 255), width=2)
    tam = 42
    while True:
        f = fonte(F_TITULO, tam)
        tw, th, bb = medir(txt.upper(), f)
        if tw <= w - 140 or tam <= 24:
            break
        tam -= 2
    x = (w - tw - 56) / 2
    d.text((x - bb[0], (h - th) / 2 - bb[1]), txt.upper(), font=f, fill=BRANCO + (255,))
    ax, ay = x + tw + 34, h / 2
    d.polygon([(ax - 18, ay - 10), (ax + 18, ay - 10), (ax, ay + 14)], fill=BRANCO + (255,))
    return img


def brilho_estrela(tam=90):
    """Estrela de 4 pontas (reflexo de limpeza)."""
    img = Image.new("RGBA", (tam, tam), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c, r, e = tam / 2, tam / 2 - 2, tam * 0.07
    d.polygon([(c, c - r), (c + e, c - e), (c + r, c), (c + e, c + e),
               (c, c + r), (c - e, c + e), (c - r, c), (c - e, c - e)], fill=(255, 255, 255, 255))
    glow = img.getchannel("A").filter(ImageFilter.GaussianBlur(6))
    out = Image.new("RGBA", (tam, tam), (255, 240, 200, 0))
    out.putalpha(glow)
    out.alpha_composite(img)
    return out


def alca_divisoria():
    r = 38
    img = Image.new("RGBA", (r * 2 + 8, r * 2 + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = r + 4
    d.ellipse((c - r, c - r, c + r, c + r), fill=LARANJA + (255,), outline=BRANCO + (255,), width=5)
    d.polygon([(c - 26, c), (c - 8, c - 13), (c - 8, c + 13)], fill=BRANCO + (255,))
    d.polygon([(c + 26, c), (c + 8, c - 13), (c + 8, c + 13)], fill=BRANCO + (255,))
    return img


def degrade_inferior():
    """Escurece a parte de baixo da janela para o texto aparecer bem."""
    mask = Image.new("L", (1, WIN_H), 0)
    ini = int(WIN_H * 0.45)
    for y in range(WIN_H):
        k = clamp((y - ini) / (WIN_H - ini))
        mask.putpixel((0, y), int(235 * (k ** 1.3)))
    mask = mask.resize((WIN_W, WIN_H))
    img = Image.new("RGBA", (WIN_W, WIN_H), FUNDO + (0,))
    img.putalpha(mask)
    topo = Image.new("L", (1, WIN_H), 0)
    for y in range(160):
        topo.putpixel((0, y), int(110 * (1 - y / 160) ** 1.5))
    topo = topo.resize((WIN_W, WIN_H))
    escuro = Image.new("RGBA", (WIN_W, WIN_H), FUNDO + (0,))
    escuro.putalpha(topo)
    img.alpha_composite(escuro)
    return img


# ---------------------------------------------------------------- midias
def cobrir(img, foco_y=0.5, foco_x=0.5):
    """Recorta a imagem na proporcao da janela e escala com folga para zoom."""
    img = ImageOps.exif_transpose(img).convert("RGB")
    alvo = WIN_W / WIN_H
    w, h = img.size
    if w / h > alvo:
        nw = int(h * alvo)
        x0 = int(clamp(foco_x * w - nw / 2, 0, w - nw))
        img = img.crop((x0, 0, x0 + nw, h))
    else:
        nh = int(w / alvo)
        y0 = int(clamp(foco_y * h - nh / 2, 0, h - nh))
        img = img.crop((0, y0, w, y0 + nh))
    return img.resize((int(WIN_W * ZMAX), int(WIN_H * ZMAX)), Image.LANCZOS)


def enquadrar(base, z):
    """z de 1 (imagem toda) a ZMAX (mais perto)."""
    cw, ch = base.width * (1 / z), base.height * (1 / z)
    cx, cy = base.width / 2, base.height / 2
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return base.resize((WIN_W, WIN_H), Image.BICUBIC, box=box).convert("RGBA")


def ler_video(caminho, dur_alvo, foco_y=0.5, trecho=None, recorte=None, foco_x=0.5):
    """Decodifica o video ja recortado/escalado e esticado para dur_alvo segundos.

    trecho:  [inicio, fim] em segundos do video original (padrao: video todo)
    recorte: [x0, y0, x1, y1] em fracoes (0-1) da imagem original, para usar so
             uma parte dela (ex: tirar textos ou tarjas do video original)
    """
    info = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                           "-show_entries", "stream=width,height:format=duration",
                           "-of", "json", caminho], capture_output=True, text=True, check=True)
    js = json.loads(info.stdout)
    vw, vh = js["streams"][0]["width"], js["streams"][0]["height"]
    t0, t1 = trecho if trecho else (0.0, float(js["format"]["duration"]))
    rx0, ry0, rx1, ry1 = recorte if recorte else (0, 0, 1, 1)
    ax, ay = rx0 * vw, ry0 * vh
    aw, ah = (rx1 - rx0) * vw, (ry1 - ry0) * vh
    alvo = WIN_W / WIN_H
    if aw / ah > alvo:
        cw, ch = int(ah * alvo) // 2 * 2, int(ah) // 2 * 2
        x0 = int(ax + clamp(foco_x * aw - cw / 2, 0, aw - cw))
        y0 = int(ay)
    else:
        cw, ch = int(aw) // 2 * 2, int(aw / alvo) // 2 * 2
        x0 = int(ax)
        y0 = int(ay + clamp(foco_y * ah - ch / 2, 0, ah - ch))
    fw, fh = int(WIN_W * ZMAX), int(WIN_H * ZMAX)
    fator = dur_alvo / (t1 - t0)
    vf = (f"trim=start={t0}:end={t1},setpts=PTS-STARTPTS,setpts={fator:.4f}*PTS,"
          f"fps={FPS},crop={cw}:{ch}:{x0}:{y0},scale={fw}:{fh}:flags=lanczos")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", caminho, "-an", "-vf", vf,
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    tam = fw * fh * 3
    return [Image.frombytes("RGB", (fw, fh), raw[i:i + tam])
            for i in range(0, len(raw) - tam + 1, tam)]


# ---------------------------------------------------------------- cenas
class Cena:
    def __init__(self, cfg, inicio):
        self.cfg = cfg
        self.inicio = inicio
        self.dur = cfg["dur"]
        self.fim = inicio + self.dur
        tipo = cfg["tipo"]
        foco = cfg.get("foco_y", 0.5)
        self.zoom = cfg.get("zoom", [1.0, 1.1])
        if tipo == "video":
            visivel = self.dur + (TRANS if inicio > 0 else 0)
            self.quadros = ler_video(os.path.join(BASE, cfg["midia"]), visivel, foco,
                                     cfg.get("trecho"), cfg.get("recorte"),
                                     cfg.get("foco_x", 0.5))
        elif tipo == "antes_depois":
            self.antes = cobrir(Image.open(os.path.join(BASE, cfg["antes"])),
                                cfg.get("foco_y_antes", foco))
            self.depois = cobrir(Image.open(os.path.join(BASE, cfg["depois"])),
                                 cfg.get("foco_y_depois", foco))
            self.alca = alca_divisoria()
            self.tag_antes = etiqueta(cfg.get("etiqueta_antes", "Antes"), CORES["vermelho"])
        elif tipo == "galeria":
            # varias fotos em cortes rapidos; cada item pode ser "arquivo" ou
            # {"arquivo": ..., "foco_y": ..., "foco_x": ...}
            self.fotos = []
            for m in cfg["midias"]:
                m = m if isinstance(m, dict) else {"arquivo": m}
                self.fotos.append(cobrir(Image.open(os.path.join(BASE, m["arquivo"])),
                                         m.get("foco_y", foco), m.get("foco_x", 0.5)))
        else:
            self.foto = cobrir(Image.open(os.path.join(BASE, cfg["midia"])), foco,
                               cfg.get("foco_x", 0.5))
        self._flash = 0.0
        cor = CORES.get(cfg.get("cor_etiqueta", "laranja"), LARANJA)
        self.tag = etiqueta(cfg["etiqueta"], cor) if cfg.get("etiqueta") else None
        self.titulo = bloco_texto(cfg["titulo"].upper(), F_TITULO, 76, 680, 2,
                                  BRANCO + (255,)) if cfg.get("titulo") else None
        self.sub = bloco_texto(cfg["subtitulo"], F_FORTE, 40, 660, 2,
                               LARANJA_CLARO + (255,), tam_min=26) if cfg.get("subtitulo") else None
        self.cta = barra_cta(cfg["cta"]) if cfg.get("cta") else None
        self.estrela = brilho_estrela()
        self.brilhos = cfg.get("brilhos", [])

    # tempo local: 0 = inicio da cena (pode ser negativo durante a transicao)
    def fundo(self, tl):
        tipo = self.cfg["tipo"]
        p = clamp((tl + TRANS) / (self.dur + TRANS))
        z = self.zoom[0] + (self.zoom[1] - self.zoom[0]) * p
        if tipo == "video":
            i = int((tl + (TRANS if self.inicio > 0 else 0)) * FPS)
            i = max(0, min(len(self.quadros) - 1, i))
            return enquadrar(self.quadros[i], z)
        if tipo == "antes_depois":
            a = enquadrar(self.antes, z)
            d = enquadrar(self.depois, z)
            ini, dur = self.cfg.get("varredura", [0.35, 1.3])
            pv = ease_in_out(prog(tl, ini, dur))
            x = int(pv * WIN_W)
            if x > 0:
                a.paste(d.crop((0, 0, x, WIN_H)), (0, 0))
            self._x_div = x
            self._pv = pv
            return a
        if tipo == "galeria":
            pre = TRANS if self.inicio > 0 else 0
            vis = self.dur + pre
            n = len(self.fotos)
            seg = vis / n
            pos = clamp(tl + pre, 0, vis - 1e-6)
            k = int(pos / seg)
            pk = (pos - k * seg) / seg
            zk = self.zoom[0] + (self.zoom[1] - self.zoom[0]) * pk
            # flash branco rapido em cada corte (menos no primeiro)
            dt = pos - k * seg
            self._flash = (1 - clamp(dt / 0.14)) * 0.55 if k > 0 else 0.0
            return enquadrar(self.fotos[k], zk)
        return enquadrar(self.foto, z)

    def render(self, tl, sombra):
        win = self.fundo(tl)
        tipo = self.cfg["tipo"]
        if self._flash > 0.01:
            win.alpha_composite(Image.new("RGBA", (WIN_W, WIN_H),
                                          (255, 255, 255, int(255 * self._flash))))

        if tipo == "antes_depois" and 0 < self._pv < 1:
            x = self._x_div
            linha = Image.new("RGBA", (14, WIN_H), (0, 0, 0, 0))
            ImageDraw.Draw(linha).rectangle((4, 0, 9, WIN_H), fill=BRANCO + (255,))
            colar(win, linha.filter(ImageFilter.GaussianBlur(1)), x - 7, 0)
            colar(win, self.alca, x - self.alca.width / 2, WIN_H * 0.40 - self.alca.height / 2)

        # reflexos brilhando sobre a placa limpa
        for k, (bx, by, atraso) in enumerate(self.brilhos):
            fase = tl - atraso
            if fase <= 0:
                continue
            if tipo == "antes_depois" and bx * WIN_W > getattr(self, "_x_div", WIN_W):
                continue
            pulso = math.sin(clamp(fase / 0.9) * math.pi) if fase < 0.9 else \
                0.35 + 0.35 * math.sin((fase - 0.9) * 5 + k)
            est = escalar(self.estrela, 0.4 + 0.8 * pulso).rotate(fase * 40, resample=Image.BICUBIC)
            colar(win, est, bx * WIN_W - est.width / 2, by * WIN_H - est.height / 2, clamp(pulso + 0.1))

        if self.cfg.get("escurecer", True):
            win.alpha_composite(sombra)
        else:
            # so escurece o topo (etiqueta); o resto do video fica limpo
            win.alpha_composite(sombra.crop((0, 0, WIN_W, 170)), (0, 0))

        # etiquetas
        if self.tag is not None:
            p = ease_out_cubic(prog(tl, 0.1, 0.45))
            colar(win, self.tag, -self.tag.width + p * (self.tag.width + 26), 26, p)
        if tipo == "antes_depois":
            # "ANTES" no canto direito some quando a divisoria passa por ele
            p_in = ease_out_cubic(prog(tl, 0.0, 0.35))
            vis = 1 - clamp((getattr(self, "_pv", 0) - 0.62) / 0.12)
            tw = self.tag_antes.width
            colar(win, self.tag_antes, WIN_W - 26 - tw + (1 - p_in) * (tw + 30), 26, p_in * vis)

        # titulo e subtitulo
        y = 548 if self.cta is not None else 566
        if "centro_titulo_y" in self.cfg and self.titulo is not None:
            # titulo centralizado numa altura especifica, com tarja escura atras
            y = self.cfg["centro_titulo_y"] - self.titulo.height / 2
            p = ease_out_cubic(prog(tl, 0.1, 0.4))
            tarja = Image.new("RGBA", (WIN_W, int(self.titulo.height - 12)), FUNDO + (175,))
            colar(win, tarja, 0, y + 6, p)
        if self.titulo is not None:
            p = ease_out_cubic(prog(tl, 0.2, 0.5))
            colar(win, self.titulo, WIN_W / 2 - self.titulo.width / 2, y + (1 - p) * 70, p)
            y += self.titulo.height - 22
        if self.sub is not None:
            p = ease_out_cubic(prog(tl, 0.45, 0.5))
            colar(win, self.sub, WIN_W / 2 - self.sub.width / 2, y + (1 - p) * 40, p)

        # barra de chamada (aponta para o telefone)
        if self.cta is not None:
            p = prog(tl, 0.55, 0.45)
            if p > 0:
                e = ease_out_back(p, 1.6)
                pulso = 1 + 0.035 * math.sin((tl - 1.0) * 2 * math.pi * 1.6) if tl > 1.0 else 1
                cta = escalar(self.cta, max(0.02, e * pulso))
                yc = WIN_H - self.cta.height - 22 + (self.cta.height - cta.height) / 2
                colar(win, cta, WIN_W / 2 - cta.width / 2, yc, clamp(p * 2))
        return win


def faixa_diagonal(p, entrando_da_esquerda=True):
    """Mascara diagonal com faixa laranja (mesma inclinacao do logo).
    p=0 nada coberto, p=1 tudo coberto."""
    inc = WIN_H * 0.35
    total = WIN_W + inc + 30
    cobre = p * total
    mask = Image.new("L", (WIN_W, WIN_H), 0)
    faixa = Image.new("RGBA", (WIN_W, WIN_H), (0, 0, 0, 0))
    dm, df = ImageDraw.Draw(mask), ImageDraw.Draw(faixa)
    if entrando_da_esquerda:
        x = cobre - inc            # borda inferior da frente
        dm.polygon([(-inc - 40, WIN_H), (x, WIN_H), (x + inc, 0), (-inc - 40, 0)], fill=255)
        df.polygon([(x - 28, WIN_H), (x, WIN_H), (x + inc, 0), (x + inc - 28, 0)],
                   fill=LARANJA + (255,))
    else:
        x = WIN_W + inc - cobre
        dm.polygon([(x, WIN_H), (WIN_W + inc, WIN_H), (WIN_W + inc, 0), (x + inc, 0)], fill=255)
        df.polygon([(x, WIN_H), (x + 28, WIN_H), (x + 28 + inc, 0), (x + inc, 0)],
                   fill=LARANJA + (255,))
    return mask, faixa


class Anuncio:
    def __init__(self, cfg):
        self.cfg = cfg
        self.moldura = Image.open(os.path.join(BASE, "moldura.png")).convert("RGBA")
        self.sombra = degrade_inferior()
        self.cenas, t = [], 0.0
        for c in cfg["cenas"]:
            self.cenas.append(Cena(c, t))
            t += c["dur"]
        if abs(t - DUR) > 0.01:
            print(f"aviso: cenas de '{cfg['id']}' somam {t:.2f}s (esperado {DUR:.0f}s)")
        self.preto = Image.new("RGBA", (WIN_W, WIN_H), FUNDO + (255,))

    def quadro(self, i):
        t = i / FPS
        k = 0
        while k < len(self.cenas) - 1 and t >= self.cenas[k].fim:
            k += 1
        atual = self.cenas[k]
        win = atual.render(t - atual.inicio, self.sombra)

        # transicao para a proxima cena
        if k + 1 < len(self.cenas) and t > atual.fim - TRANS:
            prox = self.cenas[k + 1]
            p = ease_in_out((t - (atual.fim - TRANS)) / TRANS)
            nova = prox.render(t - prox.inicio, self.sombra)
            mask, faixa = faixa_diagonal(p, True)
            win = Image.composite(nova, win, mask)
            win.alpha_composite(faixa)

        # abertura (0-0.45s) e fechamento (9.55-10s) para o loop do painel
        if t < 0.45:
            mask, faixa = faixa_diagonal(ease_in_cubic(1 - t / 0.45), False)
            win = Image.composite(self.preto, win, mask)
            win.alpha_composite(faixa)
        elif t > DUR - 0.45:
            mask, faixa = faixa_diagonal(ease_out_cubic((t - (DUR - 0.45)) / 0.45), True)
            win = Image.composite(self.preto, win, mask)
            win.alpha_composite(faixa)

        frame = Image.new("RGBA", (W, H), FUNDO + (255,))
        frame.alpha_composite(win, (WIN_X, WIN_Y))
        frame.alpha_composite(self.moldura)
        return frame.convert("RGB")


def gerar(cfg, previa=False):
    a = Anuncio(cfg)
    saida = os.path.join(BASE, "saida")
    os.makedirs(saida, exist_ok=True)
    if previa:
        tempos = cfg.get("tempos_previa", [1.6, 3.8, 6.0, 9.0])
        folha = Image.new("RGB", (W * len(tempos) + 20 * (len(tempos) - 1), H), (40, 40, 40))
        for k, tp in enumerate(tempos):
            folha.paste(a.quadro(int(tp * FPS)), (k * (W + 20), 0))
        caminho = os.path.join(saida, f"previa_{cfg['id']}.png")
        folha.save(caminho)
        print("previa:", caminho)
        return
    caminho = os.path.join(saida, f"{cfg['id']}.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
           "-profile:v", "high", "-level", "4.0", "-movflags", "+faststart", "-an", caminho]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(N):
        proc.stdin.write(a.quadro(i).tobytes())
    proc.stdin.close()
    proc.wait()
    print("video:", caminho)


def main():
    with open(os.path.join(BASE, "anuncios.json"), encoding="utf-8") as fh:
        anuncios = json.load(fh)
    ids = [x for x in sys.argv[1:] if not x.startswith("--")]
    previa = "--previa" in sys.argv
    for cfg in anuncios:
        if ids and cfg["id"] not in ids:
            continue
        gerar(cfg, previa)


if __name__ == "__main__":
    main()
