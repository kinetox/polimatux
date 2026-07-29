"""
Polymatux — Sócrates de Silicio
Interfaz moderna tipo ChatGPT/Claude
"""

import sys
import io
import contextlib
import time
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLineEdit,
    QListWidget, QTextEdit, QPushButton, QLabel, QDialog, QFrame,
    QListWidgetItem, QScrollArea, QSplitter, QSizePolicy,
    QSystemTrayIcon, QMenu
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QRect, QSize, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QFont, QIcon, QColor, QPalette, QPainter, QLinearGradient, QBrush, QAction, QPixmap

sys.path.append("funciones")

# ─── Paleta moderna ───────────────────────────────────────────────────────────
BLANCO = "#ffffff"
FONDO = "#f0f2f5"
FONDO_PANEL = "#ffffff"
BORDE = "#e4e6ea"
TEXTO = "#1a1a2e"
TEXTO_SECUNDARIO = "#6b7280"
TEXTO_MUTED = "#9ca3af"
ACENTO = "#7c3aed"
ACENTO_HOVER = "#6d28d9"
ACENTO_CLARO = "#ede9fe"
EXITO = "#10b981"
ERROR = "#ef4444"
ADVERTENCIA = "#f59e0b"
AZUL = "#3b82f6"
ROSA = "#ec4899"
CIAN = "#06b6d4"

COLORES_CATEGORIA = {
    "Texto": EXITO,
    "Busqueda": AZUL,
    "Voz": ACENTO,
    "Multimedia": ADVERTENCIA,
    "Sistema": ROSA,
    "Analisis": CIAN,
}

ICONOS_CATEGORIA = {
    "Texto": "✍",
    "Busqueda": "🔍",
    "Voz": "🎧",
    "Multimedia": "🖼",
    "Sistema": "⚙",
    "Analisis": "🧠",
}


# ─── Estilo global ────────────────────────────────────────────────────────────
ESTILO_GLOBAL = f"""
QWidget {{
    font-family: 'Segoe UI', 'SF Pro Display', -apple-system, sans-serif;
    color: {TEXTO};
}}
QListWidget {{
    background-color: {FONDO_PANEL};
    border: 1px solid {BORDE};
    border-radius: 12px;
    padding: 4px;
    outline: none;
}}
QListWidget::item {{
    border-radius: 8px;
    margin: 2px 4px;
    padding: 0px;
}}
QListWidget::item:selected {{
    background-color: {ACENTO_CLARO};
}}
QListWidget::item:hover:!selected {{
    background-color: #f8f9fb;
}}
QScrollBar:vertical {{
    background: transparent;
    width: 6px;
    border-radius: 3px;
}}
QScrollBar::handle:vertical {{
    background: #d1d5db;
    border-radius: 3px;
    min-height: 30px;
}}
QScrollBar::handle:vertical:hover {{
    background: #9ca3af;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}
QTextEdit {{
    background-color: {FONDO_PANEL};
    color: {TEXTO};
    border: 1px solid {BORDE};
    border-radius: 12px;
    padding: 16px;
    font-size: 13px;
    selection-background-color: {ACENTO_CLARO};
    selection-color: {ACENTO};
}}
QTextEdit:focus {{
    border: 1px solid {ACENTO};
}}
QLineEdit {{
    background-color: {FONDO};
    color: {TEXTO};
    border: 1px solid {BORDE};
    border-radius: 10px;
    padding: 10px 16px;
    font-size: 13px;
    selection-background-color: {ACENTO_CLARO};
    selection-color: {ACENTO};
}}
QLineEdit:focus {{
    border: 1px solid {ACENTO};
    background-color: {FONDO_PANEL};
}}
QPushButton {{
    font-weight: 600;
    border-radius: 8px;
    padding: 8px 20px;
    font-size: 12px;
}}
"""


# ─── Diálogo de entrada moderno ──────────────────────────────────────────────

