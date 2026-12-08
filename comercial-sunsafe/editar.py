#!/usr/bin/env python3
"""Monta o comercial de 30 s da SunSafe (1920x1080, 29,97 fps).

Uso: python3 editar.py   (dentro de comercial-sunsafe/)
Entrada: original/IMG_9531.mov (nunca alterado)  Saida: comercial_30s_v1.mp4
"""
import json, math, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import holograma

# ---------------------------------------------------------------- textos
IA_CAMERAS = "Sexta-Feira"
IA_USINAS = "Karen"
IA_ATENDIMENTO = "Aurora"
LEGENDAS_ON = False                 # legenda queimada ligada/desligada
WHATSAPP = "(17) 99140-4040"
SITE = "www.sunsafe.com.br"
GANCHO = "Sua empresa já tem uma IA trabalhando?"

SRC = "original/IMG_9531.mov"
import os
TELAO = os.environ.get("MODO") == "telao"   # MODO=telao python3 editar.py -> versao para telao
OUT = "SUNSAFE_30s_TELAO_1920x1080.mp4" if TELAO else "SUNSAFE_30s_GloboDAI_1920x1080.mp4"
# Globo DAI: 30 s exatos -> 30 fps (900 quadros = 30,000 s; a 29,97 fps nao fecha em 30,0)
FPS_STR = "30"
W, H, FPS = 1920, 1080, 30.0
N_GANCHO, N_FINAL, N_TOTAL = 90, 120, 900          # quadros (900 = 30,000 s)
N_CORPO = N_TOTAL - N_GANCHO - N_FINAL              # 689
LARANJA = (242, 140, 40)
SAFE = 0.10

# Trechos mantidos do original (s). Os intervalos entre eles sao pausas cortadas.
KEEP = [(0.55, 4.60), (5.00, 9.78), (10.08, 12.22), (12.52, 17.27),
        (17.57, 19.20), (19.45, 20.55), (20.90, 25.45)]

# Legendas (tempo no original, texto corrigido)
LEGENDAS = [
    (0.62, 2.50, "E se a inteligência artificial"),
    (2.50, 4.60, "pudesse ajudar você nos seus processos?"),
    (5.34, 7.58, "Essa aqui cuida de toda a parte de câmeras"),
    (7.58, 9.78, "da empresa e nos avisa quando uma para."),
    (10.20, 12.22, "Essa cuida das usinas fotovoltaicas,"),
    (12.58, 15.00, "e a queridinha, a nossa Call Center,"),
    (15.38, 17.27, "que cuida de todo o atendimento humano."),
    (17.64, 19.20, "Tudo isso conectado por um cara só:"),
    (19.62, 20.55, "o nosso Jarvis."),
    (21.00, 23.28, "E aí, como eu posso ajudar"),
    (23.28, 25.40, "a sua empresa a destravar na IA?"),
]
CARTOES = [
    (5.40, 9.75, IA_CAMERAS, "monitora suas câmeras 24h e avisa na hora se uma parar", "camera"),
    (10.24, 12.50, IA_USINAS, "acompanha a geração das usinas solares", "solar"),
    (12.75, 17.25, IA_ATENDIMENTO, "atende seus clientes a qualquer hora", "fone"),
]
# Retratos das IAs: (inicio, fim no original, foto, rosto (x,y), zoom,
#                    origem = "bonequinho" no telao, destino = centro final)
RETRATOS = [
    (4.20, 7.85, "midia/sexta_feira.png", (0.51, 0.40), 0.35, (1100, 300), (1478, 640)),
    (10.24, 12.55, "midia/karen.png", (0.52, 0.33), 0.30, (800, 290), (442, 650)),
    (13.60, 17.20, "midia/aurora.png", (0.56, 0.42), 0.37, (1645, 615), (1478, 640)),
]
TAM_RETRATO = 500
if TELAO:   # sobe os retratos para nao encostar na legenda
    RETRATOS = [(a, b, f, c, z, o, (d[0], 560)) for a, b, f, c, z, o, d in RETRATOS]
    TAM_RETRATO = 460
