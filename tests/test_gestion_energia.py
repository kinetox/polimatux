"""
Tests para funciones/gestion_energia.py
Prueba la lógica de planes de energía.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "funciones"))

from funciones.gestion_energia import PLANES, cambiar_plan_energia


class TestPlanesEnergia:
    """Pruebas sobre los planes de energía"""

    def test_planes_definidos(self):
        """Deben existir los 3 planes estándar"""
        assert "ahorro" in PLANES
        assert "equilibrado" in PLANES
        assert "rendimiento" in PLANES

    def test_planes_tienen_guid(self):
        """Cada plan debe tener un GUID válido (formato UUID)"""
        import re
        guid_pattern = re.compile(
            r'^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$',
            re.IGNORECASE
        )
        for nombre, guid in PLANES.items():
            assert guid_pattern.match(guid), f"{nombre} no tiene GUID válido: {guid}"

    def test_guid_ahorro(self):
        """GUID de ahorro debe ser el estándar de Windows"""
        assert PLANES["ahorro"] == "a1841308-3541-4fab-bc81-f71556f20b4a"

    def test_guid_equilibrado(self):
        """GUID de equilibrado debe ser el estándar de Windows"""
        assert PLANES["equilibrado"] == "381b4222-f694-41f0-9685-ff5bb260df2e"

    def test_guid_rendimiento(self):
        """GUID de rendimiento debe ser el estándar de Windows"""
        assert PLANES["rendimiento"] == "8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c"

    def test_plan_invalido(self):
        """Un plan inválido no debe crashear"""
        # No debe lanzar excepción
        cambiar_plan_energia("plan_inexistente")
