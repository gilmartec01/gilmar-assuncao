"""Legenda animada para telao (sem audio): palavra por palavra, com destaque.

- Frases curtas (2 a 5 palavras), em caixa alta, fonte grande.
- Cada palavra aparece no instante em que e falada (tempos do Whisper).
- Palavras-chave em laranja; IA e DESTRAVAR ganham destaque maior.
"""
import difflib, json, math, re
from PIL import Image, ImageDraw, ImageFilter, ImageFont

LAR = (242, 140, 40)
FONTE = "/usr/share/fonts/opentype/inter/Inter-Black.otf"

# (inicio, fim) no tempo do ORIGINAL, texto corrigido
FRASES = [
    (0.62, 2.50, "E se a inteligência artificial"),
    (2.50, 3.70, "pudesse ajudar você"),
    (3.70, 4.60, "nos seus processos?"),
    (5.34, 6.30, "Essa aqui cuida"),
    (6.30, 7.58, "de toda a parte de câmeras"),
    (7.58, 8.95, "da empresa e nos avisa"),
    (8.95, 9.78, "quando uma para."),
    (10.20, 11.05, "Essa cuida"),
    (11.05, 12.22, "das usinas fotovoltaicas,"),
    (12.58, 13.80, "e a queridinha,"),
    (13.80, 15.30, "a nossa Call Center,"),
    (15.38, 16.05, "que cuida de todo"),
    (16.05, 17.27, "o atendimento humano."),
    (17.64, 18.45, "Tudo isso conectado"),
    (18.45, 19.20, "por um cara só:"),
    (19.62, 20.55, "o nosso Jarvis."),
    (21.00, 22.30, "E aí,"),
    (22.30, 23.28, "como eu posso ajudar"),
    (23.28, 24.00, "a sua empresa"),
    (24.00, 25.40, "a destravar na IA?"),
]
DESTAQUE = {"inteligência", "artificial", "processos", "câmeras", "avisa", "usinas",
            "fotovoltaicas", "queridinha", "atendimento", "humano", "conectado",
            "jarvis", "empresa", "destravar", "ia"}
SUPER = {"destravar", "ia"}          # destaque maximo


def _limpa(p):
    return re.sub(r"[^\wà-ú]", "", p.lower())


def tempos_palavras(words_json="work/words.json"):
    """Alinha as palavras corrigidas com as do Whisper; o que nao casar e interpolado."""
    wh = json.load(open(words_json))
    ref = [_limpa(w[2]) for w in wh]
    out = []
    for a, b, txt in FRASES:
        ps = txt.split()
        cand = [i for i, w in enumerate(wh) if a - 0.3 <= w[0] < b + 0.1]
        sm = difflib.SequenceMatcher(None, [_limpa(p) for p in ps], [ref[i] for i in cand])
        t = [None] * len(ps)
        for blk in sm.get_matching_blocks():
            for k in range(blk.size):
                t[blk.a + k] = max(a, wh[cand[blk.b + k]][0])
        t[0] = a if t[0] is None else min(t[0], a + 0.05)
        conh = [i for i, v in enumerate(t) if v is not None]
        for i in range(len(t)):
            if t[i] is None:
                ant = max(j for j in conh if j < i)
                prox = [j for j in conh if j > i]
                fim_ = t[prox[0]] if prox else b - 0.15
                n_ = (prox[0] if prox else len(t)) - ant
                t[i] = t[ant] + (fim_ - t[ant]) * (i - ant) / n_
        for i in range(1, len(t)):
            t[i] = max(t[i], t[i - 1] + 0.04)
        out.append((a, b, list(zip(ps, t))))
    return out


def _ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def _back(x):
    x = max(0.0, min(1.0, x)); c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


