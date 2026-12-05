"""Emblemas 'holograma' das IAs (somente imagem, sem texto). Teste: python3 holograma.py"""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops

LAR = (242, 140, 40); QUENTE = (255, 214, 150); CIANO = (90, 220, 255)

def _polar(c, r, a):
    return (c + r * math.cos(math.radians(a)), c + r * math.sin(math.radians(a)))

def emblema_camera(tam=460, t=0.0):
    """Lente/iris de camera dentro de um HUD circular. t anima rotacoes e varredura."""
    S = tam * 2; c = S / 2; k = S / 920
    L = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    def arc(r, a0, a1, cor, w): d.arc((c - r, c - r, c + r, c + r), a0, a1, fill=cor + (255,), width=max(1, int(w * k)))
    # anel externo com marcas de escala
    R = 430 * k
    for i in range(72):
        a = i * 5 + t * 12
        r0 = R - (26 if i % 6 == 0 else 12) * k
        d.line(_polar(c, r0, a) + _polar(c, R, a), fill=LAR + (255 if i % 6 == 0 else 150,), width=int(4 * k))
    arc(R + 2 * k, 0, 360, LAR, 3)
    # arcos segmentados girando em sentidos opostos
    for j in range(3): arc(385 * k, t * 40 + j * 120, t * 40 + j * 120 + 80, LAR, 14)
    for j in range(4): arc(350 * k, -t * 65 + j * 90, -t * 65 + j * 90 + 30, CIANO, 6)
    for j in range(2): arc(322 * k, t * 90 + j * 180, t * 90 + j * 180 + 130, QUENTE, 4)
    # varredura tipo radar
    sw = Image.new("RGBA", (S, S), (0, 0, 0, 0)); ds = ImageDraw.Draw(sw)
    a = t * 150
    for i in range(50):
        ds.pieslice((c - 310 * k, c - 310 * k, c + 310 * k, c + 310 * k), a - i * 1.4 - 1.5, a - i * 1.4,
                    fill=LAR + (int(120 * (1 - i / 50) ** 2),))
    L = Image.alpha_composite(sw, L); d = ImageDraw.Draw(L)
    # corpo da lente
    d.ellipse((c - 300 * k, c - 300 * k, c + 300 * k, c + 300 * k), outline=LAR + (255,), width=int(10 * k))
    d.ellipse((c - 268 * k, c - 268 * k, c + 268 * k, c + 268 * k), outline=LAR + (120,), width=int(3 * k))
    # laminas do diafragma
    n, ro, ri = 8, 258 * k, 118 * k
    for i in range(n):
        a = i * 360 / n + t * 20
        p0 = _polar(c, ro, a); p1 = _polar(c, ri, a + 62); p2 = _polar(c, ro, a + 360 / n)
        d.polygon([p0, p1, p2], fill=LAR + (38,))
        d.line([p0, p1], fill=LAR + (255,), width=int(5 * k))
    d.ellipse((c - ri, c - ri, c + ri, c + ri), fill=(8, 10, 16, 255), outline=QUENTE + (255,), width=int(8 * k))
    # pupila brilhante
    for r, al in ((86, 60), (62, 120), (40, 255)):
        d.ellipse((c - r * k, c - r * k, c + r * k, c + r * k), fill=LAR + (al,))
    d.ellipse((c - 18 * k, c - 18 * k, c + 18 * k, c + 18 * k), fill=(255, 250, 235, 255))
    d.ellipse((c - 70 * k, c - 78 * k, c - 34 * k, c - 42 * k), fill=(255, 255, 255, 210))   # reflexo
    # mira
    for a in (0, 90, 180, 270):
        d.line(_polar(c, 130 * k, a) + _polar(c, 200 * k, a), fill=QUENTE + (230,), width=int(4 * k))
    # cantoneiras do HUD
    m, q = 20 * k, 90 * k
    for sx, sy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        x = m if sx == 0 else S - m; y = m if sy == 0 else S - m
        d.line((x, y, x + (q if sx == 0 else -q), y), fill=CIANO + (255,), width=int(6 * k))
        d.line((x, y, x, y + (q if sy == 0 else -q)), fill=CIANO + (255,), width=int(6 * k))
    # brilho + fundo escuro translucido
    glow = L.filter(ImageFilter.GaussianBlur(22 * k))
    glow2 = L.filter(ImageFilter.GaussianBlur(60 * k))
    fundo = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(fundo).ellipse((c - 440 * k, c - 440 * k, c + 440 * k, c + 440 * k), fill=(6, 8, 14, 170))
    fundo = fundo.filter(ImageFilter.GaussianBlur(10 * k))
    out = fundo
    for g in (glow2, glow, glow, L): out = Image.alpha_composite(out, g)
    # linhas de varredura (efeito holograma)
    al = out.getchannel("A"); ln = Image.new("L", (S, S), 255); dl = ImageDraw.Draw(ln)
    for y in range(0, S, 8): dl.line((0, y, S, y), fill=205, width=2)
    out.putalpha(ImageChops.multiply(al, ln))
    return out.resize((tam, tam), Image.LANCZOS)