class DialogoEntrada(QDialog):
    def __init__(self, titulo, etiqueta, descripcion="", parent=None):
        super().__init__(parent)
        self.setWindowTitle(titulo)
        self.resize(560, 380)
        self.setMinimumSize(480, 320)
        self.texto_resultado = None

        self.setStyleSheet(f"""
            QDialog {{
                background-color: {FONDO_PANEL};
                border-radius: 16px;
            }}
        """)

        layout = QVBoxLayout()
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        # Header
        header = QFrame()
        header.setStyleSheet("background: transparent;")
        h_layout = QVBoxLayout(header)
        h_layout.setContentsMargins(0, 0, 0, 0)
        h_layout.setSpacing(4)

        titulo_label = QLabel(titulo)
        titulo_label.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        titulo_label.setStyleSheet(f"color: {TEXTO}; background: transparent;")

        if descripcion:
            desc_label = QLabel(descripcion)
            desc_label.setFont(QFont("Segoe UI", 10))
            desc_label.setWordWrap(True)
            desc_label.setStyleSheet(f"color: {TEXTO_SECUNDARIO}; background: transparent;")
            h_layout.addWidget(titulo_label)
            h_layout.addWidget(desc_label)
        else:
            h_layout.addWidget(titulo_label)

        layout.addWidget(header)

        # Input
        etiqueta_label = QLabel(etiqueta)
        etiqueta_label.setFont(QFont("Segoe UI", 10))
        etiqueta_label.setWordWrap(True)
        etiqueta_label.setStyleSheet(f"color: {TEXTO_SECUNDARIO};")

        self.campo_texto = QTextEdit()
        self.campo_texto.setFont(QFont("Segoe UI", 12))
        self.campo_texto.setPlaceholderText("Escribe aquí...")
        self.campo_texto.setMinimumHeight(100)
        self.campo_texto.setStyleSheet(f"""
            QTextEdit {{
                background-color: {FONDO};
                color: {TEXTO};
                border: 1px solid {BORDE};
                border-radius: 10px;
                padding: 12px;
                font-size: 13px;
                selection-background-color: {ACENTO_CLARO};
                selection-color: {ACENTO};
            }}
            QTextEdit:focus {{
                border: 1px solid {ACENTO};
                background-color: {FONDO_PANEL};
            }}
        """)

        # Botones
        fila_botones = QHBoxLayout()
        fila_botones.setSpacing(10)

        # Botón Pegar
        boton_pegar = QPushButton("📋 Pegar")
        boton_pegar.setCursor(Qt.CursorShape.PointingHandCursor)
        boton_pegar.setFixedHeight(40)
        boton_pegar.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {TEXTO_SECUNDARIO};
                border: 1px solid {BORDE};
                border-radius: 8px;
                padding: 0 18px;
                font-size: 12px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                color: {AZUL};
                border-color: {AZUL}40;
                background-color: #eff6ff;
            }}
        """)
        boton_pegar.clicked.connect(self.pegar_texto)

        # Botón Micrófono (entrada por voz)
        boton_voz = QPushButton("🎤 Voz")
        boton_voz.setCursor(Qt.CursorShape.PointingHandCursor)
        boton_voz.setFixedHeight(40)
        boton_voz.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {TEXTO_SECUNDARIO};
                border: 1px solid {BORDE};
                border-radius: 8px;
                padding: 0 18px;
                font-size: 12px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                color: {ACENTO};
                border-color: {ACENTO}40;
                background-color: {ACENTO_CLARO};
            }}
        """)
        boton_voz.clicked.connect(self.dictar_por_voz)

        boton_cancelar = QPushButton("Cancelar")
        boton_cancelar.setCursor(Qt.CursorShape.PointingHandCursor)
        boton_cancelar.setFixedHeight(40)
        boton_cancelar.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {TEXTO_SECUNDARIO};
                border: 1px solid {BORDE};
                border-radius: 8px;
                padding: 0 24px;
                font-size: 12px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                color: {ERROR};
                border-color: {ERROR};
                background-color: #fef2f2;
            }}
        """)
        boton_cancelar.clicked.connect(self.reject)

        boton_aceptar = QPushButton("Ejecutar")
        boton_aceptar.setCursor(Qt.CursorShape.PointingHandCursor)
        boton_aceptar.setFixedHeight(40)
        boton_aceptar.setStyleSheet(f"""
            QPushButton {{
                background-color: {ACENTO};
                color: white;
                border: none;
                border-radius: 8px;
                padding: 0 28px;
                font-size: 12px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: {ACENTO_HOVER};
            }}
        """)
        boton_aceptar.clicked.connect(self.aceptar)

        fila_botones.addWidget(boton_pegar)
        fila_botones.addWidget(boton_voz)
        fila_botones.addStretch()
        fila_botones.addWidget(boton_cancelar)
        fila_botones.addWidget(boton_aceptar)

        layout.addWidget(etiqueta_label)
        layout.addWidget(self.campo_texto, stretch=1)
        layout.addLayout(fila_botones)

        self.setLayout(layout)

    def aceptar(self):
        texto = self.campo_texto.toPlainText().strip()
        # Detectar texto residual del dictado por voz
        if "grabando" in texto.lower() or ("habla" in texto.lower() and "texto aparecerá" in texto.lower()):
            self.campo_texto.clear()
            self.campo_texto.setPlaceholderText("El dictado no se completó. Escribe el texto manualmente.")
            return  # No cerrar el diálogo
        self.texto_resultado = texto
        self.accept()

    def pegar_texto(self):
        """Pega el contenido del portapapeles en el campo de texto"""
        import pyperclip
        try:
            texto = pyperclip.paste()
            if texto:
                self.campo_texto.insertPlainText(texto)
        except:
            pass

    def dictar_por_voz(self):
        """Abre dictado por voz en terminal separada"""
        import subprocess, os, sys as _sys, tempfile, json
        from PyQt6.QtCore import QTimer

        # Limpiar archivos de resultado/error anteriores
        temp_dir = tempfile.gettempdir()
        ruta_json = os.path.join(temp_dir, "polymatux_dictado_resultado.json")
        ruta_error = os.path.join(temp_dir, "polymatux_dictado_error.json")
        for f in [ruta_json, ruta_error]:
            if os.path.exists(f):
                os.remove(f)

        self._inicio_dictado = time.time()
        self._ruta_json = ruta_json
        self._ruta_error = ruta_error

        # Ejecutar _dictado_runner.py en terminal separada
        ruta_dictado = os.path.join(os.path.dirname(__file__) or ".", "_dictado_runner.py")
        if not os.path.exists(ruta_dictado):
            ruta_dictado = os.path.join(os.getcwd(), "_dictado_runner.py")
        
        # Usar subprocess con shell=True (funcionó en pruebas)
        cmd = f'start "Dictado Polymatux" "{_sys.executable}" "{ruta_dictado}"'
        subprocess.Popen(cmd, shell=True)

        self.campo_texto.clear()
        self.campo_texto.setPlaceholderText("🎤 Abriendo dictado por voz...")
        self.campo_texto.setStyleSheet(f"""
            QTextEdit {{
                background-color: {FONDO};
                color: {ADVERTENCIA};
                border: 2px solid {ADVERTENCIA};
                border-radius: 10px;
                padding: 12px;
                font-size: 13px;
                font-weight: bold;
            }}
        """)

        # Timer que revisa cada 1s si ya está el resultado
        self.timer_dictado = QTimer()
        self.timer_dictado.timeout.connect(self._revisar_dictado)
        self.timer_dictado.start(1000)

    def _revisar_dictado(self):
        """Revisa si ya terminó el dictado, pega el resultado y auto-ejecuta"""
        import json, os
        import time as _time

        # Timeout de 120 segundos
        if hasattr(self, '_inicio_dictado') and _time.time() - self._inicio_dictado > 120:
            self.campo_texto.setStyleSheet(f"""
                QTextEdit {{
                    background-color: {FONDO};
                    color: {ERROR};
                    border: 2px solid {ERROR};
                    border-radius: 10px;
                    padding: 12px;
                    font-size: 13px;
                    font-weight: bold;
                }}
            """)
            self.campo_texto.clear()
            self.campo_texto.setPlaceholderText("❌ Tiempo de espera agotado (2 min).")
            if hasattr(self, 'timer_dictado'):
                self.timer_dictado.stop()
            return

        ruta_json = getattr(self, '_ruta_json', None)
        ruta_error = getattr(self, '_ruta_error', None)
        if not ruta_json or not ruta_error:
            return

        # Revisar si hay error
        if os.path.exists(ruta_error):
            try:
                with open(ruta_error, "r", encoding="utf-8") as f:
                    datos_error = json.load(f)
                msg = datos_error.get("error", "Error desconocido")
                self.campo_texto.setStyleSheet(f"""
                    QTextEdit {{
                        background-color: {FONDO};
                        color: {ERROR};
                        border: 2px solid {ERROR};
                        border-radius: 10px;
                        padding: 12px;
                        font-size: 13px;
                        font-weight: bold;
                    }}
                """)
                self.campo_texto.clear()
                self.campo_texto.setPlaceholderText(f"❌ {msg[:100]}...")
                os.remove(ruta_error)
                if hasattr(self, 'timer_dictado'):
                    self.timer_dictado.stop()
            except:
                pass
            return

        # Revisar si hay resultado
        if not os.path.exists(ruta_json):
            return
        try:
            with open(ruta_json, "r", encoding="utf-8") as f:
                datos = json.load(f)
            texto = datos.get("texto", "")
            if texto:
                self.campo_texto.setStyleSheet(f"""
                    QTextEdit {{
                        background-color: {FONDO};
                        color: {EXITO};
                        border: 2px solid {EXITO};
                        border-radius: 10px;
                        padding: 12px;
                        font-size: 13px;
                        font-weight: bold;
                    }}
                """)
                self.campo_texto.clear()
                self.campo_texto.setPlaceholderText(f"✅ Dictado: \"{texto}\"")
                self.campo_texto.insertPlainText(texto)
                self.texto_resultado = texto
                self.accept()
            os.remove(ruta_json)
            if hasattr(self, 'timer_dictado'):
                self.timer_dictado.stop()
        except:
            pass

    @staticmethod
    def pedir_texto(titulo, etiqueta, descripcion="", parent=None):
        dialogo = DialogoEntrada(titulo, etiqueta, descripcion, parent)
        resultado = dialogo.exec()
        if resultado == QDialog.DialogCode.Accepted and dialogo.texto_resultado:
            return dialogo.texto_resultado
        return None


# ─── Hilo ejecutor ────────────────────────────────────────────────────────────

class HiloEjecutor(QThread):
    resultado_listo = pyqtSignal(str)

    def __init__(self, funcion_a_ejecutar, argumento=None):
        super().__init__()
        self.funcion_a_ejecutar = funcion_a_ejecutar
        self.argumento = argumento

    def run(self):
        import sys as _sys
        if "funciones" not in _sys.path and "funciones" not in str(_sys.path):
            _sys.path.append("funciones")

        salida_capturada = io.StringIO()
        try:
            with contextlib.redirect_stdout(salida_capturada):
                if self.argumento is not None:
                    resultado = self.funcion_a_ejecutar(self.argumento)
                else:
                    resultado = self.funcion_a_ejecutar()
            texto_salida = salida_capturada.getvalue()
            if resultado:
                if texto_salida:
                    texto_salida += "\n" + str(resultado)
                else:
                    texto_salida = str(resultado)
            if not texto_salida.strip():
                texto_salida = "Operación completada."
            self.resultado_listo.emit(texto_salida)
        except Exception as e:
            import traceback
            error_detallado = traceback.format_exc()
            self.resultado_listo.emit(f"Error: {e}\n\n{error_detallado}")


# ─── Widget de item de lista moderno ──────────────────────────────────────────

class ItemFuncionWidget(QFrame):
    def __init__(self, nombre, descripcion, categoria, parent=None):
        super().__init__(parent)
        self.nombre = nombre
        self.descripcion = descripcion
        self.categoria = categoria
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(f"""
            ItemFuncionWidget {{
                background-color: transparent;
                border-radius: 8px;
            }}
            ItemFuncionWidget:hover {{
                background-color: #f8f9fb;
            }}
        """)

        layout = QVBoxLayout()
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(3)

        # Fila superior: nombre + badge
        fila_superior = QHBoxLayout()
        fila_superior.setSpacing(8)

        nombre_label = QLabel(self.nombre)
        nombre_label.setFont(QFont("Segoe UI", 12, QFont.Weight.DemiBold))
        nombre_label.setStyleSheet(f"color: {TEXTO}; background: transparent;")

        color_cat = COLORES_CATEGORIA.get(self.categoria, TEXTO_SECUNDARIO)
        badge = QLabel(self.categoria)
        badge.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        badge.setStyleSheet(f"""
            color: {color_cat};
            background-color: {color_cat}15;
            border-radius: 4px;
            padding: 2px 8px;
            font-size: 9px;
            letter-spacing: 0.5px;
        """)

        fila_superior.addWidget(nombre_label)
        fila_superior.addWidget(badge)
        fila_superior.addStretch()

        desc_label = QLabel(self.descripcion)
        desc_label.setFont(QFont("Segoe UI", 10))
        desc_label.setWordWrap(True)
        desc_label.setStyleSheet(f"color: {TEXTO_SECUNDARIO}; background: transparent;")

        layout.addLayout(fila_superior)
        layout.addWidget(desc_label)
        self.setLayout(layout)


# ─── Ventana principal ────────────────────────────────────────────────────────

class VentanaPolymatux(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Polymatux — Sócrates de Silicio")
        self.setWindowIcon(QIcon("polymatux.ico"))
        self.resize(1200, 800)
        self.setMinimumSize(900, 600)
        self.setStyleSheet(f"QWidget {{ background-color: {FONDO}; }}")
        self.iniciar_interfaz()

    def iniciar_interfaz(self):
        layout_principal = QVBoxLayout()
        layout_principal.setContentsMargins(0, 0, 0, 0)
        layout_principal.setSpacing(0)

        # ─── HEADER MODERNO ───────────────────────────────────────────────────
        header = QFrame()
        header.setFixedHeight(64)
        header.setStyleSheet(f"""
            QFrame {{
                background-color: {FONDO_PANEL};
                border-bottom: 1px solid {BORDE};
            }}
        """)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(24, 0, 24, 0)

        # Logo y nombre
        logo_container = QHBoxLayout()
        logo_container.setSpacing(12)

        # Emblema decorativo (con fondo blanco para que resalte)
        emblema_label = QLabel()
        emblema_pixmap = QPixmap("polymatux_emblema_bg.png")
        if not emblema_pixmap.isNull():
            emblema_pixmap = emblema_pixmap.scaled(44, 44, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            emblema_label.setPixmap(emblema_pixmap)
        else:
            emblema_label.setText("◈")
            emblema_label.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
            emblema_label.setStyleSheet(f"color: {ACENTO}; background: transparent;")
        emblema_label.setFixedSize(44, 44)
        emblema_label.setStyleSheet("background: transparent;")

        titulo_col = QVBoxLayout()
        titulo_col.setSpacing(0)

        titulo_app = QLabel("Polymatux")
        titulo_app.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        titulo_app.setStyleSheet(f"color: {TEXTO}; background: transparent;")

        subtitulo_app = QLabel("Sócrates de Silicio")
        subtitulo_app.setFont(QFont("Segoe UI", 9))
        subtitulo_app.setStyleSheet(f"color: {TEXTO_SECUNDARIO}; background: transparent;")

        titulo_col.addWidget(titulo_app)
        titulo_col.addWidget(subtitulo_app)

        logo_container.addWidget(emblema_label)
        logo_container.addLayout(titulo_col)
        header_layout.addLayout(logo_container)
        header_layout.addStretch()

        # Badges
        from registro_funciones import CATALOGO
        count = len(CATALOGO)

        badge_modulos = QLabel(f"{count} módulos")
        badge_modulos.setFont(QFont("Segoe UI", 9, QFont.Weight.Medium))
        badge_modulos.setStyleSheet(f"""
            color: {TEXTO_SECUNDARIO};
            background-color: {FONDO};
            border-radius: 16px;
            padding: 6px 14px;
            font-size: 11px;
        """)

        badge_online = QLabel("●  Online")
        badge_online.setFont(QFont("Segoe UI", 9, QFont.Weight.Medium))
        badge_online.setStyleSheet(f"""
            color: {EXITO};
            background-color: {EXITO}10;
            border-radius: 16px;
            padding: 6px 14px;
            font-size: 11px;
        """)

        header_layout.addWidget(badge_modulos)
        header_layout.addSpacing(8)
        header_layout.addWidget(badge_online)
        layout_principal.addWidget(header)

        # ─── CUERPO ───────────────────────────────────────────────────────────
        cuerpo = QHBoxLayout()
        cuerpo.setContentsMargins(20, 16, 20, 16)
        cuerpo.setSpacing(16)

        # ─── PANEL IZQUIERDO (sidebar) ────────────────────────────────────────
        panel_izq = QVBoxLayout()
        panel_izq.setSpacing(10)
        panel_izq.setContentsMargins(0, 0, 0, 0)

        # Buscador
        search_container = QFrame()
        search_container.setFixedHeight(44)
        search_container.setStyleSheet(f"""
            QFrame {{
                background-color: {FONDO};
                border: 1px solid {BORDE};
                border-radius: 10px;
            }}
            QFrame:focus-within {{
                border: 1px solid {ACENTO};
                background-color: {FONDO_PANEL};
            }}
        """)
        search_layout = QHBoxLayout(search_container)
        search_layout.setContentsMargins(12, 0, 12, 0)
        search_layout.setSpacing(8)

        icono_search = QLabel("⌕")
        icono_search.setFont(QFont("Segoe UI", 16))
        icono_search.setStyleSheet(f"color: {TEXTO_MUTED}; background: transparent;")

        self.campo_busqueda = QLineEdit()
        self.campo_busqueda.setPlaceholderText("Buscar función...")
        self.campo_busqueda.setStyleSheet(f"""
            QLineEdit {{
                background-color: transparent;
                color: {TEXTO};
                border: none;
                font-size: 13px;
            }}
            QLineEdit:focus {{ outline: none; }}
        """)
        self.campo_busqueda.textChanged.connect(self.filtrar_lista)

        search_layout.addWidget(icono_search)
        search_layout.addWidget(self.campo_busqueda)

        # Lista de funciones
        self.lista_funciones = QListWidget()
        self.lista_funciones.setMinimumWidth(340)
        self.lista_funciones.setMaximumWidth(420)
        self.lista_funciones.setFont(QFont("Segoe UI", 11))
        self.lista_funciones.setStyleSheet(f"""
            QListWidget {{
                background-color: {FONDO_PANEL};
                border: 1px solid {BORDE};
                border-radius: 12px;
                padding: 4px;
                outline: none;
            }}
            QListWidget::item {{
                border-radius: 8px;
                margin: 2px 4px;
                padding: 0px;
            }}
            QListWidget::item:selected {{
                background-color: {ACENTO_CLARO};
            }}
            QListWidget::item:hover:!selected {{
                background-color: #f8f9fb;
            }}
            QScrollBar:vertical {{
                background: transparent;
                width: 6px;
                border-radius: 3px;
            }}
            QScrollBar::handle:vertical {{
                background: #d1d5db;
                border-radius: 3px;
                min-height: 30px;
            }}
            QScrollBar::handle:vertical:hover {{
                background: #9ca3af;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
        """)
        self.lista_funciones.itemClicked.connect(self.al_seleccionar_funcion)
        self.lista_funciones.currentItemChanged.connect(self.al_cambiar_seleccion)

        panel_izq.addWidget(search_container)
        panel_izq.addWidget(self.lista_funciones, stretch=1)

        # ─── PANEL DERECHO ────────────────────────────────────────────────────
        panel_der = QVBoxLayout()
        panel_der.setSpacing(12)
        panel_der.setContentsMargins(0, 0, 0, 0)

        # Panel de información
        self.info_panel = QFrame()
        self.info_panel.setMinimumHeight(100)
        self.info_panel.setMaximumHeight(140)
        self.info_panel.setStyleSheet(f"""
            QFrame {{
                background-color: {FONDO_PANEL};
                border: 1px solid {BORDE};
                border-radius: 12px;
            }}
        """)
        info_layout = QVBoxLayout(self.info_panel)
        info_layout.setContentsMargins(20, 14, 20, 14)
        info_layout.setSpacing(6)

        info_header = QHBoxLayout()
        info_header.setSpacing(8)

        self.info_titulo = QLabel("Selecciona una función")
        self.info_titulo.setFont(QFont("Segoe UI", 14, QFont.Weight.DemiBold))
        self.info_titulo.setStyleSheet(f"color: {TEXTO}; background: transparent;")

        self.info_badge = QLabel("")
        self.info_badge.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        self.info_badge.setStyleSheet("background: transparent;")

        info_header.addWidget(self.info_titulo)
        info_header.addWidget(self.info_badge)
        info_header.addStretch()

        self.info_descripcion = QLabel("Explora las herramientas disponibles en el panel izquierdo.")
        self.info_descripcion.setFont(QFont("Segoe UI", 10))
        self.info_descripcion.setWordWrap(True)
        self.info_descripcion.setStyleSheet(f"color: {TEXTO_SECUNDARIO}; background: transparent;")

        info_layout.addLayout(info_header)
        info_layout.addWidget(self.info_descripcion)

        # Consola de resultados
        output_header = QHBoxLayout()
        output_header.setSpacing(8)

        output_titulo = QLabel("Resultados")
        output_titulo.setFont(QFont("Segoe UI", 11, QFont.Weight.DemiBold))
        output_titulo.setStyleSheet(f"color: {TEXTO};")

        self.boton_limpiar = QPushButton("Limpiar")
        self.boton_limpiar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.boton_limpiar.setFixedHeight(32)
        self.boton_limpiar.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {TEXTO_SECUNDARIO};
                border: 1px solid {BORDE};
                border-radius: 6px;
                padding: 0 14px;
                font-size: 11px;
                font-weight: 500;
            }}
            QPushButton:hover {{
                color: {ERROR};
                border-color: {ERROR}40;
                background-color: #fef2f2;
            }}
        """)
        self.boton_limpiar.clicked.connect(self.limpiar_resultados)

        output_header.addWidget(output_titulo)
        output_header.addStretch()
        output_header.addWidget(self.boton_limpiar)

        self.area_resultados = QTextEdit()
        self.area_resultados.setReadOnly(True)
        self.area_resultados.setFont(QFont("Segoe UI", 11))
        self.area_resultados.setPlaceholderText("Los resultados aparecerán aquí...")
        self.area_resultados.setStyleSheet(f"""
            QTextEdit {{
                background-color: {FONDO_PANEL};
                color: {TEXTO};
                border: 1px solid {BORDE};
                border-radius: 12px;
                padding: 20px;
                font-size: 13px;
                line-height: 1.6;
                selection-background-color: {ACENTO_CLARO};
                selection-color: {ACENTO};
            }}
            QTextEdit:focus {{
                border: 1px solid {ACENTO};
            }}
            QScrollBar:vertical {{
                background: transparent;
                width: 6px;
                border-radius: 3px;
            }}
            QScrollBar::handle:vertical {{
                background: #d1d5db;
                border-radius: 3px;
                min-height: 30px;
            }}
            QScrollBar::handle:vertical:hover {{
                background: #9ca3af;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
        """)

        panel_der.addWidget(self.info_panel)
        panel_der.addLayout(output_header)
        panel_der.addWidget(self.area_resultados, stretch=1)

        cuerpo.addLayout(panel_izq, 2)
        cuerpo.addLayout(panel_der, 3)
        layout_principal.addLayout(cuerpo, stretch=1)

        # ─── FOOTER ───────────────────────────────────────────────────────────
        footer = QFrame()
        footer.setFixedHeight(36)
        footer.setStyleSheet(f"""
            QFrame {{
                background-color: {FONDO_PANEL};
                border-top: 1px solid {BORDE};
            }}
        """)
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(24, 0, 24, 0)

        footer_izq = QLabel("Polymatux v3.0")
        footer_izq.setFont(QFont("Segoe UI", 9))
        footer_izq.setStyleSheet(f"color: {TEXTO_MUTED}; background: transparent;")

        footer_der = QLabel("Sócrates de Silicio")
        footer_der.setFont(QFont("Segoe UI", 9))
        footer_der.setStyleSheet(f"color: {TEXTO_MUTED}; background: transparent;")

        footer_layout.addWidget(footer_izq)
        footer_layout.addStretch()
        footer_layout.addWidget(footer_der)
        layout_principal.addWidget(footer)

        self.setLayout(layout_principal)
        self.cargar_funciones()

    def cargar_funciones(self):
        from registro_funciones import CATALOGO, obtener_por_categoria

        self.lista_funciones.clear()
        categorias = obtener_por_categoria()
        orden = ["Texto", "Busqueda", "Voz", "Multimedia", "Sistema", "Analisis"]

        for cat in orden:
            if cat in categorias:
                # Separador de categoría
                item_sep = QListWidgetItem()
                item_sep.setFlags(Qt.ItemFlag.NoItemFlags)
                item_sep.setSizeHint(QRect(0, 0, 0, 32).size())
                self.lista_funciones.addItem(item_sep)

                icono = ICONOS_CATEGORIA.get(cat, "◈")
                color_cat = COLORES_CATEGORIA.get(cat, TEXTO_SECUNDARIO)
                widget_sep = QLabel(f"  {icono}  {cat}")
                widget_sep.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                widget_sep.setStyleSheet(f"""
                    color: {color_cat};
                    letter-spacing: 1px;
                    padding: 6px 12px;
                    border-bottom: 1px solid {color_cat}20;
                    background: transparent;
                """)
                self.lista_funciones.setItemWidget(item_sep, widget_sep)

                # Funciones de la categoría
                for nombre, info in categorias[cat]:
                    item = QListWidgetItem()
                    item.setSizeHint(QRect(0, 0, 0, 72).size())
                    self.lista_funciones.addItem(item)

                    widget = ItemFuncionWidget(nombre, info.get("descripcion", ""), cat)
                    self.lista_funciones.setItemWidget(item, widget)

    def filtrar_lista(self, texto):
        from registro_funciones import CATALOGO, obtener_por_categoria

        self.lista_funciones.clear()
        texto_busqueda = texto.lower()

        if not texto_busqueda:
            self.cargar_funciones()
            return

        categorias = obtener_por_categoria()
        orden = ["Texto", "Busqueda", "Voz", "Multimedia", "Sistema", "Analisis"]

        for cat in orden:
            if cat in categorias:
                filtradas = [
                    (n, i) for n, i in categorias[cat]
                    if texto_busqueda in n.lower() or texto_busqueda in i.get("descripcion", "").lower()
                ]
                if filtradas:
                    item_sep = QListWidgetItem()
                    item_sep.setFlags(Qt.ItemFlag.NoItemFlags)
                    item_sep.setSizeHint(QRect(0, 0, 0, 32).size())
                    self.lista_funciones.addItem(item_sep)

                    icono = ICONOS_CATEGORIA.get(cat, "◈")
                    color_cat = COLORES_CATEGORIA.get(cat, TEXTO_SECUNDARIO)
                    widget_sep = QLabel(f"  {icono}  {cat}")
                    widget_sep.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                    widget_sep.setStyleSheet(f"""
                        color: {color_cat};
                        letter-spacing: 1px;
                        padding: 6px 12px;
                        border-bottom: 1px solid {color_cat}20;
                        background: transparent;
                    """)
                    self.lista_funciones.setItemWidget(item_sep, widget_sep)

                    for nombre, info in filtradas:
                        item = QListWidgetItem()
                        item.setSizeHint(QRect(0, 0, 0, 72).size())
                        self.lista_funciones.addItem(item)
                        widget = ItemFuncionWidget(nombre, info.get("descripcion", ""), cat)
                        self.lista_funciones.setItemWidget(item, widget)

        if self.lista_funciones.count() == 0:
            item = QListWidgetItem()
            item.setFlags(Qt.ItemFlag.NoItemFlags)
            item.setSizeHint(QRect(0, 0, 0, 60).size())
            self.lista_funciones.addItem(item)
            widget_empty = QLabel("  No se encontraron módulos")
            widget_empty.setFont(QFont("Segoe UI", 11))
            widget_empty.setStyleSheet(f"color: {TEXTO_SECUNDARIO}; padding: 20px; background: transparent;")
            self.lista_funciones.setItemWidget(item, widget_empty)

    def al_cambiar_seleccion(self, current, previous):
        if current is None:
            return

        from registro_funciones import CATALOGO

        widget = self.lista_funciones.itemWidget(current)
        if widget is None or not hasattr(widget, 'nombre'):
            return

        nombre = widget.nombre
        info = CATALOGO.get(nombre)
        if not info:
            return

        self.info_titulo.setText(nombre)
        self.info_descripcion.setText(info.get("descripcion", ""))

        color_cat = COLORES_CATEGORIA.get(info.get("categoria", ""), TEXTO_SECUNDARIO)
        self.info_badge.setText(info.get("categoria", "General"))
        self.info_badge.setStyleSheet(f"""
            color: {color_cat};
            background-color: {color_cat}15;
            border-radius: 4px;
            padding: 2px 10px;
            font-size: 9px;
            letter-spacing: 0.5px;
        """)

    def al_seleccionar_funcion(self, item):
        from registro_funciones import CATALOGO

        widget = self.lista_funciones.itemWidget(item)
        if widget is None or not hasattr(widget, 'nombre'):
            return

        nombre = widget.nombre
        info = CATALOGO.get(nombre)
        if not info:
            return

        # Mostrar en consola
        self.area_resultados.append("")
        self.area_resultados.append(f"── {nombre} ──")
        self.area_resultados.append("")

        if info["necesita_entrada"]:
            texto = DialogoEntrada.pedir_texto(
                nombre,
                info.get("etiqueta_entrada", "Ingresa el texto:"),
                info.get("descripcion", ""),
                self
            )
            if not texto:
                self.area_resultados.append("Operación cancelada.")
                return
            self.hilo = HiloEjecutor(info["funcion"], texto)
        else:
            self.hilo = HiloEjecutor(info["funcion"])

        self.area_resultados.append("Procesando...")
        self.hilo.resultado_listo.connect(self.mostrar_resultado)
        self.hilo.start()

    def ejecutar_por_voz(self, nombre_funcion, texto_dictado):
        """Ejecuta una función directamente con el texto del dictado por voz"""
        from registro_funciones import CATALOGO
        info = CATALOGO.get(nombre_funcion)
        if not info:
            return

        self.area_resultados.append("")
        self.area_resultados.append(f"── {nombre_funcion} (por voz) ──")
        self.area_resultados.append("")

        self.hilo = HiloEjecutor(info["funcion"], texto_dictado)
        self.area_resultados.append("Procesando...")
        self.hilo.resultado_listo.connect(self.mostrar_resultado)
        self.hilo.start()

    def mostrar_resultado(self, texto):
        self.area_resultados.append("")
        self.area_resultados.append(texto)
        self.area_resultados.append("")
        self.area_resultados.append("─── ◆ ───")
        self.area_resultados.append("")

        cursor = self.area_resultados.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)
        self.area_resultados.setTextCursor(cursor)

    def limpiar_resultados(self):
        self.area_resultados.clear()

    def closeEvent(self, event):
        """En lugar de cerrar, minimiza a la bandeja del sistema"""
        event.ignore()
        self.hide()
        if hasattr(self, 'tray_icon') and self.tray_icon:
            self.tray_icon.showMessage(
                "Polymatux",
                "Sigo aquí en la bandeja del sistema. Haz clic para abrirme.",
                QSystemTrayIcon.MessageIcon.Information,
                2000
            )


# ─── Entry point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI", 10))

    ventana = VentanaPolymatux()

    if QSystemTrayIcon.isSystemTrayAvailable():
        tray_icon = QSystemTrayIcon(QIcon("polymatux.ico"), app)
        tray_icon.setToolTip("Polymatux — Sócrates de Silicio")

        tray_menu = QMenu()
        mostrar_action = QAction("Mostrar Polymatux")
        mostrar_action.triggered.connect(lambda: (ventana.show(), ventana.raise_(), ventana.activateWindow()))
        tray_menu.addAction(mostrar_action)

        tray_menu.addSeparator()

        salir_action = QAction("Salir")
        salir_action.triggered.connect(app.quit)
        tray_menu.addAction(salir_action)

        tray_icon.setContextMenu(tray_menu)
        tray_icon.activated.connect(
            lambda reason: (
                ventana.show(),
                ventana.raise_(),
                ventana.activateWindow()
            ) if reason == QSystemTrayIcon.ActivationReason.DoubleClick else None
        )
        tray_icon.show()

        ventana.tray_icon = tray_icon

    ventana.show()
    sys.exit(app.exec())
