# Notas de Impresión 3D - Bandeja Router (Columna Central)

## Configuración y Laminación (Slicing)

### Orientación en la Cama
Para garantizar la resistencia estructural de la columna central y las repisas de soporte, y eliminar por completo los soportes de impresión:

1. **Mitades de la Bandeja:**
   - Colocar la base plana sobre la cama caliente (plano XY).
   - Los labios frontales y traseros apuntarán hacia arriba (+Z).

2. **Soportes Laterales (Inferior / Superior):**
   - **¡IMPORTANTE!** Colóquelos **tumbados de lado** sobre la cama de impresión (la cara plana de X = 0 descansando en la cama).
   - En esta orientación, las capas de impresión recorren longitudinalmente la columna central y el pie inferior, dándoles una excelente resistencia a esfuerzos mecánicos.
   - Las repisas horizontales continuas y el escalón de la junta traslapada de 5 mm se imprimirán hacia arriba (+Z), eliminando la necesidad de soportes.

### Configuración del Slicer
- **Boquilla:** 0.4 mm.
- **Ancho de línea:** 0.42 mm a 0.45 mm.
- **Altura de capa:** 0.20 mm.
- **Perímetros / Paredes:** Mínimo **3 perímetros** (4 recomendados para los soportes laterales para robustez de los taladros y la junta de acoplamiento).
- **Relleno:** 15% - 20% con patrón **Gyroid**.
- **Soportes:** No son necesarios. Los puentes e inclinaciones están diseñados para ser autoportantes en las orientaciones indicadas.

## Hardware Necesario para el Ensamblaje
- **Unión de Bandeja (Pletina central):**
  - 6 tornillos M3 (cabeza cilíndrica/allen) de 8 mm o 10 mm.
  - 6 tuercas M3 estándar.
- **Unión de Junta Modular Lateral:**
  - 2 tornillos M3 (cabeza cilíndrica/allen) de 10 mm o 12 mm.
  - 2 tuercas M3 estándar.
- **Fijación de la Bandeja a los Soportes:**
  - 4 tornillos M3 de 10 mm o 12 mm.
  - 4 tuercas M3 estándar (se insertan en los bolsillos del soporte).
- **Total estimado:** 12 tornillos M3 y 12 tuercas M3.
