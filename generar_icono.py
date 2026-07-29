"""Genera un icono profesional para Polymatux — Sócrates de Silicio"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

def crear_icono():
    size = 512
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cx, cy = size // 2, size // 2

    # ─── Gradiente de fondo (morado profundo a violeta) ───────────────────
    for r in range(180, 0, -1):
        t = r / 180
        # Degradado: morado oscuro (#1a0a3e) → violeta (#7c3aed) → púrpura claro (#a855f7)
        if t > 0.5:
            t2 = (t - 0.5) * 2
            r_col = int(26 + (124 - 26) * t2)
            g_col = int(10 + (58 - 10) * t2)
            b_col = int(62 + (237 - 62) * t2)
        else:
            t2 = t * 2
            r_col = int(124 + (168 - 124) * t2)
            g_col = int(58 + (85 - 58) * t2)
            b_col = int(237 + (247 - 237) * t2)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(r_col, g_col, b_col, 255))

    # ─── Anillo exterior brillante ───────────────────────────────────────
    for r in range(175, 165, -1):
        alpha = int(80 * (1 - (175 - r) / 10))
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(168, 85, 247, alpha), width=2)

    # ─── Anillo cian (neón) ──────────────────────────────────────────────
    for r in range(160, 155, -1):
        alpha = int(60 * (1 - (160 - r) / 5))
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(6, 182, 212, alpha), width=2)

    # ─── Círculo interior (oscuro) ───────────────────────────────────────
    for r in range(130, 0, -1):
        t = r / 130
        alpha = int(180 * (1 - t * 0.3))
        r_col = int(15 + (30 - 15) * (1 - t))
        g_col = int(5 + (15 - 5) * (1 - t))
        b_col = int(30 + (60 - 30) * (1 - t))
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(r_col, g_col, b_col, alpha))

    # ─── Letra "P" con diseño moderno ────────────────────────────────────
    try:
        font = ImageFont.truetype("segoeui.ttf", 200)
    except:
        try:
            font = ImageFont.truetype("arial.ttf", 200)
        except:
            font = ImageFont.load_default()

    # Sombra
    draw.text((cx - 60 + 4, cy - 100 + 4), "P", fill=(0, 0, 0, 100), font=font)
    # Letra principal (blanco con opacidad)
    draw.text((cx - 60, cy - 100), "P", fill=(255, 255, 255, 240), font=font)

    # ─── Partículas decorativas ──────────────────────────────────────────
    # Punto cian brillante
    draw.ellipse([cx + 70, cy - 60, cx + 80, cy - 50], fill=(6, 182, 212, 200))
    # Punto púrpura claro
    draw.ellipse([cx - 80, cy + 52, cx - 72, cy + 60], fill=(168, 85, 247, 180))
    # Punto blanco pequeño
    draw.ellipse([cx + 50, cy + 65, cx + 55, cy + 70], fill=(255, 255, 255, 150))

    # ─── Guardar ─────────────────────────────────────────────────────────
    # PNG
    img.save("polymatux_icon.png", "PNG")

    # ICO con múltiples tamaños
    sizes = [16, 24, 32, 48, 64, 128, 256]
    icons = []
    for s in sizes:
        resized = img.resize((s, s), Image.Resampling.LANCZOS)
        icons.append(resized)

    icons[0].save(
        "polymatux.ico",
        format="ICO",
        sizes=[(s, s) for s in sizes],
        append_images=icons[1:]
    )

    print("✅ Icono profesional creado: polymatux.ico")
    print("✅ PNG: polymatux_icon.png")

if __name__ == "__main__":
    crear_icono()