class Legenda:
    def __init__(self, frases_t, mapa, W=1920, H=1080, y_centro=888, larg_max=1500, tam=92):
        self.W, self.H, self.y, self.lmax = W, H, y_centro, larg_max
        self.frases = [(mapa(a), mapa(b), [(p, mapa(t)) for p, t in pal]) for a, b, pal in frases_t]
        self.tam = tam
        self._cache = {}

    def _fontes(self, frase):
        """Escolhe o tamanho para a frase caber na largura (super palavras +18%)."""
        tam = self.tam
        while True:
            f = ImageFont.truetype(FONTE, tam); fs = ImageFont.truetype(FONTE, int(tam * 1.18))
            d = ImageDraw.Draw(Image.new("L", (1, 1)))
            esp = d.textlength(" ", font=f) * 1.35
            larg = [d.textlength(p.upper(), font=fs if _limpa(p) in SUPER else f) for p, _ in frase]
            total = sum(larg) + esp * (len(larg) - 1)
            if total <= self.lmax or tam < 50:
                return f, fs, larg, esp, total
            tam -= 4

    def desenha(self, im, t):
        for a, b, pal in self.frases:
            if a <= t < b + 0.12:
                self._frase(im, t, a, b, pal)

    def _frase(self, im, t, a, b, pal):
        key = id(pal)
        if key not in self._cache:
            self._cache[key] = self._fontes(pal)
        f, fs, larg, esp, total = self._cache[key]
        sai = 1 - _ease((t - b) / 0.12)
        lay = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        # faixa escura suave atras da frase
        k0 = _ease((t - a) / 0.15) * sai
        h = int(f.size * 1.55)
        x0 = (self.W - total) / 2 - 40; x1 = (self.W + total) / 2 + 40
        d.rounded_rectangle((x0, self.y - h / 2, x1, self.y + h / 2), 26, fill=(8, 10, 16, int(150 * k0)))
        # barra de progresso da frase (laranja, embaixo)
        pr = max(0.0, min(1.0, (t - a) / max(0.2, b - a)))
        d.rounded_rectangle((x0 + 26, self.y + h / 2 - 9, x0 + 26 + (x1 - x0 - 52) * pr, self.y + h / 2 - 4),
                            3, fill=LAR + (int(220 * k0),))
        brilho = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0)); db = ImageDraw.Draw(brilho)
        x = (self.W - total) / 2
        ultima = max((i for i, (_, tp) in enumerate(pal) if tp <= t), default=-1)
        dy0 = 22 * (1 - k0)
        for i, ((p, tp), lw) in enumerate(zip(pal, larg)):
            chave = _limpa(p) in DESTAQUE; sup = _limpa(p) in SUPER
            fonte = fs if sup else f
            falada = t >= tp
            kc = _ease((t - tp) / 0.15) if falada else 0.0          # transicao de cor
            cor_base = (205, 205, 205)
            alvo = LAR if chave else (255, 255, 255)
            cor = tuple(int(cb + (ca - cb) * kc) for cb, ca in zip(cor_base, alvo))
            # "pulo" da palavra no instante em que e falada
            dt = t - tp
            pulo = math.sin(math.pi * min(1, max(0, dt / 0.30))) if falada else 0.0
            esc = 1 + (0.05 if sup else 0.03) * pulo
            if sup and falada:
                esc *= 1 + 0.02 * math.sin(2 * math.pi * 2.2 * dt) * math.exp(-dt * 1.5)
            txt = p.upper()
            pw, ph = int(lw + 60), int(fonte.size * 1.6)
            cam = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
            ImageDraw.Draw(cam).text((pw / 2, ph / 2), txt, font=fonte, anchor="mm",
                                     fill=cor + (255,), stroke_width=7, stroke_fill=(0, 0, 0, 255))
            if abs(esc - 1) > 0.002:
                cam = cam.resize((max(1, int(pw * esc)), max(1, int(ph * esc))), Image.LANCZOS)
            cx = x + lw / 2; cy = self.y - 4 + dy0 - 14 * pulo
            al = k0 * (1.0 if falada else 0.82)
            if al < 0.999:
                cam.putalpha(cam.getchannel("A").point(lambda v: int(v * al)))
            lay.alpha_composite(cam, (int(cx - cam.width / 2), int(cy - cam.height / 2)))
            if chave and falada:
                db.text((cx, cy), txt, font=fonte, anchor="mm",
                        fill=LAR + (int((190 if sup else 120) * kc * k0),))
            if i == ultima and not chave:
                yb = cy + f.size * 0.6
                d.rounded_rectangle((cx - lw / 2, yb, cx + lw / 2, yb + 6), 3,
                                    fill=(255, 255, 255, int(210 * k0)))
            x += lw + esp
        brilho = brilho.filter(ImageFilter.GaussianBlur(16))
        im.alpha_composite(brilho)
        im.alpha_composite(lay)
