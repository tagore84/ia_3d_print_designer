# Notas de Impresión 3D y Configuración AMS - Trofeo de Pádel

Este documento contiene las instrucciones necesarias para laminar y fabricar con éxito el trofeo de pádel utilizando OrcaSlicer y el sistema Bambu Lab AMS.

## 1. Importación en el Laminador (OrcaSlicer / Bambu Studio)
El proceso de exportación genera un archivo de ensamblaje unificado (`trofeo_padel_assembly.step`) y archivos STL individuales para cada cuerpo en sus coordenadas correctas.

### Método Recomendado (STEP):
1. Arrastre el archivo `trofeo_padel_assembly.step` a OrcaSlicer.
2. El laminador detectará automáticamente que contiene múltiples sólidos y le preguntará: *"¿Desea cargar estos archivos como un solo objeto con múltiples partes?"*.
3. Seleccione **Sí (Yes)**.
4. En el panel izquierdo, cambie a la pestaña **Objects (Objetos)**. Verá el objeto principal `trofeo_padel_assembly` y debajo de él sus tres partes correspondientes:
   - `pedestal`
   - `racket`
   - `ball`

### Método Alternativo (STL):
1. Seleccione los archivos `pedestal.stl`, `racket.stl` y `ball.stl` de forma conjunta y arrástrelos a la cama de OrcaSlicer.
2. Ante el mensaje de cargar como un solo objeto con múltiples partes, seleccione **Sí (Yes)**. 
3. El laminador alineará automáticamente los tres archivos usando su origen común de coordenadas.

## 2. Asignación de Filamentos / Colores
En la pestaña de **Objetos**:
1. Haga clic derecho sobre la parte `pedestal` -> Seleccione el filamento cargado con color **Negro** (ej: PLA Bambu Tough Black).
2. Haga clic derecho sobre la parte `racket` -> Seleccione el filamento cargado con color **Amarillo** (ej: PLA Bambu Basic Yellow).
3. Haga clic derecho sobre la parte `ball` -> Seleccione el filamento cargado con color **Amarillo** (el mismo que la pala).

## 3. Parámetros del Slicer (Laminación)
Para garantizar una impresión limpia, sin soportes y robusta:
- **Orientación:** Colocar el trofeo en su orientación por defecto (la base del pedestal plana sobre la cama caliente).
- **Altura de capa:** `0.20 mm` (altura estándar).
- **Perímetros (Paredes):** Mínimo **3 perímetros** para dar rigidez al mango de la pala.
- **Capas superiores/inferiores:** Mínimo **5 capas** de techo y **4 capas** de suelo.
- **Relleno:** `15%` con patrón **Gyroid** (óptimo para resistencia tridimensional y bajo consumo de filamento).
- **Soportes:** **DESACTIVADOS**. Toda la geometría es autoportante y se imprimirá sin necesidad de material de soporte ni purgas asociadas a filamento de soporte.
- **Brim (Ala):** Generalmente **No requerido** debido a la gran superficie de contacto del pedestal de 80x70 mm. Si experimenta problemas de *warping* (pandeo) en las esquinas inferiores del pedestal con filamentos propensos a contraerse, active un Brim externo de 5 mm.

## 4. Optimización de Purgas de Filamento (Ahorro de Material)
Al ser una pieza de dos colores con una gran base negra inferior y partes superiores amarillas, el laminador realizará cambios de filamento en la zona de la pala y la pelota. Para reducir el desperdicio en la torre de purga (flush tower):
1. Active la opción **Flush into objects' infill (Purgar en el relleno del objeto)** en la configuración de la impresora o el filamento. Esto purgará el filamento negro sobrante dentro del relleno amarillo (y viceversa) donde no es visible externamente.
2. Reduzca la densidad o desactive la torre de purga si las transiciones de color entre negro y amarillo no muestran contaminación cromática significativa en las paredes exteriores (se recomiendan perímetros limpios para evitar que el negro transparente a través del amarillo).
