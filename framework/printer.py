"""Perfil de la impresora objetivo, leído de printer.yaml en la raíz del repo.

Este módulo no depende de FreeCAD ni de PyYAML: printer.yaml usa un formato
plano `clave: valor` que se parsea a mano, de forma que funciona tanto en el
Python embebido de FreeCAD (macros/GUI) como en el .venv de validación.

No importar a través de `framework/__init__.py` desde entornos sin FreeCAD:
cargar este fichero directamente (ver scripts/validate_mesh.py).
"""

import os

_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PRINTER_PROFILE_PATH = os.path.join(_REPO_ROOT, "printer.yaml")

# Valores por defecto (BambuLab P1S) si printer.yaml no existe o está incompleto
_DEFAULTS = {
    "printer_name": "BambuLab P1S",
    "technology": "FDM",
    "build_volume_x_mm": 256.0,
    "build_volume_y_mm": 256.0,
    "build_volume_z_mm": 256.0,
    "nozzle_diameter_mm": 0.4,
    "layer_height_mm": 0.2,
}


class PrinterProfile:
    """Parámetros físicos de la impresora usados por validaciones y plantillas."""

    def __init__(self, values):
        self.name = str(values["printer_name"])
        self.technology = str(values["technology"])
        self.build_volume_x_mm = float(values["build_volume_x_mm"])
        self.build_volume_y_mm = float(values["build_volume_y_mm"])
        self.build_volume_z_mm = float(values["build_volume_z_mm"])
        self.nozzle_diameter_mm = float(values["nozzle_diameter_mm"])
        self.layer_height_mm = float(values["layer_height_mm"])

    @property
    def build_volume_mm(self):
        """Volumen de impresión como tupla (x, y, z) en mm."""
        return (self.build_volume_x_mm, self.build_volume_y_mm, self.build_volume_z_mm)

    @property
    def min_build_dimension_mm(self):
        """Lado más restrictivo del volumen de impresión, en mm."""
        return min(self.build_volume_mm)

    def fits(self, dim_x_mm, dim_y_mm, dim_z_mm):
        """True si un bounding box (x, y, z) en mm cabe en el volumen de impresión."""
        return (
            dim_x_mm <= self.build_volume_x_mm
            and dim_y_mm <= self.build_volume_y_mm
            and dim_z_mm <= self.build_volume_z_mm
        )

    def __repr__(self):
        x, y, z = self.build_volume_mm
        return f"PrinterProfile({self.name!r}, {x:g}x{y:g}x{z:g} mm)"


def _parse_flat_yaml(path):
    """Parsea un YAML plano de pares `clave: valor` (sin anidamiento)."""
    values = {}
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.split("#", 1)[0].strip()
            if not line or ":" not in line:
                continue
            key, _, raw = line.partition(":")
            values[key.strip()] = raw.strip().strip("'\"")
    return values


_cached_profile = None


def get_printer(profile_path=PRINTER_PROFILE_PATH):
    """Devuelve el PrinterProfile del repo (cacheado tras la primera lectura)."""
    global _cached_profile
    if _cached_profile is not None and profile_path == PRINTER_PROFILE_PATH:
        return _cached_profile

    values = dict(_DEFAULTS)
    if os.path.exists(profile_path):
        values.update(_parse_flat_yaml(profile_path))

    profile = PrinterProfile(values)
    if profile_path == PRINTER_PROFILE_PATH:
        _cached_profile = profile
    return profile
