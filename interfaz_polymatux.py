"""Interfaz de escritorio de Polymatux, Sócrates de Silicio."""

from __future__ import annotations

import contextlib
import ctypes
import io
import os
import sys
from pathlib import Path
from urllib.parse import unquote

from PyQt6.QtCore import Qt, QThread, QUrl, pyqtSignal
from PyQt6.QtGui import QDesktopServices, QFont, QIcon, QTextCursor
from PyQt6.QtWidgets import (
    QApplication,
    QDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QComboBox,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTextBrowser,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


BASE_DIR = Path(__file__).resolve().parent
ICON_PATH = BASE_DIR / "polymatux.ico"
INK = "#182638"
INK_SOFT = "#27394b"
PAPER = "#f5f2eb"
CARD = "#fffefa"
TEXT = "#253241"
MUTED = "#72808a"
GOLD = "#bd9853"
TEAL = "#397f79"
LINE = "#e4e0d6"


class HiloEjecutor(QThread):
    resultado_listo = pyqtSignal(object)
    progreso = pyqtSignal(str)

    def __init__(self, funcion, argumento=None):
        super().__init__()
        self.funcion = funcion
        self.argumento = argumento

    def run(self):
        funciones_dir = str(BASE_DIR / "funciones")
        if funciones_dir not in sys.path:
            sys.path.insert(0, funciones_dir)
        salida = io.StringIO()
        try:
            # El acceso de Windows usa pythonw.exe, donde stdout/stderr pueden
            # ser None. FastEmbed/tqdm escriben mensajes de descarga en stderr.
            with contextlib.redirect_stdout(salida), contextlib.redirect_stderr(salida):
                resultado = self.funcion(self.argumento) if self.argumento is not None else self.funcion()
            texto = salida.getvalue().strip()
            if isinstance(resultado, dict) and resultado.get("tipo") == "html":
                self.resultado_listo.emit(resultado)
            else:
                if isinstance(resultado, dict) and resultado.get("tipo") == "texto":
                    resultado = resultado.get("texto", "")
                if resultado:
                    texto = f"{texto}\n{resultado}" if texto else str(resultado)
                self.resultado_listo.emit(texto or "La operación ha concluido.")
        except Exception as error:
            self.resultado_listo.emit(f"No se pudo completar la operación.\n\n{error}")


class DialogoEntrada(QDialog):
    """Entrada contextual: URL y texto para artículos, campo breve para otras acciones."""

    def __init__(self, nombre, info, parent=None):
        super().__init__(parent)
        self.nombre = nombre
        self.info = info
        self.resultado = None
        self.setWindowTitle(nombre)
        self.setWindowIcon(QIcon(str(ICON_PATH)))
        self.setMinimumWidth(540)
        self.setStyleSheet(f"QDialog {{ background: {PAPER}; color: {TEXT}; }}")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 26, 28, 24)
        layout.setSpacing(12)

        titulo = QLabel(nombre)
        titulo.setObjectName("dialogTitle")
        detalle = QLabel(info.get("ayuda", info.get("descripcion", "")))
        detalle.setWordWrap(True)
        detalle.setObjectName("dialogHelp")
        layout.addWidget(titulo)
        layout.addWidget(detalle)

        self.campo_url = None
        self.combo_modo = None
        self.es_busqueda = nombre == "Buscar en Mnemosfera (título o palabra clave)"
        if nombre == "Destilar artículo web":
            etiqueta_url = QLabel("ENLACE DEL ARTÍCULO")
            etiqueta_url.setObjectName("fieldLabel")
            self.campo_url = QLineEdit()
            self.campo_url.setPlaceholderText("https://…")
            self.campo_url.setMinimumHeight(42)
            self.campo_texto = QTextEdit()
            self.campo_texto.setPlaceholderText("Pega aquí el texto del artículo")
            self.campo_texto.setMinimumHeight(210)
            layout.addWidget(etiqueta_url)
            layout.addWidget(self.campo_url)
            etiqueta_texto = QLabel("TEXTO QUE QUIERES DESTILAR")
            etiqueta_texto.setObjectName("fieldLabel")
            layout.addWidget(etiqueta_texto)
            layout.addWidget(self.campo_texto, 1)
        elif nombre == "Destilar texto libre":
            etiqueta = QLabel(info.get("etiqueta_entrada", "Pega el texto:"))
            etiqueta.setObjectName("fieldLabel")
            self.campo_texto = QTextEdit()
            self.campo_texto.setPlaceholderText("Pega aquí un fragmento, ensayo, apunte o transcripción")
            self.campo_texto.setMinimumHeight(250)
            layout.addWidget(etiqueta)
            layout.addWidget(self.campo_texto, 1)
        elif self.es_busqueda:
            etiqueta = QLabel(info.get("etiqueta_entrada", "Busca en Mnemosfera:"))
            etiqueta.setObjectName("fieldLabel")
            self.campo_texto = QLineEdit()
            self.campo_texto.setPlaceholderText("Una idea, nombre, concepto o frase")
            self.campo_texto.setMinimumHeight(44)
            self.combo_modo = QComboBox()
            self.combo_modo.addItem("Combinada · palabras y significado", "combinada")
            self.combo_modo.addItem("Literal · títulos, metadatos y texto", "literal")
            self.combo_modo.addItem("Semántica · ideas expresadas de otra forma", "semantica")
            layout.addWidget(etiqueta)
            layout.addWidget(self.campo_texto)
            layout.addWidget(self.combo_modo)
        else:
            etiqueta = QLabel(info.get("etiqueta_entrada", "Tu consulta"))
            etiqueta.setObjectName("fieldLabel")
            self.campo_texto = QLineEdit()
            self.campo_texto.setPlaceholderText(
                "Pega la URL de YouTube" if "YouTube" in nombre else "Una palabra, nombre o concepto"
            )
            self.campo_texto.setMinimumHeight(44)
            layout.addWidget(etiqueta)
            layout.addWidget(self.campo_texto)

        botones = QHBoxLayout()
        botones.addStretch()
        cancelar = QPushButton("Volver")
        cancelar.setObjectName("secondaryButton")
        cancelar.clicked.connect(self.reject)
        iniciar = QPushButton("Buscar" if self.es_busqueda else "Comenzar")
        iniciar.setObjectName("primaryButton")
        iniciar.clicked.connect(self.aceptar)
        botones.addWidget(cancelar)
        if self.es_busqueda:
            indexar = QPushButton("Actualizar índice")
            indexar.setObjectName("secondaryButton")
            indexar.setToolTip("Lee la bóveda y prepara la búsqueda semántica en este equipo")
            indexar.clicked.connect(self.aceptar_indexacion)
            botones.addWidget(indexar)
        botones.addWidget(iniciar)
        layout.addLayout(botones)

        self.setStyleSheet(self.styleSheet() + f"""
            QLabel#dialogTitle {{ color: {INK}; font: 600 22px 'Segoe UI'; }}
            QLabel#dialogHelp {{ color: {MUTED}; font-size: 13px; padding-bottom: 4px; }}
            QLabel#fieldLabel {{ color: {TEAL}; font-size: 10px; font-weight: 700; letter-spacing: 1px; }}
            QLineEdit, QTextEdit {{ background: {CARD}; color: {TEXT}; border: 1px solid {LINE};
                border-radius: 9px; padding: 10px 12px; font-size: 13px; }}
            QLineEdit:focus, QTextEdit:focus {{ border: 1px solid {TEAL}; }}
            QPushButton {{ min-height: 38px; padding: 0 18px; border-radius: 8px; font-weight: 600; }}
            QPushButton#secondaryButton {{ background: transparent; color: {MUTED}; border: 1px solid {LINE}; }}
            QPushButton#primaryButton {{ background: {INK}; color: white; border: none; }}
            QPushButton#primaryButton:hover {{ background: {TEAL}; }}
        """)

    def aceptar(self):
        if self.es_busqueda:
            consulta = self.campo_texto.text().strip()
            if not consulta:
                QMessageBox.information(self, "Falta la consulta", "Escribe una palabra o una idea para buscar.")
                return
            self.resultado = {"consulta": consulta, "modo": self.combo_modo.currentData()}
        elif self.campo_url is not None:
            url = self.campo_url.text().strip()
            texto = self.campo_texto.toPlainText().strip()
            if not url or not texto:
                QMessageBox.information(self, "Falta información", "Añade el enlace y el texto del artículo.")
                return
            self.resultado = {"url": url, "texto": texto}
        elif isinstance(self.campo_texto, QTextEdit):
            self.resultado = self.campo_texto.toPlainText().strip()
            if not self.resultado:
                QMessageBox.information(self, "Falta el texto", "Pega el texto que quieres destilar.")
                return
        else:
            self.resultado = self.campo_texto.text().strip()
            if not self.resultado:
                return
        self.accept()

    def aceptar_indexacion(self):
        self.resultado = {"accion": "indexar"}
        self.accept()


