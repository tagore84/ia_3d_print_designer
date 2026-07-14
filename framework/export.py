"""Utilidades comunes de publicación y exportación de piezas.

Centraliza el boilerplate que antes se repetía en cada macro de `parts/`:
resolución de rutas de salida, gestión del documento de FreeCAD, validación
de sólidos y exportación a STEP/STL.

La raíz del repositorio se deriva de la ubicación de este módulo, por lo que
las macros no necesitan trucos con `__file__` ni rutas hardcodeadas.
"""

import os
import FreeCAD as App
import Part
import Mesh

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def get_part_dir(part_name):
    """Retorna la ruta al directorio de la pieza: <repo>/parts/<part_name>."""
    return os.path.join(REPO_ROOT, "parts", part_name)


def get_output_dir(part_name):
    """Retorna (creándolo si hace falta) el directorio de salida de la pieza."""
    output_dir = os.path.join(get_part_dir(part_name), "output")
    os.makedirs(output_dir, exist_ok=True)
    return output_dir


def get_or_create_document(doc_name):
    """Retorna el documento activo de FreeCAD o crea uno nuevo."""
    doc = App.activeDocument()
    if not doc:
        doc = App.newDocument(doc_name)
    return doc


def remove_existing_objects(doc, names):
    """Elimina del documento los objetos con los nombres dados, si existen."""
    for name in names:
        existing = doc.getObject(name)
        if existing:
            doc.removeObject(existing.Name)


def export_shape(shape, name, output_dir, export_step=True, export_stl=True, doc=None):
    """Exporta una forma suelta a STEP/STL usando un objeto temporal del documento."""
    os.makedirs(output_dir, exist_ok=True)
    if doc is None:
        doc = get_or_create_document(name)

    temp_feat = doc.addObject("Part::Feature", f"__export_{name}")
    temp_feat.Shape = shape
    doc.recompute()
    try:
        if export_step:
            step_path = os.path.join(output_dir, f"{name}.step")
            print(f"Exportando STEP a: {step_path}")
            Part.export([temp_feat], step_path)
        if export_stl:
            stl_path = os.path.join(output_dir, f"{name}.stl")
            print(f"Exportando STL a: {stl_path}")
            Mesh.export([temp_feat], stl_path)
    finally:
        doc.removeObject(temp_feat.Name)
        doc.recompute()


def publish_part(part_name, shapes, offsets=None, output_dir=None,
                 export_step=True, export_stl=True, save_fcstd=False):
    """Publica una pieza completa: documento, validación y exportación.

    Args:
        part_name (str): Nombre de la pieza (define parts/<part_name>/output/).
        shapes (Part.Shape | dict): Forma única, o dict {nombre: forma}. Cada
            entrada se convierte en un Part::Feature y se exporta con su nombre.
        offsets (dict, optional): {nombre: App.Vector} de colocación visual en el
            árbol del documento. Los archivos se exportan SIEMPRE en las
            coordenadas de construcción, sin aplicar el offset.
        output_dir (str, optional): Directorio de salida alternativo.
        export_step / export_stl (bool): Formatos a exportar.
        save_fcstd (bool): Guardar también el documento como .FCStd.

    Returns:
        dict: {nombre: Part::Feature} con los objetos creados en el documento.
    """
    if not isinstance(shapes, dict):
        shapes = {part_name: shapes}

    for name, shape in shapes.items():
        if not shape.isValid():
            raise ValueError(f"La forma '{name}' no es un sólido 3D válido.")

    doc = get_or_create_document(part_name)
    remove_existing_objects(doc, shapes.keys())

    features = {}
    for name, shape in shapes.items():
        feat = doc.addObject("Part::Feature", name)
        feat.Shape = shape
        if offsets and name in offsets:
            feat.Placement.Base = offsets[name]
        features[name] = feat
    doc.recompute()

    if output_dir is None:
        output_dir = get_output_dir(part_name)
    else:
        os.makedirs(output_dir, exist_ok=True)

    for name, feat in features.items():
        # Exportar en coordenadas de construcción: el offset es solo visual
        original_placement = feat.Placement
        feat.Placement = App.Placement()
        doc.recompute()
        try:
            if export_step:
                step_path = os.path.join(output_dir, f"{name}.step")
                print(f"Exportando STEP a: {step_path}")
                Part.export([feat], step_path)
            if export_stl:
                stl_path = os.path.join(output_dir, f"{name}.stl")
                print(f"Exportando STL a: {stl_path}")
                Mesh.export([feat], stl_path)
        finally:
            feat.Placement = original_placement
    doc.recompute()

    if save_fcstd:
        fcstd_path = os.path.join(output_dir, f"{part_name}.FCStd")
        print(f"Guardando documento FreeCAD a: {fcstd_path}")
        doc.saveAs(fcstd_path)

    return features
