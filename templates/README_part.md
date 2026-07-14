# [Nombre de la Pieza]

## 1. Propósito y Funcionalidad
Describe aquí el uso de la pieza, el problema mecánico que resuelve y con qué otros componentes interactúa.

## 2. Parámetros del Diseño
| Parámetro | Valor por Defecto | Descripción |
| :--- | :--- | :--- |
| `LENGTH` | `50.0 mm` | Longitud total externa de la pieza. |
| `WIDTH` | `30.0 mm` | Anchura total externa de la pieza. |
| `HEIGHT` | `15.0 mm` | Altura total externa de la pieza. |
| `WALL_THICKNESS` | `2.0 mm` | Espesor de pared de la carcasa. |

## 3. Decisiones de Diseño FDM
- **Orientación de Impresión:** ¿Qué cara debe apoyarse sobre la cama caliente? (ej. Cara inferior plana sobre el plano XY).
- **Tratamiento de Voladizos:** ¿Se han evitado los soportes? ¿Cómo? (ej. Chaflán a 45 grados en voladizos superiores).
- **Rigidez Estructural:** ¿Usa nervaduras o espesor grueso?

## 4. Configuración del Laminado (Slicing)
- **Material recomendado:** PLA / PETG / ASA.
- **Altura de capa:** 0.20 mm.
- **Soportes:** No necesarios / Soportes de árbol automáticos (Tree support).
- **Paredes:** Mínimo 4 perímetros (1.6 mm).
- **Relleno:** 15% Gyroid.

## 5. Instrucciones de Ensamblaje e Instalación
Indica si requiere inserciones roscadas (heat-set inserts), pegamento o tornillería (ej. 2x tornillos Allen M3).