# Clareamento do trecho antes da tela do Jarvis (o telao troca em 19,1667 s do original)
T_TROCA_JARVIS = 19.1667
CLAREAR = "curves=all='0/0 0.30/0.42 0.65/0.78 1/1'"
JARVIS_INI, JARVIS_NOME, JARVIS_FIM = 17.68, 19.66, 21.80

FD = "/usr/share/fonts/opentype/inter/"
def font(nome, tam):
    return ImageFont.truetype(FD + nome + ".otf", tam)

# ---------------------------------------------------------------- tempo
T0 = N_GANCHO / FPS
def mapa(t):
    """tempo no original -> tempo no comercial"""
    acc = 0.0
    for a, b in KEEP:
        if t <= a:
            break
        acc += min(t, b) - a
    return T0 + acc

def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3

def com_alpha(img, k):
    if k >= 0.999:
        return img
    im = img.copy()
    im.putalpha(im.getchannel("A").point(lambda v: int(v * k)))
    return im

# ---------------------------------------------------------------- artes
def arte_legenda(txt):
    f = font("Inter-ExtraBold", 56)
    im = Image.new("RGBA", (W, 100), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((W // 2, 50), txt, font=f, fill="white", anchor="mm",
           stroke_width=6, stroke_fill="black")
    return im

def _icone(tipo):
    """Icone desenhado em 4x e reduzido para 76 px (traco branco/laranja)."""
    S = 304
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    B, O, L = (255, 255, 255, 255), LARANJA + (255,), 18
    if tipo == "camera":
        d.rounded_rectangle((30, 80, 230, 180), 26, outline=B, width=L)
        d.ellipse((150, 100, 210, 160), fill=O)
        d.line((230, 130, 284, 130), fill=B, width=L)
        d.line((90, 180, 90, 240), fill=B, width=L)
        d.line((40, 248, 140, 248), fill=B, width=L)
        d.ellipse((52, 104, 84, 136), fill=B)
    elif tipo == "solar":
        d.ellipse((184, 20, 264, 100), fill=O)
        for k in range(8):
            an = math.radians(45 * k)
            d.line((224 + 54 * math.cos(an), 60 + 54 * math.sin(an),
                    224 + 74 * math.cos(an), 60 + 74 * math.sin(an)), fill=O, width=12)
        pts = [(70, 130), (250, 130), (284, 270), (20, 270)]
        d.polygon(pts, fill=(12, 14, 20, 255))
        d.line(pts + [pts[0]], fill=B, width=L, joint="curve")
        d.line((160, 130, 152, 270), fill=B, width=12)
        d.line((115, 130, 86, 270), fill=B, width=12)
        d.line((205, 130, 218, 270), fill=B, width=12)
        d.line((46, 200, 266, 200), fill=B, width=12)
    else:  # atendimento: fone com microfone
        d.arc((50, 40, 254, 250), 180, 360, fill=B, width=L)
        d.rounded_rectangle((30, 140, 86, 230), 22, fill=B)
        d.rounded_rectangle((218, 140, 274, 230), 22, fill=B)
        d.arc((130, 150, 250, 274), 0, 90, fill=O, width=14)
        d.rounded_rectangle((140, 256, 200, 290), 16, fill=O)
    return im.resize((76, 76), Image.LANCZOS)

ICX, ICY, ICR = 90, 75, 54          # centro e raio do icone dentro do cartao

def arte_cartao(nome, desc, tipo):
    fn, fd_ = font("Inter-ExtraBold", 48), font("Inter-Medium", 37)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    wt = max(tmp.textlength(nome, font=fn), tmp.textlength(desc, font=fd_))
    tx = ICX + ICR + 34
    cw, ch = int(wt) + tx + 48, 150
    im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((2, 2, cw - 3, ch - 3), 20, fill=(12, 14, 20, 205),
                        outline=LARANJA + (255,), width=4)
    g = BRILHO.resize((170, 170))
    im.alpha_composite(com_alpha(g, 0.45), (ICX - 85, ICY - 85))
    d.ellipse((ICX - ICR + 8, ICY - ICR + 8, ICX + ICR - 8, ICY + ICR - 8),
              fill=(20, 24, 34, 255))
    ic = _icone(tipo)
    im.alpha_composite(ic, (ICX - 38, ICY - 38))
    d.text((tx, 46), nome, font=fn, fill=LARANJA, anchor="lm")
    d.text((tx, 104), desc, font=fd_, fill="white", anchor="lm")
    return im

def cartao_animado(c, t):
    """Anel de 'processamento' girando em volta do icone e ponto de status piscando."""
    im = c.copy()
    d = ImageDraw.Draw(im)
    box = (ICX - ICR, ICY - ICR, ICX + ICR, ICY + ICR)
    a0 = (t * 220) % 360
    for k in range(3):
        d.arc(box, a0 + 120 * k, a0 + 120 * k + 70, fill=LARANJA + (255,), width=5)
    b0 = (-t * 140) % 360
    box2 = (ICX - ICR + 9, ICY - ICR + 9, ICX + ICR - 9, ICY + ICR - 9)
    for k in range(2):
        d.arc(box2, b0 + 180 * k, b0 + 180 * k + 40, fill=(255, 255, 255, 200), width=3)
    if int(t * 3) % 2 == 0:
        d.ellipse((ICX + 30, ICY - 50, ICX + 46, ICY - 34), fill=(60, 220, 110, 255),
                  outline=(12, 14, 20, 255), width=2)
    return im

def arte_pilula(nome):
    f = font("Inter-ExtraBold", 46)
    tw = int(ImageDraw.Draw(Image.new("RGBA", (10, 10))).textlength(nome, font=f))
    pw, ph = tw + 80, 92
    im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((2, 2, pw - 3, ph - 3), 46, fill=(12, 14, 20, 235),
                        outline=LARANJA + (255,), width=4)
    d.text((pw // 2, ph // 2), nome, font=f, fill="white", anchor="mm")
    return im

def arte_brilho(tam=900):
    im = Image.new("RGBA", (tam, tam), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((tam * .25, tam * .25, tam * .75, tam * .75), fill=LARANJA + (150,))
    return im.filter(ImageFilter.GaussianBlur(tam * 0.09))

BRILHO = arte_brilho()
LEG = [(mapa(a), mapa(b), arte_legenda(t)) for a, b, t in LEGENDAS]
CART = [(mapa(a), mapa(b), arte_cartao(n, d, tp)) for a, b, n, d, tp in CARTOES]
import legenda_telao
LEG_TELAO = legenda_telao.Legenda(legenda_telao.tempos_palavras(), mapa, W, H, y_centro=900) if TELAO else None
RETR = [(mapa(a), mapa(b), Image.open(f), c, z, o, d) for a, b, f, c, z, o, d in RETRATOS]
PIL = [arte_pilula(n) for n in (IA_CAMERAS, IA_USINAS, IA_ATENDIMENTO)]
J0, J1, J2 = mapa(JARVIS_INI), mapa(JARVIS_NOME), mapa(JARVIS_FIM)
TFINAL = (N_GANCHO + N_CORPO) / FPS

def _agenda_teclas(ini=0.50, fim=2.55):
    """Digitacao pausada: cada toque revela 2 letras, com respiro entre palavras.
    Devolve [(tempo, letras_reveladas)]; o som usa a mesma agenda."""
    import random
    r = random.Random(11); ev = []; n = 0; t = 0.0
    for palavra in GANCHO.split(" "):
        if n:
            n += 1; t += 0.6            # espaco: respiro, sem som
        for i in range(0, len(palavra), 2):
            n += len(palavra[i:i + 2]); ev.append([t, n]); t += r.uniform(0.85, 1.15)
    esc = (fim - ini) / ev[-1][0]
    return [(ini + a * esc, b) for a, b in ev]
TECLAS = _agenda_teclas()

def quadro_gancho(t):
    im = Image.new("RGBA", (W, H), (9, 11, 16, 255))
    cx, cy = W // 2, 420
    liga = ease(t / 0.5)
    pulso = 1 + 0.09 * math.sin(2 * math.pi * 1.3 * t)
    # brilho
    g = int(760 * liga * (0.9 + 0.25 * (pulso - 1) / 0.09 * 0.5 + 0.1))
    if g > 4:
        im.alpha_composite(BRILHO.resize((g, g)), (cx - g // 2, cy - g // 2))
    d = ImageDraw.Draw(im, "RGBA")
    # aneis que se expandem
    for k in range(3):
        ph = (t * 0.75 + k / 3) % 1.0
        r = 100 + 190 * ph
        a = int(170 * (1 - ph) * liga)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=LARANJA + (a,), width=4)
    r = 96 * liga * pulso
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=LARANJA + (255,))
    r2 = r * 0.42
    d.ellipse((cx - r2, cy - r2, cx + r2, cy + r2), fill=(255, 214, 160, 255))
    # texto letra por letra
    f = font("Inter-Bold", 70)
    n = max([b for a, b in TECLAS if a <= t], default=0)
    x0 = W / 2 - d.textlength(GANCHO, font=f) / 2
    if n:
        d.text((x0, 740), GANCHO[:n], font=f, fill="white", anchor="lm")
    if n < len(GANCHO) or int(t * 4) % 2 == 0:
        xc = x0 + d.textlength(GANCHO[:n], font=f) + 6
        d.rectangle((xc, 708, xc + 5, 772), fill=LARANJA + (255,))
    return im

def quadro_final(t):
    im = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    d = ImageDraw.Draw(im, "RGBA")
    k = ease(t / 0.45)
    f = font("Inter-Black", 230)
    w1, w2 = d.textlength("Sun", font=f), d.textlength("Safe", font=f)
    x = W / 2 - (w1 + w2) / 2
    y = 400 + 30 * (1 - k)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lay)
    dl.text((x, y), "Sun", font=f, fill=(0, 0, 0, 255), anchor="lm")
    dl.text((x + w1, y), "Safe", font=f, fill=LARANJA + (255,), anchor="lm")
    im.alpha_composite(com_alpha(lay, k))
    k2 = ease((t - 0.35) / 0.45)
    if k2 > 0:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lay)
        lw = 420 * k2
        dl.rectangle((W / 2 - lw, 560, W / 2 + lw, 566), fill=LARANJA + (255,))
        fr, fv = font("Inter-Medium", 54), font("Inter-Bold", 62)
        rot = "WhatsApp  "
        tw = dl.textlength(rot, font=fr) + dl.textlength(WHATSAPP, font=fv)
        xx = W / 2 - tw / 2
        dl.text((xx, 670), rot, font=fr, fill=(70, 70, 70, 255), anchor="lm")
        dl.text((xx + dl.textlength(rot, font=fr), 670), WHATSAPP, font=fv,
                fill=(20, 20, 20, 255), anchor="lm")
        dl.text((W / 2, 780), SITE, font=fv, fill=LARANJA + (255,), anchor="mm")
        im.alpha_composite(com_alpha(lay, k2))
    return im

# Diagrama do Jarvis: tudo abaixo do rosto do apresentador, sem texto.
JARVIS_FOTO = ("midia/jarvis.png", (0.51, 0.38), 0.36)
JARVIS_POS, JARVIS_TAM = (960, 610), 310
SATELITES = [  # (indice em RETRATOS, centro, tamanho)
    (0, (430, 610), 230), (1, (960, 868), 200), (2, (1490, 610), 230)]
if TELAO:
    JARVIS_POS, JARVIS_TAM = (960, 570), 250
    SATELITES = [(0, (420, 570), 210), (1, (960, 758), 140), (2, (1500, 570), 210)]
_JFOTO = Image.open(JARVIS_FOTO[0])

def desenha_jarvis(im, t):
    sai = 1 - ease((t - (J2 - 0.3)) / 0.3)
    if sai <= 0:
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    jx, jy = JARVIS_POS
    prog = ease((t - J0 - 0.35) / max(0.3, (J1 - J0 - 0.45)))
    for n, (i, (x, y), tam) in enumerate(SATELITES):
        if prog > 0:
            x1, y1 = x + (jx - x) * prog, y + (jy - y) * prog
            d.line((x, y, x1, y1), fill=LARANJA + (255,), width=6)
            d.ellipse((x1 - 9, y1 - 9, x1 + 9, y1 + 9), fill=LARANJA + (255,))
    lay = Image.alpha_composite(lay.filter(ImageFilter.GaussianBlur(7)), lay)
    for n, (i, (x, y), tam) in enumerate(SATELITES):
        k = ease((t - J0 - 0.12 * n) / 0.35)
        if k > 0.02:
            _, _, foto, c, z, _, _ = RETR[i]
            tm = max(8, int(tam * (0.2 + 0.8 * k)))
            e = holograma.emblema_retrato(foto, tam, t=t - J0, centro=c, zoom=z).resize((tm, tm), Image.LANCZOS)
            lay.alpha_composite(com_alpha(e, k), (x - tm // 2, y - tm // 2))
    kj = ease((t - J1) / 0.4)
    if kj > 0.02:
        tm = max(8, int(JARVIS_TAM * (0.2 + 0.8 * kj)))
        e = holograma.emblema_retrato(_JFOTO, JARVIS_TAM, t=t - J1 + 0.6, centro=JARVIS_FOTO[1],
                                      zoom=JARVIS_FOTO[2]).resize((tm, tm), Image.LANCZOS)
        lay.alpha_composite(com_alpha(e, kj), (jx - tm // 2, jy - tm // 2))
    im.alpha_composite(com_alpha(lay, sai))

def desenha_retrato(im, t, a, b, foto, c, z, org, dst):
    """O rosto nasce pequeno no 'bonequinho' do telao, cresce ate o destino,
    o scanner passa e ele encolhe de volta."""
    k = ease((t - a) / 0.5) * (1 - ease((t - (b - 0.35)) / 0.35))
    if k <= 0.02:
        return
    e = holograma.emblema_retrato(foto, TAM_RETRATO, t=t - a, centro=c, zoom=z)
    cx = org[0] + (dst[0] - org[0]) * k
    cy = org[1] + (dst[1] - org[1]) * k
    tam = max(8, int(TAM_RETRATO * (0.10 + 0.90 * k)))
    # linha de ligacao ate o bonequinho
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.line((org[0], org[1], cx, cy), fill=LARANJA + (230,), width=5)
    d.ellipse((org[0] - 10, org[1] - 10, org[0] + 10, org[1] + 10), fill=LARANJA + (255,))
    im.alpha_composite(Image.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)), lay))
    e = e.resize((tam, tam), Image.LANCZOS)
    im.alpha_composite(com_alpha(e, min(1.0, k * 2.5)), (int(cx - tam / 2), int(cy - tam / 2)))

def quadro_corpo(t):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if J0 <= t < J2:
        desenha_jarvis(im, t)
    for a, b, foto, c, z, org, dst in RETR:
        if a <= t < b:
            desenha_retrato(im, t, a, b, foto, c, z, org, dst)
    if TELAO:
        LEG_TELAO.desenha(im, t)
        return im
    if not LEGENDAS_ON:
        return im
    for a, b, l in LEG:
        if a <= t < b:
            im.alpha_composite(l, (0, 872))       # texto entre y~895 e ~950
    return im

def quadro(n):
    t = n / FPS
    if n < N_GANCHO:
        return quadro_gancho(t)
    if n >= N_GANCHO + N_CORPO:
        return quadro_final(t - TFINAL)
    return quadro_corpo(t)

# ---------------------------------------------------------------- audio
def monta_cauda():
    """Musica para a tela final: a musica de fundo do proprio video continua depois da
    ultima fala (25,45-28,10 s do original) e o ultimo compasso (4 tempos de 0,57 s) e
    repetido para completar 4 s. Sobe 12 dB e some no fim."""
    import wave, numpy as np
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-ar", "48000", "-ac", "2",
                    "-c:a", "pcm_s16le", "work/orig48.wav"], check=True)
    w = wave.open("work/orig48.wav"); sr = 48000
    a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64).reshape(-1, 2)
    ini, fim, comp = KEEP[-1][1], 28.10, 4 * 0.57
    A = a[int(ini * sr):int(fim * sr)]; B = a[int((fim - comp) * sr):int(fim * sr)]
    x = int(0.04 * sr); r = np.linspace(0, 1, x)[:, None]
    A2 = A.copy(); A2[-x:] = A[-x:] * (1 - r) + a[int((fim - comp) * sr) - x:int((fim - comp) * sr)] * r
    c = np.concatenate([A2, B])[:int(4.03 * sr)]
    t = np.arange(len(c)) / sr
    ganho = 10 ** (12 * np.clip(t / 0.35, 0, 1) / 20) * np.clip((4.0 - t) / 1.1, 0, 1)
    c = np.clip(c * ganho[:, None], -32767, 32767).astype(np.int16)
    with wave.open("work/cauda.wav", "w") as o:
        o.setnchannels(2); o.setsampwidth(2); o.setframerate(sr); o.writeframes(c.tobytes())

def monta_audio():
    monta_cauda()
    partes, nomes = [], []
    for i, (a, b) in enumerate(KEEP):
        dur = b - a
        fo = 0.008
        sai = "" if i == len(KEEP) - 1 else f",afade=t=out:st={dur - fo:.3f}:d={fo}"
        partes.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000,"
                      f"afade=t=in:d=0.008{sai}[a{i}]")
        nomes.append(f"[a{i}]")
    fc = ";".join(partes) + ";" + "".join(nomes) + \
        f"[1:a]concat=n={len(KEEP) + 1}:v=0:a=1[a]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-i", "work/cauda.wav",
                    "-filter_complex", fc, "-map", "[a]", "-ac", "2", "-c:a", "pcm_s24le", "work/corpo.wav"], check=True)
    def mede(arq, extra=""):
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", arq, "-af",
                            extra + "ebur128=peak=true", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        fim = r[r.rindex("Summary:"):]
        return (float(re.search(r"I:\s+(-?[\d.]+) LUFS", fim).group(1)),
                float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", fim).group(1)))
    i, pk = mede("work/corpo.wav")
    ganho = -23.0 - i
    print(f"audio do corpo: {i} LUFS, pico {pk} dBTP -> ganho {ganho:+.2f} dB "
          f"(pico final {pk + ganho:.1f} dBTP)")
    # som de teclado no gancho, uma batida por letra
    import wave, numpy as np
    sr = 48000; rng = np.random.default_rng(7)
    buf = np.zeros(int(sr * T0))
    def poe(sinal, t, g=1.0):
        i = int(t * sr); m = min(len(sinal), len(buf) - i)
        if m > 0: buf[i:i + m] += g * sinal[:m]
    def tecla(forca=1.0):
        """Tecla mecanica: estalo agudo curto + ressonancia da tecla + 'toc' grave."""
        m = int(0.06 * sr); x = np.arange(m) / sr
        estalo = np.diff(rng.standard_normal(m + 2), 2) * np.exp(-x / 0.0012)
        estalo /= np.abs(estalo).max()
        res = sum(a * np.sin(2 * np.pi * f * rng.uniform(0.92, 1.08) * x) * np.exp(-x / tau)
                  for f, a, tau in ((1150, 0.5, 0.007), (2400, 0.35, 0.005), (3900, 0.25, 0.003)))
        toc = 0.55 * np.sin(2 * np.pi * rng.uniform(280, 360) * x) * np.exp(-x / 0.016)
        return forca * (0.9 * estalo + res + toc)
    for t, _ in TECLAS:
        f = rng.uniform(0.8, 1.0)
        poe(tecla(f), t)                      # tecla descendo
        poe(tecla(f), t + 0.075, 0.30)        # tecla subindo, mais fraca
    # "ligando": tom que sobe enquanto o circulo acende
    m = int(0.5 * sr); x = np.arange(m) / sr
    fq = 180 * (900 / 180) ** (x / 0.5)
    sobe = np.sin(2 * np.pi * np.cumsum(fq) / sr) * np.sin(np.pi * x / 0.5) ** 2
    poe(sobe, 0.0, 0.45)
    # confirmacao: duas notas curtas depois da ultima letra
    for k, (f0, t0) in enumerate(((1047, 2.66), (1568, 2.78))):
        m = int(0.22 * sr); x = np.arange(m) / sr
        nota = (np.sin(2 * np.pi * f0 * x) + 0.3 * np.sin(2 * np.pi * 2 * f0 * x)) * np.exp(-x / 0.06)
        nota[:96] *= np.linspace(0, 1, 96)
        poe(nota, t0, 0.5)
    buf = (buf / np.abs(buf).max() * 0.9 * 32767).astype(np.int16)
    with wave.open("work/teclas.wav", "w") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(np.repeat(buf, 2).tobytes())
    dur_total = N_TOTAL / FPS
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "work/corpo.wav", "-i", "work/teclas.wav",
                    "-filter_complex",
                    f"[0:a]volume={ganho:.2f}dB,adelay={T0 * 1000:.1f}:all=1[c];[1:a]volume=-7dB[t];"
                    f"[c][t]amix=inputs=2:normalize=0:duration=longest,apad,atrim=0:{dur_total:.5f}[a]",
                    "-map", "[a]", "-c:a", "pcm_s24le", "work/mix.wav"], check=True)
    i2, pk2 = mede("work/mix.wav")
    g2 = -23.0 - i2
    print(f"mix final: {i2} LUFS, pico {pk2} dBTP -> ajuste {g2:+.2f} dB")
    return f"volume={g2:.2f}dB"

