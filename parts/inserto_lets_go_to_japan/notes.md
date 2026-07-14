# Notas de Diseño y Fabricación

## Resumen de Piezas a Imprimir
Para completar el inserto completo de *Let's Go! To Japan*, es necesario laminar e imprimir la siguiente cantidad de piezas:

| Nombre del Archivo STL | Cantidad | Descripción | Configuración Especial |
| :--- | :--- | :--- | :--- |
| `card_tray.stl` | 1 | Bandeja doble para cartas de Tokio y Kioto. | 4 perímetros (espesor de pared sólido). |
| `resource_tray.stl` | 1 | Bandeja para trenes, comodines e investigación. | 4 perímetros. |
| `player_tray.stl` | 4 | Bandeja de tokens individuales de jugador. | 3 perímetros (paredes finas de 1.2 mm), preferiblemente en colores diferentes correspondientes a los 4 colores de jugador (p. ej., Azul, Verde, Amarillo/Naranja, Rosa/Rojo). |

## Estimación de Consumo y Tiempos de Impresión
(Basado en perfiles optimizados para BambuLab P1S con filamento PLA estándar a 0.20 mm de altura de capa y velocidad estándar):

*   **`card_tray.stl`**:
    *   Filamento: ~95g
    *   Tiempo: ~1h 45m
*   **`resource_tray.stl`**:
    *   Filamento: ~110g
    *   Tiempo: ~2h 10m
*   **`player_tray.stl`** (cada una):
    *   Filamento: ~15g
    *   Tiempo: ~25m
*   **Totales combinados (Insert Completo)**:
    *   Filamento: ~265g (cerca de 1/4 de bobina estándar de 1 kg)
    *   Tiempo total estimado: ~5h 15m

## Consideraciones sobre las Fundas (Sleeves)
Las ranuras para cartas están diseñadas con dimensiones generosas de **75.6 mm de ancho y 125.8 mm de longitud** internas, lo cual es ideal para fundas premium de marcas populares:
- **Mayday Premium Tarot Sleeves** (70x120 mm)
- **Sleeve Kings Tarot Sleeves** (70x120 mm)
- **Gamegenic Tarot Sleeves** (70x120 mm)

> [!NOTE]
> Si se utilizan fundas ultra gruesas (como las de doble funda o marcas que añaden más de 3 mm adicionales por lado), compruebe el ajuste antes de realizar la impresión completa imprimiendo únicamente los primeros 5 mm de altura del archivo `card_tray.stl` como prueba de ajuste rápido (corte de sección en el laminador).

## Notas Geométricas en FreeCAD
Las rampas curvadas (*scoops*) en `resource_tray` y los rebajes laterales de `card_tray` emplean cortes booleanos robustos. El código Python incluye salvaguardas que capturan cualquier excepción al intentar aplicar los redondeos en los bordes internos, asegurando que la geometría se genere correctamente incluso si el motor OpenCASCADE tiene problemas de precisión flotante.
