#!/usr/bin/env python3
"""Script de validación geométrica para archivos STL mediante trimesh.

Verifica:
1. Consistencia del archivo (si es una malla cerrada / watertight).
2. Dimensiones físicas contra los límites de la impresora configurada en printer.yaml.
3. Volumen no nulo y masa estimada en base al material.
"""

import os
import sys
import argparse
import importlib.util

# Intentar importar dependencias
try:
    import trimesh
    import numpy as np
except ImportError:
    print("Error: Se requieren las librerías 'trimesh' y 'numpy'.")
    print("Por favor, ejecuta este script usando el entorno virtual configurado:")
    print("  .venv/bin/python3 scripts/validate_mesh.py <ruta_al_stl>")
    sys.exit(1)

# Cargar framework/printer.py por ruta directa: importar el paquete framework
# arrastraría FreeCAD (framework/__init__.py), que no existe en este .venv.
_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location(
    "framework_printer", os.path.join(_REPO_ROOT, "framework", "printer.py")
)
_printer_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_printer_module)

# Perfil de la impresora (límites de impresión en mm, definidos en printer.yaml)
PRINTER = _printer_module.get_printer()

# Densidades comunes de materiales (en g/cm³)
MATERIAL_DENSITIES = {
    "PLA": 1.24,
    "PETG": 1.27,
    "ABS": 1.04,
    "ASA": 1.07,
    "TPU": 1.20
}


def validate_stl(file_path, material="PLA"):
    """Carga y valida un archivo STL imprimiendo un reporte de calidad geométrica."""
    if not os.path.exists(file_path):
        print(f"Error: El archivo no existe: {file_path}", file=sys.stderr)
        return False

    print(f"--- Validando malla: {os.path.basename(file_path)} ---")
    
    try:
        # Cargar malla
        mesh = trimesh.load_mesh(file_path)
    except Exception as e:
        print(f"FAIL: No se pudo cargar el archivo STL como malla válida. Error: {e}", file=sys.stderr)
        return False

    # 1. Comprobar si la malla está vacía
    if mesh.is_empty:
        print("FAIL: La malla cargada está vacía.", file=sys.stderr)
        return False

    # 2. Comprobar si es hermética (Watertight / Manifold)
    # Una malla no hermética provoca fallos graves en el laminador
    is_watertight = mesh.is_watertight
    if is_watertight:
        print("PASS: La malla es hermética (manifiold / watertight).")
    else:
        print("WARNING: La malla NO es hermética. Contiene agujeros o aristas no compartidas.", file=sys.stderr)
        print("         Esto puede causar problemas en el laminador (slicer).", file=sys.stderr)

    # 3. Comprobar dimensiones del Bounding Box (caja de límites)
    bounds = mesh.bounds
    dimensions = bounds[1] - bounds[0] # [X, Y, Z]
    dim_x, dim_y, dim_z = dimensions
    
    print(f"Dimensiones de la pieza: X={dim_x:.2f} mm, Y={dim_y:.2f} mm, Z={dim_z:.2f} mm")
    
    fits_printer = PRINTER.fits(dim_x, dim_y, dim_z)
    limit_x, limit_y, limit_z = PRINTER.build_volume_mm

    if fits_printer:
        print(f"PASS: La pieza encaja en el volumen de impresión de la {PRINTER.name} ({limit_x:g}x{limit_y:g}x{limit_z:g} mm).")
    else:
        print(f"FAIL: La pieza EXCEDE el volumen de la impresora.", file=sys.stderr)
        print(f"      Límites impresora ({PRINTER.name}): {limit_x:g}x{limit_y:g}x{limit_z:g} mm", file=sys.stderr)
        print(f"      Dimensiones pieza: {dim_x:.1f}x{dim_y:.1f}x{dim_z:.1f} mm", file=sys.stderr)

    # 4. Volumen y masa
    volume_mm3 = mesh.volume
    if volume_mm3 <= 0:
        print("FAIL: El volumen de la pieza es menor o igual a cero (geometría inválida/caras invertidas).", file=sys.stderr)
        return False
        
    volume_cm3 = volume_mm3 / 1000.0  # 1 cm³ = 1000 mm³
    density = MATERIAL_DENSITIES.get(material.upper(), 1.24)
    estimated_mass = volume_cm3 * density
    
    print(f"Volumen de la pieza: {volume_cm3:.3f} cm³")
    print(f"Masa estimada ({material.upper()} - densidad {density} g/cm³): {estimated_mass:.2f} g")

    # Retornar True si pasa las comprobaciones críticas
    return fits_printer


def main():
    parser = argparse.ArgumentParser(description="Validador de mallas STL para impresión 3D.")
    parser.add_argument("stl_path", help="Ruta al archivo STL a validar")
    parser.add_argument("--material", default="PLA", choices=list(MATERIAL_DENSITIES.keys()),
                        help="Material de impresión para cálculo de peso (por defecto: PLA)")
                        
    args = parser.parse_args()
    
    success = validate_stl(args.stl_path, args.material)
    if not success:
        sys.exit(1)
        
    sys.exit(0)


if __name__ == "__main__":
    main()
