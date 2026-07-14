# FDM Tolerances & Clearances

La impresión 3D FDM deposita plástico fundido que tiende a expandirse ligeramente al salir de la boquilla y a contraerse durante el enfriamiento. Para que las piezas ensamblen correctamente desde la primera impresión, debemos aplicar tolerancias mecánicas específicas en el diseño CAD.

## 1. Tabla de Ajustes (Clearances)

El "clearance" es el espacio radial o de separación a cada lado entre dos caras que se encuentran.

| Tipo de Ajuste | Holgura Recomendada (por lado) | Holgura Total (diámetro o anchura) | Casos de Uso |
| :--- | :--- | :--- | :--- |
| **Ajuste a Presión (Press Fit)** | 0.05 mm - 0.10 mm | 0.10 mm - 0.20 mm | Pasadores permanentes, piezas que requieren pegamento o prensa. |
| **Ajuste Ajustado (Snug / Firm Fit)** | 0.10 mm - 0.15 mm | 0.20 mm - 0.30 mm | Tapas a presión, conectores rápidos (snap-fit), piezas ensamblables a mano. |
| **Ajuste Suelto (Loose Fit)** | 0.20 mm - 0.25 mm | 0.40 mm - 0.50 mm | Piezas desmontables con facilidad, guías de inserción de bandejas. |
| **Ajuste Deslizante (Sliding Fit)** | 0.25 mm - 0.35 mm | 0.50 mm - 0.70 mm | Bisagras impresas en una pieza, cajones, ejes giratorios, piezas móviles. |

*Nota:* Para filamento flexible (TPU), el ajuste a presión puede requerir valores negativos (interferencia) de -0.1 mm para un sellado hermético.

## 2. Contracción de Agujeros Verticales

Los agujeros cilíndricos verticales (impresos paralelos al eje Z) tienden a imprimirse con un diámetro **menor** que el diseñado en CAD. El filamento es arrastrado hacia el centro del círculo durante la extrusión.

- **Regla general:** Suma **0.2 mm a 0.3 mm** al diámetro nominal del agujero si necesitas una tolerancia de paso libre exacta.
- **Paso libre de tornillos métricos (Clearance Holes):**
  - **M3:** Diseña el agujero con **3.2 mm a 3.4 mm** de diámetro.
  - **M4:** Diseña el agujero con **4.3 mm a 4.5 mm** de diámetro.
  - **M5:** Diseña el agujero con **5.3 mm a 5.5 mm** de diámetro.
- **Hilos autoperforantes en plástico (Self-Tapping / Direct Screw):**
  - Para que un tornillo métrico metálico enrosque directamente en la pared plástica (haciendo su propia rosca):
    - **M3:** Agujero de **2.7 mm a 2.8 mm** de diámetro.
    - **M4:** Agujero de **3.6 mm a 3.7 mm** de diámetro.
    - **M5:** Agujero de **4.5 mm a 4.6 mm** de diámetro.

## 3. Tolerancia de Alturas (Eje Z)

El eje Z suele ser muy preciso mecánicamente ya que depende de husillos de bolas, pero está limitado por la altura de capa.
- **Regla:** Mantén las dimensiones de altura total de la pieza o escalones como múltiplos de la altura de capa configurada (ej: para capas de 0.20 mm, las alturas del diseño deberían ser 2.0 mm, 2.2 mm, 2.4 mm, etc., evitando 2.1 mm para prevenir redondeos extraños en el laminador).
