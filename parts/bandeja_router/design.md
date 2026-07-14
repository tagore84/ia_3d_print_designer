# Bandeja Router Modular (Rediseño Columna Central)

## 1. Propósito y Funcionalidad
Esta pieza es una bandeja de almacenamiento y soporte vertical para un router u otros dispositivos de red. El conjunto ensamblado mide 390 mm de ancho, 250 mm de profundidad y 380 mm de altura. El diseño está optimizado para apoyarse sobre el suelo de forma sumamente estable, consumiendo el mínimo filamento posible y manteniendo una estructura ligera.

Dado que supera los límites de cama de una BambuLab P1S (256x256 mm), el diseño es completamente modular y autoportante.

## 2. Parámetros del Diseño
| Parámetro | Valor por Defecto | Descripción |
| :--- | :--- | :--- |
| `TOTAL_WIDTH` | `390.0 mm` | Ancho total exterior del conjunto ensamblado. |
| `TOTAL_DEPTH` | `250.0 mm` | Profundidad total de la bandeja y soportes laterales. |
| `TOTAL_HEIGHT` | `380.0 mm` | Altura total de los soportes laterales. |
| `WALL_THICKNESS` | `1.6 mm` | Espesor de la base de la bandeja (4 capas a 0.4mm). |
| `LIP_HEIGHT` | `15.0 mm` | Altura del labio/borde de contención de la bandeja. |
| `BRACKET_WIDTH` | `10.0 mm` | Espesor de los soportes laterales (eje X). |
| `SPINE_WIDTH_Y` | `20.0 mm` | Ancho de la columna vertical central (eje Y). |
| `FOOT_HEIGHT` | `10.0 mm` | Altura de la base horizontal de apoyo en el suelo. |
| `LEDGE_INWARD` | `10.0 mm` | Ancho de la repisa continua de soporte hacia el interior. |
| `CONNECT_OVERLAP`| `25.0 mm` | Longitud de la junta modular superpuesta (half-lap). |
| `M3_SCREW_DIA` | `3.2 mm` | Diámetro para orificios de tornillos M3. |

## 3. Decisiones de Diseño FDM (Optimización)
- **Concepto Espina Dorsal y Ledge Continuo:** En lugar de marcos con celosía macizos de 20 mm de espesor, el soporte lateral se reduce a **10 mm de espesor** y adopta una estructura de **columna central** (espina dorsal) con:
  - Un **pie inferior continuo** de Y = 0 a Y = 250 mm, que distribuye el contacto en el suelo de manera uniforme ("distribuye el material de abajo").
  - Un **brazo o ledge continuo** (Y de 0 a Y = 250 mm) a la altura de montaje. Esto proporciona una línea continua de soporte para la bandeja ("carga es continua linea"), lo que nos permite reducir la base de la bandeja a solo **1.6 mm** de grosor sin riesgo de flexión.
- **Junta Traslapada de Media Madera (Half-Lap Joint):** Para conectar los soportes superior e inferior, el espesor de la columna se reduce de 10 mm a 5 mm en la zona de contacto (Z de 165 a 190 mm). Ambas partes se superponen y se aseguran transversalmente con un tornillo M3 y tuerca hexagonal estándar, lo que resulta en una unión robusta, fácil de imprimir plana en la cama y muy ligera.
- **Ventilación y Peso de la Bandeja:** La bandeja cuenta con ranuras longitudinales que actúan como rejilla de ventilación pasiva para el router y ahorran un 40% de material.
- **Tolerancias FDM:** Una holgura nominal de `0.2 mm` asegura el acoplamiento perfecto de la junta traslapada sin holguras.

## 4. Configuración del Laminado (Slicing)
- **Material recomendado:** PLA o PETG.
- **Altura de capa:** 0.20 mm.
- **Perímetros:** Mínimo 3 (4 para los soportes laterales).
- **Relleno:** 15% Gyroid.
- **Soportes:** No son necesarios. La junta traslapada se imprime hacia arriba en la cama, y los pockets de las tuercas M3 son auto-soportados.

## 5. Instrucciones de Ensamblaje
1. **Unión de Bandeja:** Junte las dos mitades de la bandeja. Coloque la pletina de unión central en la parte inferior de la junta y fíjela usando 6 tornillos M3 pasantes y tuercas.
2. **Unión de Soportes Laterales:** Superponga la junta de la parte superior e inferior de cada soporte. Inserte un tornillo M3 transversalmente y apriételo con una tuerca M3 en el alojamiento.
3. **Instalación de la Bandeja:** Deslice la bandeja sobre las repisas horizontales continuas y atorníllela desde abajo a través de los agujeros pasantes de la repisa.
