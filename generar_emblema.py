"""
Genera el emblema oficial de Polymatux — Sócrates de Silicio
Moneda/medalla 3D con búho mecánico, chip y circuitos
Colores oscuros y contrastados para máxima visibilidad
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math
import os

def crear_emblema():
    size = 1024
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cx, cy = size // 2, size // 2

    # ═══════════════════════════════════════════════════════════════
    # 1. FONDO: Círculo base gris oscuro/bronce
    # ═══════════════════════════════════════════════════════════════
    for r in range(420, 0, -1):
        t = r / 420
        r_col = int(60 + (90 - 60) * (1 - t))
        g_col = int(50 + (75 - 50) * (1 - t))
        b_col = int(40 + (55 - 40) * (1 - t))
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(r_col, g_col, b_col, 255))

    # Textura de metal cepillado (líneas finas radiales más visibles)
    for ang in range(0, 360, 2):
        rad = math.radians(ang)
        x1 = cx + int(50 * math.cos(rad))
        y1 = cy + int(50 * math.sin(rad))
        x2 = cx + int(410 * math.cos(rad))
        y2 = cy + int(410 * math.sin(rad))
        alpha = 6
        draw.line([(x1, y1), (x2, y2)], fill=(160, 130, 80, alpha), width=1)

    # ═══════════════════════════════════════════════════════════════
    # 2. BORDE EXTERIOR: Esmalte azul oscuro intenso
    # ═══════════════════════════════════════════════════════════════
    for r in range(415, 340, -1):
        t = (415 - r) / 75
        r_col = int(5 + (15 - 5) * t)
        g_col = int(10 + (25 - 10) * t)
        b_col = int(40 + (70 - 40) * t)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(r_col, g_col, b_col, 255))

    # Borde dorado brillante del anillo
    for r in range(340, 334, -1):
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(200, 160, 40, 220))

    # ═══════════════════════════════════════════════════════════════
    # 3. TEXTO DEL BORDE: "POLYMATUX" arriba, "SÓCRATES DE SILICIO" abajo
    # ═══════════════════════════════════════════════════════════════
    try:
        font_texto = ImageFont.truetype("segoeui.ttf", 48)
        font_texto_bold = ImageFont.truetype("segoeuib.ttf", 52)
    except:
        try:
            font_texto = ImageFont.truetype("arial.ttf", 48)
            font_texto_bold = ImageFont.truetype("arialbd.ttf", 52)
        except:
            font_texto = ImageFont.load_default()
            font_texto_bold = font_texto

    # Texto superior: POLYMATUX
    texto_sup = "POLYMATUX"
    angulo_inicio = 200
    angulo_fin = 340
    paso = (angulo_fin - angulo_inicio) / (len(texto_sup) - 1)
    radio_texto = 378

    for i, letra in enumerate(texto_sup):
        ang = angulo_inicio + paso * i
        rad = math.radians(ang)
        x = cx + int(radio_texto * math.cos(rad))
        y = cy + int(radio_texto * math.sin(rad))
        # Sombra
        draw.text((x + 1, y + 1), letra, fill=(0, 0, 0, 120), font=font_texto_bold, anchor="mm")
        # Letra bronce brillante
        draw.text((x, y), letra, fill=(220, 180, 60, 255), font=font_texto_bold, anchor="mm")

    # Texto inferior: SÓCRATES DE SILICIO
    texto_inf = "SÓCRATES DE SILICIO"
    angulo_inicio = 340
    angulo_fin = 200
    paso = (angulo_fin - angulo_inicio) / (len(texto_inf) - 1)
    radio_texto = 378

    for i, letra in enumerate(texto_inf):
        ang = angulo_inicio + paso * i
        rad = math.radians(ang)
        x = cx + int(radio_texto * math.cos(rad))
        y = cy + int(radio_texto * math.sin(rad))
        draw.text((x + 1, y + 1), letra, fill=(0, 0, 0, 120), font=font_texto_bold, anchor="mm")
        draw.text((x, y), letra, fill=(220, 180, 60, 255), font=font_texto_bold, anchor="mm")

    # ═══════════════════════════════════════════════════════════════
    # 4. ICONOS DE ÁTOMO (separadores)
    # ═══════════════════════════════════════════════════════════════
    def dibujar_atomo(draw, cx_at, cy_at, tam=20):
        colores = [(0, 200, 255, 220), (180, 100, 255, 220), (255, 200, 50, 220)]
        for i, color in enumerate(colores):
            ang = i * 60
            draw.ellipse(
                [cx_at - tam, cy_at - tam//3, cx_at + tam, cy_at + tam//3],
                outline=color, width=3
            )
        draw.ellipse([cx_at - 5, cy_at - 5, cx_at + 5, cy_at + 5], fill=(200, 230, 255, 255))

    dibujar_atomo(draw, cx - 280, cy - 5, 18)
    dibujar_atomo(draw, cx + 280, cy - 5, 18)

    # ═══════════════════════════════════════════════════════════════
    # 5. BÚHO MECÁNICO (centro) - colores más contrastados
    # ═══════════════════════════════════════════════════════════════
    cuerpo_color = (160, 120, 50)       # Bronce oscuro
    cuerpo_oscuro = (110, 80, 30)       # Bronce muy oscuro
    cuerpo_claro = (200, 160, 80)       # Bronce claro
    metal_brillo = (230, 200, 120)      # Brillo dorado

    # Cuerpo principal
    draw.ellipse([cx - 100, cy - 60, cx + 100, cy + 100], fill=cuerpo_color, outline=cuerpo_oscuro, width=4)

    # Plumas metálicas
    for i in range(-80, 81, 12):
        x1 = cx + i
        y1 = cy + 20
        x2 = cx + i + 10
        y2 = cy + 80
        draw.arc([x1 - 20, y1, x2 + 20, y2], 0, 180, fill=(cuerpo_oscuro[0], cuerpo_oscuro[1], cuerpo_oscuro[2], 150), width=3)

    # Cabeza
    draw.ellipse([cx - 75, cy - 110, cx + 75, cy - 20], fill=cuerpo_claro, outline=cuerpo_oscuro, width=4)

    # Ojos (rubí intenso)
    ojo_izq = (cx - 35, cy - 75)
    ojo_der = (cx + 35, cy - 75)
    radio_ojo = 18

    for ojo in [ojo_izq, ojo_der]:
        # Círculo exterior (oro)
        draw.ellipse([ojo[0] - radio_ojo - 4, ojo[1] - radio_ojo - 4,
                      ojo[0] + radio_ojo + 4, ojo[1] + radio_ojo + 4],
                     fill=(200, 160, 40, 255))
        # Rubí (rojo intenso)
        for r in range(radio_ojo, 0, -1):
            t = r / radio_ojo
            r_col = int(200 + (255 - 200) * (1 - t))
            g_col = int(5 + (20 - 5) * (1 - t))
            b_col = int(10 + (30 - 10) * (1 - t))
            draw.ellipse([ojo[0] - r, ojo[1] - r, ojo[0] + r, ojo[1] + r],
                        fill=(r_col, g_col, b_col, 255))
        # Brillo del ojo
        draw.ellipse([ojo[0] - 7, ojo[1] - 9, ojo[0] - 2, ojo[1] - 4],
                    fill=(255, 220, 220, 220))

    # Pico (triángulo dorado)
    draw.polygon([(cx - 10, cy - 45), (cx + 10, cy - 45), (cx, cy - 22)],
                fill=(230, 190, 40), outline=(160, 120, 20), width=3)

    # Cejas metálicas
    draw.line([(cx - 65, cy - 95), (cx - 25, cy - 90)], fill=(80, 60, 20, 255), width=5)
    draw.line([(cx + 65, cy - 95), (cx + 25, cy - 90)], fill=(80, 60, 20, 255), width=5)

    # Alas
    draw.polygon([(cx - 100, cy - 20), (cx - 160, cy + 40), (cx - 100, cy + 60)],
                fill=cuerpo_oscuro, outline=(80, 55, 15), width=3)
    draw.polygon([(cx + 100, cy - 20), (cx + 160, cy + 40), (cx + 100, cy + 60)],
                fill=cuerpo_oscuro, outline=(80, 55, 15), width=3)

    # ═══════════════════════════════════════════════════════════════
    # 6. CHIP QFN
    # ═══════════════════════════════════════════════════════════════
    chip_x, chip_y = cx, cy + 20
    chip_w, chip_h = 50, 50

    draw.rounded_rectangle(
        [chip_x - chip_w//2, chip_y - chip_h//2, chip_x + chip_w//2, chip_y + chip_h//2],
        radius=4, fill=(10, 10, 15, 255), outline=(80, 80, 90, 255), width=3
    )

    draw.text((chip_x, chip_y), "◈", fill=(0, 200, 255, 255), font=font_texto, anchor="mm")

    # Pines QFN
    pin_size = 4
    pin_color = (200, 200, 210)
    for lado in range(4):
        for pin in range(-3, 4):
            if lado == 0:
                px = chip_x + pin * 7
                py = chip_y - chip_h//2 - 3
            elif lado == 1:
                px = chip_x + chip_w//2 + 3
                py = chip_y + pin * 7
            elif lado == 2:
                px = chip_x + pin * 7
                py = chip_y + chip_h//2 + 3
            else:
                px = chip_x - chip_w//2 - 3
                py = chip_y + pin * 7
            draw.rectangle([px - pin_size//2, py - pin_size//2,
                          px + pin_size//2, py + pin_size//2],
                         fill=pin_color)

    # ═══════════════════════════════════════════════════════════════
    # 7. CIRCUITOS (pistas más visibles)
    # ═══════════════════════════════════════════════════════════════
    def dibujar_pista(draw, x1, y1, x2, y2, color, ancho=3):
        mid_x = (x1 + x2) // 2
        draw.line([(x1, y1), (mid_x, y1), (mid_x, y2), (x2, y2)],
                 fill=color, width=ancho)
        draw.ellipse([x2 - 4, y2 - 4, x2 + 4, y2 + 4], fill=color)

    colores_pistas = [(0, 180, 255, 255), (0, 220, 255, 220), (255, 200, 50, 255), (255, 160, 0, 220)]
    destinos = [
        (cx - 140, cy - 60), (cx + 140, cy - 60),
        (cx - 130, cy + 80), (cx + 130, cy + 80),
        (cx - 100, cy - 100), (cx + 100, cy - 100),
        (cx - 150, cy + 20), (cx + 150, cy + 20),
    ]

    for i, (dx, dy) in enumerate(destinos):
        color = colores_pistas[i % len(colores_pistas)]
        dibujar_pista(draw, chip_x, chip_y, dx, dy, color, 3)

    # ═══════════════════════════════════════════════════════════════
    # 8. BRILLO Y SOMBRA 3D
    # ═══════════════════════════════════════════════════════════════
    # Sombra exterior
    for r in range(430, 420, -1):
        alpha = int(80 * (1 - (430 - r) / 10))
        draw.ellipse([cx - r, cy - r + 5, cx + r, cy + r + 5],
                    fill=(0, 0, 0, alpha))

    # Brillo superior
    for r in range(300, 200, -10):
        alpha = int(20 * (1 - (300 - r) / 100))
        draw.ellipse([cx - r, cy - r - 20, cx + r, cy - r + 20],
                    fill=(255, 255, 255, alpha))

    # Punto de luz principal
    for r in range(80, 0, -1):
        t = r / 80
        alpha = int(50 * (1 - t))
        draw.ellipse([cx - r, cy - r - 180, cx + r, cy + r - 180],
                    fill=(255, 255, 255, alpha))

    # ═══════════════════════════════════════════════════════════════
    # 9. VERSIÓN CON FONDO BLANCO
    # ═══════════════════════════════════════════════════════════════
    img_fondo_blanco = Image.new("RGBA", (size, size), (255, 255, 255, 255))
    img_fondo_blanco.paste(img, (0, 0), img)
    draw_b = ImageDraw.Draw(img_fondo_blanco)
    for r in range(422, 418, -1):
        draw_b.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(180, 180, 180, 255), width=1)

    # ═══════════════════════════════════════════════════════════════
    # 10. GUARDAR
    # ═══════════════════════════════════════════════════════════════
    img.save("polymatux_emblema.png", "PNG")
    img_fondo_blanco.save("polymatux_emblema_bg.png", "PNG")

    sizes = [16, 24, 32, 48, 64, 128, 256]
    icons = []
    for s in sizes:
        resized = img_fondo_blanco.resize((s, s), Image.Resampling.LANCZOS)
        icons.append(resized)

    icons[0].save(
        "polymatux.ico",
        format="ICO",
        sizes=[(s, s) for s in sizes],
        append_images=icons[1:]
    )

    print("✅ Emblema regenerado con colores oscuros y contrastados")
    print("   - Fondo gris/bronce oscuro")
    print("   - Letras bronce brillante")
    print("   - Ojos rubí intenso")
    print("   - Circuitos azul eléctrico y dorado")

if __name__ == "__main__":
    crear_emblema()
