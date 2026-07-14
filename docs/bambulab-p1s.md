# BambuLab P1S - FDM Design Rules

Este documento recopila las reglas de diseño mecánico específicas para fabricar piezas con tecnología FDM (Fused Deposition Modeling) optimizadas para la impresora **BambuLab P1S**.

## 1. Especificaciones de la Máquina

- **Volumen de construcción:** 256 × 256 × 256 mm.
  - *Nota:* Deja siempre al menos 5 mm de margen de seguridad a cada lado. El volumen práctico recomendado es de **245 × 245 × 245 mm**.
- **Boquilla por defecto:** 0.4 mm.
- **Placa de impresión común:** Textured PEI Plate.
- **Materiales principales:** PLA, PETG, ASA, ABS.

## 2. Parámetros de Extrusión y Capas

- **Altura de capa estándar (Layer Height):** 0.20 mm.
  - Para alta resolución / roscas: 0.12 mm.
  - Para prototipos rápidos: 0.28 mm.
- **Ancho de línea por defecto (Line Width):** 0.42 mm.

## 3. Espesores de Pared Estructurales

- **Espesor de pared mínimo:** 1.2 mm (aproximadamente 3 perímetros de boquilla de 0.4 mm).
- **Espesor estructural recomendado:** 1.6 mm a 2.4 mm (4 a 6 perímetros). Evita bloques macizos; en su lugar, usa un relleno (infill) del 15-25% (tipo *Gyroid*) y aumenta el número de paredes para dar rigidez.
- **Espesor del techo/suelo mínimo:** 1.0 mm (mínimo 5 capas a 0.20 mm).

## 4. Voladizos y Puentes (Overhangs & Bridges)

- **Ángulo de voladizo máximo sin soporte:** 45 grados (medido respecto a la vertical).
  - Ángulos entre 45° y 55° pueden imprimirse pero perderán calidad superficial.
  - Ángulos superiores a 55° **requieren soporte**.
- **Puente máximo sin soporte:** 40 mm.
  - Para puentes más largos, rediseña la pieza utilizando chaflanes de transición o divisiones que eliminen el puente horizontal puro.

## 5. Optimizaciones para FDM en la Cama de Impresión

- **Evitar el "Pie de Elefante" (Elephant's Foot):**
  - La primera capa se aplasta ligeramente contra la cama PEI caliente para asegurar la adherencia, lo que expande las dimensiones externas.
  - **Solución:** Añade siempre un chaflán (chamfer) de **0.4 mm a 0.6 mm a 45 grados** en todas las aristas inferiores que toquen la cama de impresión.
- **Esquinas verticales y alabeo (Warping):**
  - Las esquinas vivas en contacto con la cama acumulan tensiones térmicas y tienden a levantarse (warping), especialmente con PETG/ASA.
  - **Solución:** Diseña esquinas redondeadas en la base (fillets con radio $\ge 3$ mm) siempre que sea mecánicamente posible.
