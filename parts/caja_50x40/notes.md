# Notas de Impresión 3D - Caja 50x40

## Configuración y Laminación (Slicing)

### Orientación en la Cama
- Colocar la base exterior plana (plano XY) sobre la cama caliente.
- No se requieren soportes ya que no existen voladizos ni puentes de ningún tipo.

### Espesores y Paredes
- **Espesor de pared de la pieza:** 2.0 mm.
- **Configuración recomendada en el Slicer:**
  - Si usas boquilla de 0.4 mm, el ancho de línea por defecto es de 0.42 mm o 0.45 mm.
  - Con **5 perímetros / paredes**, la sección vertical de la caja será 100% sólida (rellena solo con pasadas de pared concéntricas), aumentando enormemente la resistencia mecánica y la estanqueidad.
  - Si prefieres reducir el tiempo de impresión y material ligeramente, puedes configurar **4 perímetros**, lo que dejará un espacio interno ínfimo de 0.2 mm o 0.3 mm que el slicer rellenará con un patrón gap-fill.

### Evitar el "Pie de Elefante"
- El macro genera automáticamente un **chaflán de 0.5 mm** en la arista inferior exterior.
- Esto ayuda a compensar la expansión de la primera capa cuando se aplica compresión (para mejor adherencia) y asegura que las dimensiones exteriores de la base coincidan perfectamente con el resto del cuerpo.
- Asegúrate de calibrar la nivelación de la cama y el flujo de la primera capa.

### Materiales Recomendados
- **PLA:** Excelente detalle, estabilidad dimensional y facilidad de impresión. Recomendado para almacenamiento en interiores.
- **PETG:** Mayor resistencia térmica y resistencia química. Recomendado si la caja va a estar expuesta a exteriores o temperaturas superiores a 50 °C.
