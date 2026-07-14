# Notas de Impresión y Ensamblaje - Tornillo y Tuerca M3

## Configuración del Laminado (Slicing) en OrcaSlicer / BambuStudio

Dado el pequeño tamaño de los tornillos (M3 nominal), se deben seguir estrictamente estas pautas para garantizar resistencia y un roscado suave:

### Orientación en la Cama
- **Tornillos:** Imprimir en **vertical**, apoyando la cabeza hexagonal plana sobre la cama caliente (plano XY) y el vástago roscado extendiéndose hacia arriba (+Z). No requiere soporte gracias a la rampa de 33° en la rosca.
- **Tuercas:** Imprimir apoyadas sobre cualquiera de sus caras planas hexagonales (plano XY). No requiere soporte para la rosca interna.

### Configuración del Slicer
- **Altura de capa:** **0.10 mm** (¡Recomendado!). Una altura de capa de 0.20 mm es demasiado basta para definir los filetes de la rosca en este tamaño y podría provocar atascos en el roscado.
- **Ancho de línea:** 0.40 mm a 0.42 mm.
- **Perímetros / Paredes:** Mínimo **3 perímetros**. Para los tornillos, se recomienda usar **100% de relleno (Infill)** o aumentar los perímetros a 5 para que el núcleo del vástago sea completamente macizo.
- **Patrón de Relleno:** Relleno concéntrico o alineado si es 100%, o rejilla/giroide si se reduce.
- **Temperatura de Boquilla:** Aumentar de 5°C a 10°C por encima de la temperatura normal del filamento (por ejemplo, **220°C - 225°C para PLA**). Esto promueve una mayor fusión térmica y fuerza de unión entre capas, reduciendo la probabilidad de que el tornillo se rompa por tracción en Z.
- **Velocidad de Impresión:** Reducir la velocidad de las paredes externas a **30 mm/s** en la zona del tornillo para evitar que la inercia deforme los pequeños filetes de la rosca.
- **Soportes:** Desactivados.

---

## Consejos de Ensamblaje y Ajuste
1. **Lube/Rodaje Inicial:** Al ser piezas plásticas impresas, puede haber pequeñas crestas debido al inicio/fin de capa (costuras). Se recomienda enroscar el tornillo en la tuerca con cuidado la primera vez. Si se siente resistencia, retroceda un poco y vuelva a avanzar (estilo terraja).
2. **Lubricación:** Una pequeña gota de aceite de máquina, grasa de silicona o incluso jabón seco en la rosca facilita enormemente el deslizamiento inicial y evita el desgaste prematuro de las roscas plásticas.
3. **No Sobreapretar:** Recuerde que está apretando piezas de plástico M3. Tienen suficiente fuerza para mantener unidas las juntas de la bandeja del router, pero un torque excesivo romperá el tornillo por cizalladura o tracción. Apriete solo hasta sentir resistencia firme.
