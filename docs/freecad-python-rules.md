# FreeCAD Python Scripting Rules

Para generar piezas mecánicas 3D mediante IA de forma robusta y reproducible, debemos seguir estrictas reglas de programación para FreeCAD.

## 1. Módulo Part vs. PartDesign

- **Regla de oro:** Para scripting puro y automatizado por IA, se prefiere el módulo `Part` sobre `PartDesign`.
- **Por qué:** `PartDesign` se basa en croquis (sketches) y operaciones secuenciales (pad, pocket) aplicadas sobre caras de sólidos existentes. Esto es altamente propenso a fallar debido al **Topological Naming Problem** (problema de nombrado topológico) cuando las dimensiones cambian y los índices internos de caras/aristas se reordenan.
- **Enfoque `Part` (CSG):** Creamos sólidos primitivos (`Part.makeBox`, `Part.makeCylinder`, etc.) y realizamos operaciones de geometría sólida constructiva (fusión, corte, intersección) o transformaciones matriciales directas. Es predecible y no depende de IDs internos de interfaz gráfica.

## 2. Prevención del Topological Naming Problem

Si necesitamos aplicar redondeos (`makeFillet`), chaflanes (`makeChamfer`) o taladrar una cara específica de un objeto compuesto:
- **NUNCA** uses índices fijos para seleccionar caras o aristas (ej. `shape.Faces[4]`). Un simple cambio en los parámetros de entrada puede cambiar qué cara tiene el índice 4.
- **SIEMPRE** selecciona caras o aristas mediante **filtros espaciales**:
  - Seleccionar por orientación de la normal (ej. la cara superior es la que tiene la normal paralela a `(0, 0, 1)`).
  - Seleccionar por coordenadas límites (ej. la cara con el centroide con el valor Z más alto).
  - Seleccionar aristas por longitud o dirección (ej. aristas verticales con dirección paralela a `(0, 0, 1)`).

### Ejemplo de función de filtro para redondear la cara superior:
```python
def get_highest_face(shape):
    highest_face = None
    max_z = -1e9
    for face in shape.Faces:
        center = face.CenterOfMass
        if center.z > max_z:
            max_z = center.z
            highest_face = face
    return highest_face
```

## 3. Estructura Estándar de la Macro

Cada macro generada por la IA debe seguir la estructura definida en `AGENTS.md`:

```python
# 1. Imports
import FreeCAD as App
import Part
import math

# 2. Parameters (Valores editables agrupados al inicio)
LENGTH = 100.0  # mm
WIDTH = 50.0   # mm
HEIGHT = 20.0  # mm

# 3. Helpers (Filtros geométricos y transformaciones)
def find_edges_by_direction(shape, direction_vector):
    # Retorna lista de aristas paralelas al vector
    ...

# 4. Geometry Builders (Crean formas aisladas sin tocar el documento)
def make_base(length, width, height):
    box = Part.makeBox(length, width, height)
    return box

# 5. Validation (Verificación de coherencia física)
def validate_dimensions():
    if LENGTH <= 0 or WIDTH <= 0 or HEIGHT <= 0:
        raise ValueError("Las dimensiones deben ser positivas.")

# 6. Assembly & Document (Une la geometría y la asocia al árbol de FreeCAD)
def main():
    validate_dimensions()
    doc = App.activeDocument()
    if not doc:
        doc = App.newDocument("ParametricPart")
    
    # Crear geometría
    base_shape = make_base(LENGTH, WIDTH, HEIGHT)
    
    # Añadir objeto al documento
    obj = doc.addObject("Part::Feature", "BasePart")
    obj.Shape = base_shape
    
    doc.recompute()
```

## 4. Unidades y Convenciones de Código

- **Unidades:** Todas las medidas geométricas en el código deben interpretarse como **milímetros (mm)** y los ángulos en **grados (degrees)**.
- **Nombres de Variables:** Usa mayúsculas y nombres descriptivos con sufijo de unidad para evitar ambigüedades (ej. `WALL_THICKNESS_MM`, `HOLE_RADIUS_MM`, `ROB_ANGLE_DEG`).
- **Nombres de Objetos:** Nombra cada objeto que se añade al documento para que sea legible en el árbol de FreeCAD (ej. `doc.addObject("Part::Feature", "MainBody")`).

## 5. Exportación Automática

El script debe comprobar si se han definido rutas de exportación y generar tanto el archivo de producción de alta fidelidad (`.step`) como la malla para impresión 3D (`.stl`).
```python
import Mesh

def export_shapes(obj, step_path, stl_path):
    # Exportar a STEP
    if step_path:
        Part.export([obj], step_path)
    # Exportar a STL
    if stl_path:
        Mesh.export([obj], stl_path)
```
