#!/usr/bin/env python3
"""Desenha logo.svg, print.png e demo.gif do ARA 694 (mesa com bandejas
de entrada/saída e máquina de escrever) usando só PIL."""
import os

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(RAIZ, "assets")
os.makedirs(ASSETS, exist_ok=True)

LOGO = """<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240" viewBox="0 0 240 240">
<rect width="240" height="240" rx="36" fill="#8a6a45"/>
<rect x="18" y="70" width="62" height="96" rx="8" fill="#4c4c4c"/>
<rect x="160" y="70" width="62" height="96" rx="8" fill="#4c4c4c"/>
<rect x="26" y="84" width="46" height="58" fill="#fdf8ea" transform="rotate(-3 49 113)"/>
<rect x="168" y="84" width="46" height="58" fill="#fdf8ea" transform="rotate(3 191 113)"/>
<rect x="82" y="52" width="76" height="88" fill="#fdf8ea"/>
<rect x="92" y="66" width="56" height="7" fill="#b8a888"/><rect x="92" y="82" width="56" height="7" fill="#b8a888"/>
<rect x="92" y="98" width="38" height="7" fill="#b8a888"/>
<rect x="72" y="136" width="96" height="52" rx="12" fill="#2f3e46"/>
<circle cx="94" cy="158" r="8" fill="#1d262b" stroke="#c9c2b2" stroke-width="3"/>
<circle cx="120" cy="158" r="8" fill="#1d262b" stroke="#c9c2b2" stroke-width="3"/>
<circle cx="146" cy="158" r="8" fill="#1d262b" stroke="#c9c2b2" stroke-width="3"/>
<text x="120" y="222" text-anchor="middle" font-family="Georgia,serif" font-size="26" fill="#f7ecd2">ARA 694</text>
</svg>
"""


def fonte(tam):
    for caminho in ("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(caminho):
            return ImageFont.truetype(caminho, tam)
    return ImageFont.load_default()


def papel(d, x, y, w=210, h=120, titulo="", carimbo=False):
    d.rectangle([x + 4, y + 5, x + w + 4, y + h + 5], fill="#2e2e2e")
    d.rectangle([x, y, x + w, y + h], fill="#fdf8ea")
    d.text((x + 14, y + 12), titulo, font=fonte(19), fill="#3a2e1f")
    for i in range(3):
        d.rectangle([x + 14, y + 46 + i * 20, x + w - 20 - i * 26, y + 54 + i * 20],
                    fill="#cbbd9c")
    if carimbo:
        d.rectangle([x + 30, y + h - 42, x + w - 30, y + h - 12],
                    outline="#3e7c4f", width=4)
        d.text((x + 44, y + h - 37), "APROVADO", font=fonte(18), fill="#3e7c4f")


def cena(fase):
    """fase 0..5: folha sai da máquina, vai p/ entrada, ganha carimbo, vai p/ saída."""
    img = Image.new("RGB", (1200, 700), "#8a6a45")
    d = ImageDraw.Draw(img)
    for x in range(0, 1200, 150):
        d.line([x, 0, x, 700], fill="#7d5f3c", width=3)
    d.text((36, 26), "ARA 694 · Automações de Trabalho", font=fonte(36), fill="#f7ecd2")
    d.text((36, 72), "relatórios, atas e follow-ups — você aprova na bandeja",
           font=fonte(22), fill="#ecd9ae")
    for x, rotulo in ((40, "ENTRADA"), (900, "SAÍDA")):
        d.rounded_rectangle([x, 150, x + 260, 600], 14, fill="#4c4c4c")
        d.text((x + 62, 166), rotulo, font=fonte(26), fill="#f0e6cf")
        d.rounded_rectangle([x + 16, 210, x + 244, 580], 8, fill="#555555")
    papel(d, 65, 420, titulo="Ata da reunião")
    if fase >= 5:
        papel(d, 925, 240, titulo="Relatório", carimbo=True)
    # máquina de escrever no meio
    d.rectangle([470, 190, 730, 430], fill="#fdf8ea")
    d.text((500, 220), "RELATÓRIO", font=fonte(26), fill="#3a2e1f")
    for i in range(6):
        if fase >= 1 or i < 3:
            d.rectangle([500, 270 + i * 24, 700 - (i % 3) * 40, 280 + i * 24],
                        fill="#b8a888")
    d.rounded_rectangle([430, 420, 770, 600], 22, fill="#2f3e46")
    for linha in range(3):
        for col in range(8):
            cx, cy = 475 + col * 36, 465 + linha * 42
            d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill="#1d262b",
                      outline="#c9c2b2", width=3)
    if fase in (2, 3):
        papel(d, 65, 240, titulo="Relatório", carimbo=(fase == 3))
    if fase == 4:
        papel(d, 470, 240, titulo="Relatório", carimbo=True)
    return img


def main():
    with open(os.path.join(ASSETS, "logo.svg"), "w", encoding="utf-8") as f:
        f.write(LOGO)
    cena(5).save(os.path.join(ASSETS, "print.png"))
    quadros = [cena(f) for f in range(6)]
    quadros[0].save(os.path.join(ASSETS, "demo.gif"), save_all=True,
                    append_images=quadros[1:] + [quadros[-1]] * 2,
                    duration=650, loop=0)
    print("assets do ara694 gerados")


if __name__ == "__main__":
    main()
