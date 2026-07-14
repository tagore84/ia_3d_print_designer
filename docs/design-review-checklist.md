# Design Review Checklist

Este checklist debe ser completado por el agente de IA o por el desarrollador antes de exportar definitivamente la pieza y laminarla para su impresión en la BambuLab P1S.

## 1. Validación Geométrica y de Código
- [ ] **Dimensiones Límites:** ¿La pieza cabe dentro de los límites prácticos de impresión de la BambuLab P1S (245x245x245 mm)?
- [ ] **Unidades:** ¿Todos los parámetros están definidos explícitamente en milímetros (mm) y grados?
- [ ] **Parametrización:** ¿Todas las dimensiones clave se controlan mediante variables al inicio del script en lugar de estar incrustadas ("hardcoded")?
- [ ] **Topological Naming:** ¿Se evitan referencias fijas a índices de caras/aristas (ej. `.Faces[12]`) y se usan en su lugar filtros espaciales?

## 2. Imprimibilidad y Orientación FDM
- [ ] **Orientación de Impresión:** ¿La pieza se ha diseñado pensando en su cara plana de mayor superficie sobre la cama?
- [ ] **Chaflán Anti Pie de Elefante:** ¿Tienen las aristas en contacto con la cama un chaflán inferior de entre 0.4 mm y 0.6 mm?
- [ ] **Ángulo de Voladizos:** ¿Hay voladizos con inclinación superior a 45°? Si es así, ¿se justifica y se pueden soportar fácilmente?
- [ ] **Puentes sin Soporte:** ¿Tiene la pieza puentes horizontales de más de 40 mm de longitud?
- [ ] **Radios de Tensión:** ¿Se han añadido redondeos (fillets) en los ángulos internos rectos para evitar puntos de fatiga del material y esquinas propensas al warping?

## 3. Ensamblajes y Tolerancias
- [ ] **Holguras de Encaje:** ¿Se aplican las holguras adecuadas según la tabla de tolerancias?
  - Ajustado / Snug fit: 0.2 mm.
  - Deslizante / Sliding fit: 0.4 - 0.6 mm.
- [ ] **Diámetro de Agujeros Verticales:** ¿Tienen los agujeros de tornillos una compensación de diámetro (+0.2 a +0.3 mm) para corregir el encogimiento del círculo?
  - Ejemplo: M3 clearance hole = 3.2 - 3.4 mm.
- [ ] **Paso de Tornillos Directo:** Si los tornillos roscan en plástico, ¿es el diámetro del agujero el adecuado (M3 = 2.7 - 2.8 mm)?

## 4. Verificación del Archivo de Salida (STL/STEP)
- [ ] **Malla Manifold:** ¿El STL es watertight (cerrado, sin agujeros en la malla ni caras invertidas)?
- [ ] **Archivos Generados:** ¿Se han exportado correctamente tanto el archivo de producción física (`.step`) como la malla (`.stl`) a la subcarpeta `output/`?