class TarjetaFuncion(QFrame):
    activada = pyqtSignal(str)

    def __init__(self, nombre, simbolo, titulo, descripcion, acento):
        super().__init__()
        self.nombre = nombre
        self.setObjectName("functionCard")
        self.setStyleSheet(f"""
            QFrame#functionCard {{ background: {CARD}; border: 1px solid {LINE}; border-radius: 14px; }}
            QFrame#functionCard:hover {{ border: 1px solid {acento}; }}
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 18)
        layout.setSpacing(10)

        symbol = QLabel(simbolo)
        symbol.setFixedSize(42, 42)
        symbol.setAlignment(Qt.AlignmentFlag.AlignCenter)
        symbol.setStyleSheet(f"background: {acento}18; color: {acento}; border-radius: 12px; font-size: 21px;")
        layout.addWidget(symbol)

        heading = QLabel(titulo)
        heading.setWordWrap(True)
        heading.setStyleSheet(f"color: {INK}; font: 600 17px 'Segoe UI'; background: transparent;")
        body = QLabel(descripcion)
        body.setWordWrap(True)
        body.setAlignment(Qt.AlignmentFlag.AlignTop)
        body.setStyleSheet(f"color: {MUTED}; font-size: 12px; background: transparent; line-height: 1.4;")
        layout.addWidget(heading)
        layout.addWidget(body, 1)

        button = QPushButton("Abrir herramienta  →")
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setStyleSheet(f"QPushButton {{ text-align: left; background: transparent; color: {acento}; border: 0; padding: 7px 0 0; font-weight: 700; }}")
        button.clicked.connect(lambda: self.activada.emit(self.nombre))
        layout.addWidget(button)


class VentanaPolymatux(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Polymatux — Sócrates de Silicio")
        self.setWindowIcon(QIcon(str(ICON_PATH)))
        self.resize(1080, 790)
        self.setMinimumSize(880, 680)
        self.setStyleSheet(f"QWidget {{ font-family: 'Segoe UI'; color: {TEXT}; }}")
        self.hilo = None
        self._crear_interfaz()

    def _crear_interfaz(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        header = QFrame()
        header.setStyleSheet(f"background: {INK};")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(34, 19, 34, 19)
        brand = QHBoxLayout()
        brand.setSpacing(13)
        mark = QLabel()
        mark.setAlignment(Qt.AlignmentFlag.AlignCenter)
        mark.setFixedSize(42, 42)
        mark.setPixmap(QIcon(str(ICON_PATH)).pixmap(42, 42))
        mark.setStyleSheet("background: transparent;")
        brand.addWidget(mark)
        names = QVBoxLayout()
        names.setSpacing(1)
        app_name = QLabel("Polymatux")
        app_name.setStyleSheet("color: #fffdf7; font: 600 20px 'Segoe UI'; background: transparent;")
        tagline = QLabel("SÓCRATES DE SILICIO  ·  EN LOS PLIEGUES DE LA MEMORIA Y EL AZAR")
        tagline.setStyleSheet("color: #bdc8ca; font-size: 9px; letter-spacing: 0.8px; background: transparent;")
        names.addWidget(app_name)
        names.addWidget(tagline)
        brand.addLayout(names)
        header_layout.addLayout(brand)
        header_layout.addStretch()
        self.estado_boveda = QLabel()
        self.estado_boveda.setStyleSheet("color: #d7eee4; background: #2b4a49; border: 1px solid #52706b; border-radius: 14px; padding: 8px 13px; font-size: 11px; font-weight: 600;")
        header_layout.addWidget(self.estado_boveda)
        root.addWidget(header)

        main = QWidget()
        main.setStyleSheet(f"background: {PAPER};")
        content = QVBoxLayout(main)
        content.setContentsMargins(36, 27, 36, 24)
        content.setSpacing(16)

        eyebrow = QLabel("Lo leído permanece, aguardando aquella mónada que lo revele.")
        eyebrow.setStyleSheet(f"color: {TEAL}; font-size: 13px; font-weight: 600;")
        title = QLabel("¿Qué merece ser pensado con más profundidad?")
        title.setWordWrap(True)
        title.setStyleSheet(f"color: {INK}; font: 600 27px 'Segoe UI';")
        content.addWidget(eyebrow)
        content.addWidget(title)

        cards = QGridLayout()
        cards.setSpacing(13)
        self.tarjetas = []
        from registro_funciones import CATALOGO

        diseno = [
            ("Destilar artículo web", "✧", "Artículo web", "Conserva el enlace y convierte el argumento del artículo en una nota para Mnemosfera.", GOLD),
            ("Destilar texto libre", "¶", "Destilar texto", "Pega un fragmento, ensayo, apunte o transcripción; no hace falta una URL.", TEAL),
            ("Transcribir video de YouTube", "▷", "Transcribir video de YouTube", "Recupera las ideas del video y guárdalas en una nota estructurada para Mnemosfera.", INK_SOFT),
            ("Buscar en Mnemosfera (título o palabra clave)", "⌕", "Buscar en Mnemosfera", "Encuentra notas por sus títulos, conceptos, texto y afinidad de ideas; abre cada resultado en la bóveda.", GOLD),
        ]
        for indice, (nombre, simbolo, titulo_tarjeta, descripcion, color) in enumerate(diseno):
            if nombre not in CATALOGO:
                continue
            card = TarjetaFuncion(nombre, simbolo, titulo_tarjeta, descripcion, color)
            card.activada.connect(self.ejecutar_funcion)
            self.tarjetas.append(card)
            cards.addWidget(card, indice // 2, indice % 2)
        content.addLayout(cards)

        row = QHBoxLayout()
        section = QLabel("Cuaderno de trabajo")
        section.setStyleSheet(f"color: {INK}; font: 600 17px 'Segoe UI';")
        self.boton_limpiar = QPushButton("Limpiar")
        self.boton_limpiar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.boton_limpiar.setStyleSheet(f"color: {MUTED}; background: transparent; border: 1px solid {LINE}; border-radius: 7px; padding: 7px 13px;")
        self.boton_limpiar.clicked.connect(self.limpiar)
        row.addWidget(section)
        row.addStretch()
        row.addWidget(self.boton_limpiar)
        content.addLayout(row)

        self.salida = QTextBrowser()
        self.salida.setReadOnly(True)
        self.salida.setOpenLinks(False)
        self.salida.anchorClicked.connect(self.abrir_enlace_resultado)
        self.salida.setPlaceholderText("Aquí aparecerán las notas creadas, los resultados de búsqueda y el curso de cada operación. Elige una herramienta para comenzar.")
        self.salida.setStyleSheet(f"QTextBrowser {{ background: {CARD}; border: 1px solid {LINE}; border-radius: 12px; padding: 16px; color: {TEXT}; font-size: 12px; }}")
        content.addWidget(self.salida, 1)

        note = QLabel("Las notas se guardan en la bóveda configurada. Las operaciones de creación usan los servicios indicados en tu configuración local.")
        note.setWordWrap(True)
        note.setStyleSheet(f"color: {MUTED}; font-size: 10px;")
        content.addWidget(note)
        root.addWidget(main, 1)

        self._mostrar_estado_boveda()

    def _mostrar_estado_boveda(self):
        ruta_config = BASE_DIR / "config" / "config.yaml"
        try:
            import yaml
            datos = yaml.safe_load(ruta_config.read_text(encoding="utf-8")) or {}
            ruta = Path(datos.get("rutas", {}).get("boveda_obsidian", ""))
            nombre = ruta.name if ruta.name else str(ruta)
            if ruta.is_dir():
                self.estado_boveda.setText(f"●  Mnemosfera conectada · {nombre}")
            else:
                self.estado_boveda.setText("○  Configura la bóveda en este equipo")
        except Exception:
            self.estado_boveda.setText("○  Configura la bóveda en este equipo")

    def ejecutar_funcion(self, nombre):
        from registro_funciones import CATALOGO
        info = CATALOGO.get(nombre)
        if not info:
            return
        entrada = None
        if info.get("necesita_entrada"):
            dialogo = DialogoEntrada(nombre, info, self)
            if dialogo.exec() != QDialog.DialogCode.Accepted:
                return
            entrada = dialogo.resultado
        self.salida.append(f"<p style='color:{TEAL}; font-weight:700'>✦ {nombre}</p>")
        self.salida.append("<p style='color:#72808a'>En curso…</p>")
        self.hilo = HiloEjecutor(info["funcion"], entrada)
        self.hilo.resultado_listo.connect(self.mostrar_resultado)
        self.hilo.start()

    def mostrar_resultado(self, texto):
        if isinstance(texto, dict) and texto.get("tipo") == "html":
            self.salida.append(texto.get("html", ""))
            return
        cursor = self.salida.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        cursor.insertText(str(texto) + "\n\n")
        self.salida.setTextCursor(cursor)

    def abrir_enlace_resultado(self, url):
        destino = url.toString()
        if destino.startswith("open-note:"):
            ruta = unquote(destino[len("open-note:"):])
            QDesktopServices.openUrl(QUrl.fromLocalFile(ruta))
        else:
            QDesktopServices.openUrl(url)

    def limpiar(self):
        self.salida.clear()


def main():
    if sys.platform == "win32":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Kinetox.Polymatux")
        except (AttributeError, OSError):
            pass
    app = QApplication(sys.argv)
    app.setApplicationName("Polymatux")
    app.setOrganizationName("Kinetox")
    app.setWindowIcon(QIcon(str(ICON_PATH)))
    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI", 10))
    window = VentanaPolymatux()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
