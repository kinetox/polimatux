"""
Genera un icono simple, limpio y MUY visible para Polymatux.
Usa formas geométricas básicas con colores sólidos de alto contraste.
"""
from PIL import Image, ImageDraw, ImageFont
import os

def crear_icono():
    size = 512
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cx, cy = size // 2, size // 2

    # ─── Fondo: círculo gris oscuro sólido ────────────────────────
    draw.ellipse([cx - 256, cy - 256, cx + 256, cy + 256], fill=(45, 45, 55, 255))

    # ─── Borde: anillo dorado ─────────────────────────────────────
    for r in range(250, 240, -1):
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(210, 175, 55, 255))

    # ─── Círculo interior más oscuro ──────────────────────────────
    draw.ellipse([cx - 230, cy - 230, cx + 230, cy + 230], fill=(35, 35, 45, 255))

    # ─── Búho simplificado (formas básicas) ───────────────────────
    # Cuerpo (óvalo bronce)
    draw.ellipse([cx - 90, cy - 40, cx + 90, cy + 90], fill=(170, 130, 55, 255))
    draw.ellipse([cx - 90, cy - 40, cx + 90, cy + 90], outline=(120, 90, 30, 255), width=4)

    # Cabeza (círculo)
    draw.ellipse([cx - 70, cy - 100, cx + 70, cy - 10], fill=(200, 160, 70, 255))
    draw.ellipse([cx - 70, cy - 100, cx + 70, cy - 10], outline=(140, 100, 35, 255), width=4)

    # Ojos (rubí - rojo intenso)
    for ox in [-30, 30]:
        # Anillo dorado
        draw.ellipse([cx + ox - 22, cy - 75 - 22, cx + ox + 22, cy - 75 + 22], fill=(210, 175, 55, 255))
        # Ojo rojo
        draw.ellipse([cx + ox - 16, cy - 75 - 16, cx + ox + 16, cy - 75 + 16], fill=(220, 15, 25, 255))
        # Pupila negra
        draw.ellipse([cx + ox - 8, cy - 75 - 8, cx + ox + 8, cy - 75 + 8], fill=(10, 5, 5, 255))
        # Brillo
        draw.ellipse([cx + ox - 4, cy - 75 - 6, cx + ox - 1, cy - 75 - 3], fill=(255, 200, 200, 200))

    # Pico (triángulo dorado)
    draw.polygon([(cx - 8, cy - 40), (cx + 8, cy - 40), (cx, cy - 20)], fill=(230, 195, 45, 255), outline=(160, 120, 20, 255), width=2)

    # Chip en el cuerpo (rectángulo negro)
    draw.rounded_rectangle([cx - 25, cy + 15, cx + 25, cy + 55], radius=4, fill=(15, 15, 20, 255), outline=(100, 100, 110, 255), width=3)

    # Circuitos (líneas simples)
    draw.line([(cx - 25, cy + 35), (cx - 80, cy + 35), (cx - 80, cy - 20)], fill=(0, 180, 255, 255), width=3)
    draw.line([(cx + 25, cy + 35), (cx + 80, cy + 35), (cx + 80, cy - 20)], fill=(0, 180, 255, 255), width=3)
    draw.line([(cx - 25, cy + 25), (cx - 70, cy + 25), (cx - 70, cy + 70)], fill=(255, 200, 50, 255), width=3)
    draw.line([(cx + 25, cy + 25), (cx + 70, cy + 25), (cx + 70, cy + 70)], fill=(255, 200, 50, 255), width=3)

    # ─── Texto "P" grande y visible ───────────────────────────────
    try:
        font = ImageFont.truetype("segoeuib.ttf", 160)
    except:
        try:
            font = ImageFont.truetype("arialbd.ttf", 160)
        except:
            font = ImageFont.load_default()

    # Sombra del texto
    draw.text((cx - 45 + 3, cy + 5 + 3), "P", fill=(0, 0, 0, 150), font=font)
    # Texto blanco brillante
    draw.text((cx - 45, cy + 5), "P", fill=(255, 255, 255, 255), font=font)

    # ─── Guardar ──────────────────────────────────────────────────
    # Versión transparente
    img.save("polymatux_emblema.png", "PNG")

    # Versión con fondo blanco para .ico
    img_bg = Image.new("RGBA", (size, size), (255, 255, 255, 255))
    img_bg.paste(img, (0, 0), img)

    # Borde sutil
    draw_bg = ImageDraw.Draw(img_bg)
    draw_bg.ellipse([cx - 254, cy - 254, cx + 254, cy + 254], outline=(200, 200, 200, 255), width=2)

    img_bg.save("polymatux_emblema_bg.png", "PNG")

    # ICO
    sizes = [16, 24, 32, 48, 64, 128, 256]
    icons = []
    for s in sizes:
        resized = img_bg.resize((s, s), Image.Resampling.LANCZOS)
        icons.append(resized)

    icons[0].save(
        "polymatux.ico",
        format="ICO",
        sizes=[(s, s) for s in sizes],
        append_images=icons[1:]
    )

    print("✅ Icono regenerado con colores sólidos de alto contraste")
    print("   - Fondo gris oscuro (#2d2d37)")
    print("   - Borde dorado brillante")
    print("   - Ojos rojo rubí intenso")
    print("   - Letra P blanca grande")
    print("   - Circuitos azul eléctrico y dorado")

if __name__ == "__main__":
    crear_icono()