if __name__ == "__main__":
    from PIL import ImageFont
    base = Image.open("work/src7.png").convert("RGBA")
    e = emblema_camera(460, t=0.6)
    base.alpha_composite(e, (215, 400))
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", 56)
    ImageDraw.Draw(base).text((960, 922), "Essa aqui cuida de toda a parte de câmeras", font=f, fill="white",
                              anchor="mm", stroke_width=6, stroke_fill="black")
    base.convert("RGB").save("previas/proposta_sexta_feira.png")


def emblema_retrato(foto, tam=500, t=0.0, centro=(0.51, 0.40), zoom=0.35):
    """Retrato da IA em circulo, dentro da moldura de HUD (sem texto).
    centro = posicao do rosto na foto (fracao); zoom = raio do recorte (fracao da largura)."""
    S = tam * 2; c = S / 2; k = S / 920
    L = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    def arc(r, a0, a1, cor, w): d.arc((c - r, c - r, c + r, c + r), a0, a1, fill=cor + (255,), width=max(1, int(w * k)))
    R = 430 * k
    for i in range(72):
        a = i * 5 + t * 12
        r0 = R - (26 if i % 6 == 0 else 12) * k
        d.line(_polar(c, r0, a) + _polar(c, R, a), fill=LAR + (255 if i % 6 == 0 else 150,), width=int(4 * k))
    arc(R + 2 * k, 0, 360, LAR, 3)
    for j in range(3): arc(388 * k, t * 40 + j * 120, t * 40 + j * 120 + 80, LAR, 14)
    for j in range(4): arc(358 * k, -t * 65 + j * 90, -t * 65 + j * 90 + 30, CIANO, 6)
    rp = 335 * k
    d.ellipse((c - rp - 6 * k, c - rp - 6 * k, c + rp + 6 * k, c + rp + 6 * k), outline=QUENTE + (255,), width=int(8 * k))
    m, q = 20 * k, 90 * k
    for sx, sy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        x = m if sx == 0 else S - m; y = m if sy == 0 else S - m
        d.line((x, y, x + (q if sx == 0 else -q), y), fill=CIANO + (255,), width=int(6 * k))
        d.line((x, y, x, y + (q if sy == 0 else -q)), fill=CIANO + (255,), width=int(6 * k))
    glow = L.filter(ImageFilter.GaussianBlur(22 * k)); glow2 = L.filter(ImageFilter.GaussianBlur(60 * k))
    fundo = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(fundo).ellipse((c - 440 * k, c - 440 * k, c + 440 * k, c + 440 * k), fill=(6, 8, 14, 190))
    fundo = fundo.filter(ImageFilter.GaussianBlur(10 * k))
    # retrato recortado em circulo
    fw, fh = foto.size; r = zoom * fw; cx, cy = centro[0] * fw, centro[1] * fh
    rec = foto.convert("RGBA").crop((int(cx - r), int(cy - r), int(cx + r), int(cy + r))).resize((int(2 * rp), int(2 * rp)), Image.LANCZOS)
    # linhas de varredura leves + faixa de scanner que desce pelo rosto
    n = rec.size[0]; ov = Image.new("RGBA", rec.size, (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
    for y in range(0, n, 10): do.line((0, y, n, y), fill=(0, 0, 0, 34), width=3)
    ys = int((t * 0.45 % 1.0) * n)
    for i in range(60):
        do.line((0, ys - i * 2, n, ys - i * 2), fill=LAR + (int(95 * (1 - i / 60) ** 2),), width=2)
    do.line((0, ys, n, ys), fill=QUENTE + (230,), width=4)
    rec = Image.alpha_composite(rec, ov)
    mask = Image.new("L", rec.size, 0); ImageDraw.Draw(mask).ellipse((0, 0, n - 1, n - 1), fill=255)
    out = fundo
    for g in (glow2, glow): out = Image.alpha_composite(out, g)
    out.paste(rec, (int(c - rp), int(c - rp)), mask)
    for g in (glow, L): out = Image.alpha_composite(out, g)
    return out.resize((tam, tam), Image.LANCZOS)

if __name__ == "__main__":
    base = Image.open("work/src7.png").convert("RGBA")
    e = emblema_retrato(Image.open("midia/sexta_feira.png"), 520, t=0.6)
    base.alpha_composite(e, (195, 355))
    ImageDraw.Draw(base).text((960, 922), "Essa aqui cuida de toda a parte de câmeras", font=f, fill="white",
                              anchor="mm", stroke_width=6, stroke_fill="black")
    base.convert("RGB").save("previas/proposta_sexta_feira_foto.png")