# ---------------------------------------------------------------- render
def main():
    ganho = monta_audio()
    vk = []
    for a, b in KEEP:
        if a < T_TROCA_JARVIS < b:
            vk += [(a, T_TROCA_JARVIS, True), (T_TROCA_JARVIS, b, False)]
        else:
            vk.append((a, b, b <= T_TROCA_JARVIS))
    vs = "".join(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS{',' + CLAREAR if c else ''}[v{i}];"
                 for i, (a, b, c) in enumerate(vk))
    vs += "".join(f"[v{i}]" for i in range(len(vk)))
    dur_total = N_TOTAL / FPS
    # Se o original fosse vertical, aqui entraria o fundo desfocado; ele e 1920x1080.
    fc = (vs + f"concat=n={len(vk)}:v=1:a=0,fps={FPS_STR},scale={W}:{H},setsar=1,"
          f"trim=end_frame={N_CORPO},setpts=PTS-STARTPTS,"
          f"tpad=start={N_GANCHO}:stop={N_FINAL}:color=black,format=yuv420p[base];"
          f"[1:v]format=rgba[ov];[base][ov]overlay=0:0:format=auto,"
          f"trim=end_frame={N_TOTAL},format=yuv420p[v];"
          f"[2:a]{ganho},atrim=0:{dur_total:.5f}[a]")
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", SRC,
           "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", FPS_STR, "-i", "-",
           "-i", "work/mix.wav", "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
           "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high",
           "-level", "4.1", "-pix_fmt", "yuv420p", "-g", "15", "-bf", "2",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
           "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2",
           "-movflags", "+faststart", "-t", f"{dur_total:.5f}", OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(N_TOTAL):
        p.stdin.write(quadro(n).tobytes())
    p.stdin.close()
    if p.wait():
        sys.exit("ffmpeg falhou")
    tempos = {
        "gancho": [0, round(T0, 2)],
        "retratos": [[f, round(mapa(a), 2), round(mapa(b), 2)] for a, b, f, *_ in RETRATOS],
        "jarvis": [round(J0, 2), round(J1, 2), round(J2, 2)],
        "final": [round(TFINAL, 2), round(dur_total, 3)],
        "legendas": [[round(mapa(a), 2), round(mapa(b), 2), t] for a, b, t in LEGENDAS],
    }
    json.dump(tempos, open("work/tempos.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps(tempos, ensure_ascii=False))

if __name__ == "__main__":
    if len(sys.argv) > 1:      # teste: python3 editar.py <tempo> -> work/overlay.png
        quadro(int(float(sys.argv[1]) * FPS)).save("work/overlay.png")
    else:
        main()
