# Caja Paramétrica 50x40

## 1. Propósito y Funcionalidad
Esta pieza es una caja rectangular de almacenamiento simple con esquinas redondeadas y un chaflán en la base para evitar el "pie de elefante". Se puede utilizar como contenedor genérico de componentes, soporte para proyectos electrónicos pequeños o caja organizadora.

## 2. Parámetros del Diseño
| Parámetro | Valor por Defecto | Descripción |
| :--- | :--- | :--- |
| `LENGTH` | `50.0 mm` | Longitud total externa de la caja. |
| `WIDTH` | `40.0 mm` | Anchura total externa de la caja. |
| `HEIGHT` | `25.0 mm` | Altura total externa de la caja. |
| `WALL_THICKNESS` | `2.0 mm` | Espesor de las paredes laterales y del suelo. |
| `CORNER_RADIUS` | `3.0 mm` | Radio de redondeo en las esquinas verticales exteriores. |
| `BOTTOM_CHAMFER` | `0.5 mm` | Chaflán anti-pie de elefante en la base exterior de la caja. |

## 3. Decisiones de Diseño FDM
- **Orientación de Impresión:** Se imprime con la base plana sobre la cama caliente (plano XY). Esto elimina la necesidad de soportes.
- **Tratamiento de Voladizos:** La parte superior está abierta, por lo que no hay puentes ni voladizos que requieran soportes.
- **Rigidez Estructural:** Un espesor de pared de 2.0 mm es ideal para FDM, permitiendo exactamente 5 pasadas con una boquilla de 0.4 mm (ancho de línea típico de 0.4 mm a 0.45 mm), lo que produce paredes completamente sólidas y robustas sin huecos intermedios.
- **Radio de Esquina:** Un radio exterior de 3.0 mm previene que las esquinas se despeguen (warping) de la base de impresión al distribuir mejor las tensiones térmicas y permite al cabezal de impresión mantener una velocidad más constante.

## 4. Configuración del Laminado (Slicing)
- **Material recomendado:** PLA, PETG o ASA/ABS según el entorno de uso.
- **Altura de capa:** 0.20 mm.
- **Soportes:** No son necesarios.
- **Paredes:** Mínimo 4 o 5 perímetros (para que las paredes de 2.0 mm sean completamente sólidas).
- **Relleno:** 15% - 20% Gyroid (solo aplicará para la base de la caja si hay volumen suficiente).

## 5. Instrucciones de Ensamblaje e Instalación
Esta pieza es autónoma y no requiere elementos adicionales de ensamblaje.
