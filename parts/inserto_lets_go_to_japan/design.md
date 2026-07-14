# Inserto Juego de Mesa: Lets Go to Japan (Retail)

## 1. Propósito y Funcionalidad
Este diseño es un inserto organizador modular para la edición retail del juego de mesa *Let's Go! To Japan*. Está diseñado específicamente para acomodar las **cartas enfundadas (sleeved)** de tamaño Tarot (70x120 mm) y organizar de manera eficiente todas las fichas y componentes de juego, acelerando el tiempo de preparación y recogida de la partida.

El inserto consta de tres tipos de bandejas que encajan perfectamente en la caja:
1. **Bandeja de Cartas (Card Tray)**: Dos compartimentos profundos (45 mm) para guardar las 80 cartas de Tokio y 80 cartas de Kioto enfundadas. Incluye orificios circulares inferiores para facilitar la extracción del mazo empujando con el dedo desde abajo, y rebajes laterales redondeados para pinzar las cartas desde arriba.
2. **Bandejas de Jugador (Player Trays) x4**: Cuatro bandejas individuales (apilables de dos en dos) que contienen las fichas específicas de cada jugador. Cuentan con un perfil de encaje (lip) inferior y chaflán superior para un apilamiento estable.
3. **Bandeja de Recursos (Resource Tray)**: Una bandeja grande con 4 compartimentos para las fichas compartidas (trenes, comodines, investigación, pasear), con fondos redondeados tipo rampa (scoop) para coger las fichas cómodamente deslizándolas con el dedo.

## 2. Parámetros del Diseño
| Parámetro | Valor por Defecto | Descripción |
| :--- | :--- | :--- |
| `BOX_INNER_L` / `_W` | `236.0 mm` | Dimensiones internas estimadas del fondo de la caja. |
| `WALL_THICKNESS` | `1.6 mm` | Espesor de pared lateral de las bandejas (óptimo para boquilla de 0.4 mm). |
| `BOTTOM_THICKNESS` | `2.0 mm` | Espesor del suelo de las bandejas. |
| `TRAY_TOTAL_HEIGHT`| `47.0 mm` | Altura total de soporte del inserto. |
| `CARD_SLOT_W` | `75.6 mm` | Anchura interior del slot de cartas (ajustada para fundas). |
| `CARD_SLOT_L` | `125.8 mm` | Longitud interior del slot de cartas (ajustada para fundas). |
| `CARD_SLOT_D` | `45.0 mm` | Profundidad interior del slot de cartas (para 80 cartas enfundadas). |
| `PLAYER_TRAY_H` | `23.5 mm` | Altura de cada bandeja de jugador (apiladas 2x2 = 47.0 mm). |
| `RESOURCE_SCOOP_R` | `8.0 mm` | Radio de la curva en rampa de la bandeja de recursos. |

## 3. Decisiones de Diseño FDM
- **Orientación de Impresión:** Todas las piezas se imprimen apoyadas sobre su base plana en la cama caliente (plano XY).
- **Sin Soportes:** Los puentes y voladizos se han diseñado con ángulos menores a 45 grados (como en el labio de apilamiento de las bandejas de jugador y los chaflanes exteriores) o con pequeños puentes planos (como los rebajes laterales) que las impresoras modernas como la BambuLab P1S pueden salvar perfectamente sin soporte.
- **Espesor de Pared Paramétrico:** Se ha configurado en 1.6 mm para las paredes principales de las bandejas grandes. Con una boquilla estándar de 0.4 mm y un ancho de línea de 0.4 mm a 0.45 mm, esto produce exactamente 4 perímetros sólidos sin necesidad de relleno interno (*infill*) en las paredes, optimizando el tiempo de impresión y garantizando la robustez mecánica. Las bandejas de jugador tienen paredes de 1.2 mm (3 perímetros) para maximizar el espacio útil interior.
- **Evitar el "Pie de Elefante":** Las aristas inferiores exteriores en contacto directo con la cama de impresión disponen de un chaflán protector de 0.5 mm en la geometría final.

## 4. Configuración del Laminado (Slicing)
- **Material recomendado:** PLA o PETG. Se recomienda usar colores que combinen con la temática del juego (por ejemplo, rojo cerezo/blanco para simular motivos japoneses, o colores individuales para cada una de las 4 bandejas de jugador).
- **Altura de capa:** 0.20 mm o 0.24 mm (draft/speed).
- **Paredes / Perímetros:** Mínimo 3 o 4 perímetros (de forma que las paredes laterales de 1.2 y 1.6 mm sean 100% perimetrales y sólidas).
- **Soportes:** Desactivados (*No supports*).
- **Relleno (Infill):** 15% Gyroid para los suelos (solo aplica al grosor de 2.0 mm del suelo).

## 5. Distribución e Instalación en la Caja
Las bandejas se colocan en el fondo de la caja retail organizadas de la siguiente manera:
1. Colocar la **Resource Tray** (230x100x47 mm) contra una de las paredes de la caja.
2. Colocar la **Card Tray** (156x129x47 mm) en el espacio restante.
3. Apilar las **4 Player Trays** de dos en dos (formando dos pilas de 2 bandejas de altura 47 mm) y colocarlas en el hueco junto a la bandeja de cartas.
4. Una vez colocadas las bandejas, todas ellas presentan una superficie superior plana a **47 mm** de altura.
5. Colocar el tablero de registro de ronda (Round Tracker Board) tumbado encima de las bandejas.
6. Colocar los 4 tableros de jugador (Player Boards) doblados lado a lado o encima de los tableros.
7. Poner encima el Scorepad/Diario de viaje, las reglas y cerrar la caja.
