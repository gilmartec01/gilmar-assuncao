#!/usr/bin/env python3
"""Gera os videos de 10s para o painel de LED (768x1154) da SunSafe.

Todos os videos usam o mesmo layout e a mesma moldura (moldura.png);
so o conteudo do produto muda, lido de produtos.json.

Uso:
    python3 gerar_videos.py                 # gera todos os produtos
    python3 gerar_videos.py produto1        # gera so o produto com esse id
    python3 gerar_videos.py --previa        # gera so quadros de previa (PNG)
"""
import json
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- config
W, H = 768, 1154                 # resolucao do painel
WIN_X, WIN_Y = 16, 145           # janela transparente da moldura
WIN_W, WIN_H = 736, 864
FPS = 30
DUR = 10.0
N = int(FPS * DUR)

LARANJA = (255, 122, 0)
LARANJA_CLARO = (255, 170, 40)
AMARELO = (255, 205, 60)
BRANCO = (245, 247, 250)
FUNDO_TOPO = (16, 26, 38)
FUNDO_BASE = (6, 10, 16)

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


# ---------------------------------------------------------------- texto
def medir(txt, f):
    bb = f.getbbox(txt)
    return bb[2] - bb[0], bb[3] - bb[1], bb


def quebrar(txt, f, largura):
    palavras, linhas, atual = txt.split(), [], ""
    for p in palavras:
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
                sombra=True, entrelinha=1.02):
    """Renderiza texto centralizado, diminuindo a fonte ate caber."""
    tam = tam_max
    while True:
        f = fonte(caminho, tam)
        linhas = quebrar(txt, f, largura)
        cabe = len(linhas) <= max_linhas and all(
            medir(l, f)[0] <= largura for l in linhas)
        if cabe or tam <= tam_min:
            break
        tam -= 2
    alt_linha = int(tam * entrelinha)
    larg = max(medir(l, f)[0] for l in linhas) + 24
    alt = alt_linha * len(linhas) + 24
    img = Image.new("RGBA", (larg, alt), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, l in enumerate(linhas):
        w, _, bb = medir(l, f)
        x = (larg - w) / 2 - bb[0]
        y = 8 + i * alt_linha - bb[1] + (alt_linha - tam) * 0.5
        if sombra:
            d.text((x + 3, y + 4), l, font=f, fill=(0, 0, 0, 170))
        d.text((x, y), l, font=f, fill=cor)
    return img


# ---------------------------------------------------------------- camadas fixas
def gradiente_vertical(w, h, c1, c2):
    img = Image.new("RGB", (1, h))
    for y in range(h):
        k = y / (h - 1)
        img.putpixel((0, y), tuple(int(c1[i] + (c2[i] - c1[i]) * k)
                                   for i in range(3)))
    return img.resize((w, h)).convert("RGBA")


def brilho_radial(raio, cor, forca=1.0):
    tam = raio * 2
    mask = Image.new("L", (tam, tam), 0)
    d = ImageDraw.Draw(mask)
    passos = 60
    for i in range(passos):
        k = i / passos
        r = raio * (1 - k)
        v = int(255 * forca * (k ** 1.6))
        d.ellipse((raio - r, raio - r, raio + r, raio + r), fill=v)
    mask = mask.filter(ImageFilter.GaussianBlur(raio * 0.08))
    img = Image.new("RGBA", (tam, tam), cor + (0,))
    img.putalpha(mask)
    return img


def raios_de_sol(tam, n=18, cor=LARANJA, alpha=26):
    img = Image.new("RGBA", (tam, tam), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = tam / 2
    for i in range(n):
        a0 = (i / n) * 2 * math.pi
        a1 = a0 + math.pi / n * 0.9
        pts = [(c, c),
               (c + math.cos(a0) * tam, c + math.sin(a0) * tam),
               (c + math.cos(a1) * tam, c + math.sin(a1) * tam)]
        d.polygon(pts, fill=cor + (alpha,))
    # some nas bordas
    mask = brilho_radial(tam // 2, (0, 0, 0), 1.0).getchannel("A")
    mask = mask.point(lambda v: 255 - v)
    al = Image.composite(img.getchannel("A"), Image.new("L", img.size, 0), mask)
    img.putalpha(al)
    return img


def faixa_diagonal(w, h, cor, alpha):
    """Faixas inclinadas (lembra o corte do logo)."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    passo = 46
    for x in range(-h, w + h, passo):
        d.polygon([(x, h), (x + 14, h), (x + 14 + h * 0.45, 0), (x + h * 0.45, 0)],
                  fill=cor + (alpha,))
    return img


def produto_placeholder(nome):
    """Cartao provisorio quando ainda nao ha foto do produto."""
    w, h = 470, 400
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((4, 4, w - 4, h - 4), 34, fill=(28, 40, 56, 255),
                        outline=LARANJA + (255,), width=5)
    # sol estilizado
    cx, cy, r = w // 2, 160, 70
    for i in range(12):
        a = i / 12 * 2 * math.pi
        d.line((cx + math.cos(a) * (r + 14), cy + math.sin(a) * (r + 14),
                cx + math.cos(a) * (r + 44), cy + math.sin(a) * (r + 44)),
               fill=AMARELO + (255,), width=10)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=LARANJA + (255,))
    f = fonte(F_FORTE, 34)
    for i, l in enumerate(["FOTO DO PRODUTO", nome.upper()[:22]]):
        tw = medir(l, f)[0]
        d.text(((w - tw) / 2, 290 + i * 44), l, font=f,
               fill=(BRANCO if i == 0 else LARANJA_CLARO) + (255,))
    return img


def carregar_produto(caminho, nome, max_w=560, max_h=430):
    if caminho and os.path.exists(os.path.join(BASE, caminho)):
        img = Image.open(os.path.join(BASE, caminho)).convert("RGBA")
        transparente = img.getchannel("A").getextrema()[0] < 250
        img.thumbnail((max_w, max_h), Image.LANCZOS)
        if not transparente:
            # foto com fundo: vira cartao com cantos arredondados e borda laranja
            m = Image.new("L", img.size, 0)
            ImageDraw.Draw(m).rounded_rectangle((0, 0, *img.size), 30, fill=255)
            img.putalpha(m)
            borda = Image.new("RGBA", (img.width + 12, img.height + 12), (0, 0, 0, 0))
            ImageDraw.Draw(borda).rounded_rectangle(
                (0, 0, borda.width - 1, borda.height - 1), 36, fill=LARANJA + (255,))
            borda.alpha_composite(img, (6, 6))
            img = borda
        return img
    return produto_placeholder(nome)


def selo_preco(preco, preco_de=None, prefixo=None):
    r = 128
    tam = r * 2 + 20
    img = Image.new("RGBA", (tam, tam), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = tam / 2
    # estrela/explosao
    pts = []
    n = 22
    for i in range(n * 2):
        a = i / (n * 2) * 2 * math.pi
        rr = r if i % 2 == 0 else r * 0.88
        pts.append((c + math.cos(a) * rr, c + math.sin(a) * rr))
    d.polygon(pts, fill=AMARELO + (255,))
    d.ellipse((c - r * 0.80, c - r * 0.80, c + r * 0.80, c + r * 0.80),
              fill=LARANJA + (255,))

    # texto
    linhas = []
    if preco_de:
        linhas.append(("de " + preco_de, fonte(F_FORTE, 27), (255, 235, 210), True))
    if prefixo:
        linhas.append((prefixo, fonte(F_FORTE, 27), (255, 245, 230), False))
    valor = preco.replace("R$", "").strip()
    if "," in valor:
        inteiro, cent = valor.split(",", 1)
        cent = "," + cent
    else:
        inteiro, cent = valor, ""
    f_rs = fonte(F_FORTE, 28)
    tam_v = 78
    while True:
        f_v = fonte(F_TITULO, tam_v)
        f_c = fonte(F_FORTE, int(tam_v * 0.42))
        larg = medir("R$", f_rs)[0] + 6 + medir(inteiro, f_v)[0] + 4 + medir(cent, f_c)[0]
        if larg <= r * 1.45 or tam_v <= 40:
            break
        tam_v -= 4

    alt_sup = sum(34 for _ in linhas)
    y = c - (alt_sup + tam_v * 0.78) / 2
    for txt, f, cor, riscado in linhas:
        tw = medir(txt, f)[0]
        x = c - tw / 2
        d.text((x, y), txt, font=f, fill=cor + (255,))
        if riscado:
            yy = y + 17
            d.line((x - 2, yy, x + tw + 2, yy), fill=cor + (255,), width=3)
        y += 34
    x = c - larg / 2
    topo_v = y - medir(inteiro, f_v)[2][1]
    d.text((x, topo_v + 6), "R$", font=f_rs, fill=BRANCO + (255,))
    x += medir("R$", f_rs)[0] + 6
    d.text((x - medir(inteiro, f_v)[2][0], topo_v), inteiro, font=f_v,
           fill=BRANCO + (255,))
    x += medir(inteiro, f_v)[0] + 4
    if cent:
        d.text((x, topo_v + 8), cent, font=f_c, fill=BRANCO + (255,))

    sombra = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sombra.putalpha(img.getchannel("A").point(lambda v: int(v * 0.5)))
    sombra = sombra.filter(ImageFilter.GaussianBlur(10))
    final = Image.new("RGBA", (tam + 30, tam + 30), (0, 0, 0, 0))
    final.alpha_composite(sombra, (22, 26))
    final.alpha_composite(img, (12, 12))
    return final


def etiqueta(txt):
    f = fonte(F_FORTE, 30)
    tw, th, bb = medir(txt.upper(), f)
    w, h = tw + 64, 56
    img = Image.new("RGBA", (w + 10, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.polygon([(14, 0), (w + 10, 0), (w - 4, h), (0, h)], fill=LARANJA + (255,))
    d.text(((w + 10 - tw) / 2 - bb[0], (h - th) / 2 - bb[1]), txt.upper(),
           font=f, fill=BRANCO + (255,))
    return img


def barra_cta(txt):
    w, h = 660, 84
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 20, fill=LARANJA + (255,))
    d.rounded_rectangle((5, 5, w - 6, h - 6), 16, outline=(255, 190, 100, 255), width=2)
    tam = 40
    while True:
        f = fonte(F_TITULO, tam)
        tw, th, bb = medir(txt.upper(), f)
        if tw <= w - 150 or tam <= 24:
            break
        tam -= 2
    x = (w - tw - 60) / 2
    d.text((x - bb[0], (h - th) / 2 - bb[1]), txt.upper(), font=f, fill=BRANCO + (255,))
    # seta para baixo (aponta para o telefone)
    ax, ay = x + tw + 34, h / 2
    d.polygon([(ax - 18, ay - 10), (ax + 18, ay - 10), (ax, ay + 14)], fill=BRANCO + (255,))
    return img


# ---------------------------------------------------------------- render
class Video:
    def __init__(self, p):
        self.p = p
        self.moldura = Image.open(os.path.join(BASE, "moldura.png")).convert("RGBA")
        self.fundo = gradiente_vertical(WIN_W, WIN_H, FUNDO_TOPO, FUNDO_BASE)
        self.listras = faixa_diagonal(WIN_W + 200, WIN_H, (255, 255, 255), 6)
        self.raios = raios_de_sol(1300)
        self.brilho = brilho_radial(360, LARANJA, 0.55)
        self.produto = carregar_produto(p.get("imagem"), p["nome"])
        self.sombra_prod = self._sombra_chao(self.produto.width)
        self.tag = etiqueta(p.get("categoria", "Oferta"))
        self.nome = bloco_texto(p["nome"].upper(), F_TITULO, 74, 680, 2, BRANCO + (255,))
        self.desc = bloco_texto(p.get("descricao", ""), F_TEXTO, 36, 660, 2,
                                LARANJA_CLARO + (255,), tam_min=24) if p.get("descricao") else None
        self.selo = selo_preco(p["preco"], p.get("preco_de"), p.get("prefixo_preco")) \
            if p.get("preco") else None
        self.cta = barra_cta(p.get("cta", "Chame no WhatsApp"))

    @staticmethod
    def _sombra_chao(largura):
        w, h = int(largura * 0.9), 60
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(img).ellipse((0, 10, w, h - 10), fill=(0, 0, 0, 150))
        return img.filter(ImageFilter.GaussianBlur(14))

    def _brilho_passando(self, img, p):
        """Reflexo diagonal passando sobre o produto (p de 0 a 1)."""
        w, h = img.size
        faixa = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(faixa)
        x = -w * 0.6 + p * w * 2.2
        d.polygon([(x, h), (x + 70, h), (x + 70 + h * 0.5, 0), (x + h * 0.5, 0)], fill=120)
        faixa = faixa.filter(ImageFilter.GaussianBlur(12))
        mask = Image.composite(faixa, Image.new("L", (w, h), 0), img.getchannel("A"))
        branco = Image.new("RGBA", (w, h), (255, 255, 255, 0))
        branco.putalpha(mask)
        out = img.copy()
        out.alpha_composite(branco)
        return out

    def quadro(self, i):
        t = i / FPS
        win = self.fundo.copy()

        # raios girando + brilho pulsando atras do produto
        ang = t * 9
        rot = self.raios.rotate(ang, resample=Image.BICUBIC)
        cx, cy = WIN_W // 2, 300
        a_in = ease_out_cubic(prog(t, 0.0, 0.8))
        colar(win, rot, cx - rot.width // 2, cy - rot.height // 2, a_in)
        puls = 0.75 + 0.25 * math.sin(t * 2 * math.pi / 2.5)
        colar(win, self.brilho, cx - 360, cy - 360, a_in * puls)
        off = (t * 30) % 46
        colar(win, self.listras, -100 + off, 0, 0.9)

        # etiqueta (categoria) entra pela esquerda
        p = ease_out_cubic(prog(t, 0.35, 0.5))
        colar(win, self.tag, -self.tag.width + p * (self.tag.width + 28), 28, p)

        # produto: entra com zoom + flutua
        p = prog(t, 0.25, 0.9)
        esc = 0.55 + 0.45 * ease_out_back(p, 2.0) if p < 1 else 1.0
        bob = math.sin(max(0, t - 1.15) * 2 * math.pi / 3.0) * 8
        prod = self.produto
        if 2.3 <= t <= 3.3:
            prod = self._brilho_passando(prod, (t - 2.3) / 1.0)
        elif 6.0 <= t <= 7.0:
            prod = self._brilho_passando(prod, (t - 6.0) / 1.0)
        if abs(esc - 1.0) > 0.002:
            prod = prod.resize((max(1, int(prod.width * esc)), max(1, int(prod.height * esc))),
                               Image.BICUBIC)
        base_y = 545  # linha do "chao" do produto
        colar(win, self.sombra_prod, cx - self.sombra_prod.width // 2,
              base_y - 30, clamp(p * 1.4) * (1 - bob / 60))
        colar(win, prod, cx - prod.width / 2, base_y - prod.height - 10 + bob,
              clamp(p * 2.2))

        # nome do produto sobe
        p = ease_out_cubic(prog(t, 1.0, 0.6))
        y_nome = 560
        colar(win, self.nome, cx - self.nome.width / 2, y_nome + (1 - p) * 60, p)
        y_abaixo = y_nome + self.nome.height + 2

        # descricao (sai em 7s para dar lugar ao CTA)
        if self.desc is not None:
            p_in = ease_out_cubic(prog(t, 1.5, 0.6))
            p_out = ease_in_cubic(prog(t, 6.9, 0.35))
            colar(win, self.desc, cx - self.desc.width / 2 - p_out * 120,
                  y_abaixo + (1 - p_in) * 40, p_in * (1 - p_out))

        # CTA a partir de 7.1s, com seta pulsando
        p = prog(t, 7.1, 0.45)
        if p > 0:
            e = ease_out_back(p, 1.6)
            pulso = 1 + 0.035 * math.sin(max(0, t - 7.6) * 2 * math.pi * 1.6) if t > 7.6 else 1
            esc = max(0.01, e * pulso)
            cta = self.cta.resize((int(self.cta.width * esc), int(self.cta.height * esc)),
                                  Image.BICUBIC)
            y_cta = WIN_H - self.cta.height - 22
            colar(win, cta, cx - cta.width / 2, y_cta + (self.cta.height - cta.height) / 2,
                  clamp(p * 2))

        # selo de preco "explode" em 3.6s
        if self.selo is not None:
            p = prog(t, 3.6, 0.55)
            if p > 0:
                e = ease_out_back(p, 2.4)
                pulso = 1 + 0.04 * math.sin((t - 4.2) * 2 * math.pi * 1.2) if t > 4.2 else 1
                esc = max(0.01, e * pulso)
                rot = -14 + (1 - e) * 60
                selo = self.selo.resize((int(self.selo.width * esc), int(self.selo.height * esc)),
                                        Image.BICUBIC).rotate(rot, resample=Image.BICUBIC,
                                                              expand=True)
                sx, sy = WIN_W - 150, 200
                colar(win, selo, sx - selo.width / 2, sy - selo.height / 2, clamp(p * 3))

        # transicao: faixa laranja diagonal entra (0-0.45s) e sai (9.55-10s)
        win = self._cortina(win, t)

        frame = Image.new("RGBA", (W, H), FUNDO_BASE + (255,))
        frame.alpha_composite(win, (WIN_X, WIN_Y))
        frame.alpha_composite(self.moldura)
        return frame.convert("RGB")

    def _cortina(self, win, t):
        if t < 0.45:
            p = ease_in_cubic(1 - t / 0.45)          # 1 -> 0 (abrindo)
            lado = 1
        elif t > DUR - 0.45:
            p = ease_out_cubic((t - (DUR - 0.45)) / 0.45)  # 0 -> 1 (fechando)
            lado = -1
        else:
            return win
        if p <= 0:
            return win
        inc = WIN_H * 0.35
        larg_total = WIN_W + inc
        cobre = p * larg_total
        cam = Image.new("RGBA", (WIN_W, WIN_H), (0, 0, 0, 0))
        d = ImageDraw.Draw(cam)
        if lado == 1:   # cobre pela direita, recolhendo para a direita
            x0 = WIN_W + inc - cobre
            d.polygon([(x0, WIN_H), (WIN_W + inc, WIN_H), (WIN_W + inc, 0), (x0 + inc, 0)],
                      fill=FUNDO_BASE + (255,))
            d.polygon([(x0 - 26, WIN_H), (x0, WIN_H), (x0 + inc, 0), (x0 + inc - 26, 0)],
                      fill=LARANJA + (255,))
        else:           # entra pela esquerda
            x1 = cobre - inc
            d.polygon([(-inc, WIN_H), (x1, WIN_H), (x1 + inc, 0), (-inc, 0)],
                      fill=FUNDO_BASE + (255,))
            d.polygon([(x1, WIN_H), (x1 + 26, WIN_H), (x1 + 26 + inc, 0), (x1 + inc, 0)],
                      fill=LARANJA + (255,))
        out = win.copy()
        out.alpha_composite(cam)
        return out


def gerar(p, previa=False):
    v = Video(p)
    saida = os.path.join(BASE, "saida")
    os.makedirs(saida, exist_ok=True)
    if previa:
        tempos = [1.5, 5.0, 8.5]
        quadros = [v.quadro(int(t * FPS)) for t in tempos]
        folha = Image.new("RGB", (W * 3 + 40, H), (40, 40, 40))
        for k, q in enumerate(quadros):
            folha.paste(q, (k * (W + 20), 0))
        caminho = os.path.join(saida, f"previa_{p['id']}.png")
        folha.save(caminho)
        print("previa:", caminho)
        return
    caminho = os.path.join(saida, f"{p['id']}.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
           "-profile:v", "high", "-level", "4.0", "-movflags", "+faststart", "-an", caminho]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(N):
        proc.stdin.write(v.quadro(i).tobytes())
    proc.stdin.close()
    proc.wait()
    print("video:", caminho)


def main():
    with open(os.path.join(BASE, "produtos.json"), encoding="utf-8") as fh:
        produtos = json.load(fh)
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    previa = "--previa" in sys.argv
    for p in produtos:
        if args and p["id"] not in args:
            continue
        gerar(p, previa)


if __name__ == "__main__":
    main()
