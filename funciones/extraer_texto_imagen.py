import pytesseract
from PIL import Image

# Le decimos a Python exactamente dónde está instalado Tesseract
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def extraer_texto(ruta_imagen):
    imagen = Image.open(ruta_imagen)
    texto = pytesseract.image_to_string(imagen, lang="spa")
    return texto

# Prueba directa
if __name__ == "__main__":
    ruta = input("Ruta de la imagen a leer: ")
    resultado = extraer_texto(ruta)
    print("\nTexto encontrado en la imagen:\n")
    print(resultado)