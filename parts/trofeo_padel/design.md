# Diseño del Trofeo de Pádel Paramétrico (AMS)

Este documento detalla el análisis y decisiones tomadas en el diseño tridimensional del trofeo de pádel, enfocado en lograr una pieza visualmente atractiva, mecánicamente sólida y 100% imprimible mediante tecnología FDM y el sistema multi-material Bambu Lab AMS.

## 1. Propósito y Funcionalidad
El trofeo es un objeto ornamental destinado a torneos de pádel. Consta de tres elementos integrados en una sola estructura:
- **Pedestal (Base):** Soporta el peso del trofeo, aporta estabilidad y sirve de base visual. Se imprime en color negro.
- **Pala de Pádel:** Se posiciona verticalmente en el lado izquierdo del pedestal. Presenta detalles realistas como un mango de perfil octogonal, un cuello aerodinámico abierto y un patrón de agujeros característico en la cara. Se imprime en color amarillo.
- **Pelota de Pádel:** Se posiciona a la derecha de la pala, parcialmente embutida en la base para lograr una unión estructural fuerte y limpia. Se imprime en color amarillo.

## 2. Parámetros del Diseño
Los parámetros se definen en el archivo [params.yaml](params.yaml) y controlan de forma centralizada toda la geometría de la pieza:
- **Pedestal:**
  - Base: 80 mm x 70 mm.
  - Cara Superior: 70 mm x 60 mm (crea una forma tronco-piramidal clásica).
  - Altura: 35 mm.
  - Esquinas verticales redondeadas (4.0 mm de radio).
  - Chaflán superior (2.0 mm) para suavizar los bordes y añadir estética premium.
- **Pala:**
  - Altura total en ensamble: 140 mm (Mango: 42 mm, Cuello: 22 mm, Cabeza: 76 mm).
  - Espesor: 8.0 mm (aporta rigidez al imprimirse en vertical).
  - Agujeros: 3.0 mm de diámetro en una cuadrícula de 8.0 mm de espaciado, contenidos en un radio seguro alejado de los bordes.
- **Pelota:**
  - Diámetro: 24.0 mm.
  - Embutido en pedestal: 2.0 mm (base plana en la intersección de ~13.2 mm de diámetro).

## 3. Decisiones de Diseño FDM y Multi-material (AMS)
Dado que la pieza se imprimirá de una sola vez en posición vertical (orientación final del trofeo) mediante el uso del AMS para alternar filamento negro y amarillo, la geometría se optimizó minuciosamente para evitar soportes:

- **Cuello de la Pala Autoportante:** 
  El cuello aerodinámico conecta el mango con la cabeza mediante dos brazos en "V". El ángulo de estos brazos respecto a la vertical es de aproximadamente 36° (54° respecto a la horizontal), lo que permite que la impresora deposite las capas sucesivas de filamento amarillo sin descolgarse y sin requerir soportes. La abertura triangular se cierra con un puente recto de 16 mm de longitud en su base, que la impresora realiza de forma limpia mediante un puente horizontal (bridging).
- **Cabeza Redonda Integrada:**
  El cuello en "V" se expande hasta coincidir exactamente con el ancho de la cabeza de la pala en su punto de tangencia. Esto actúa como un soporte natural continuo para los bordes curvos inferiores de la cabeza, eliminando los hombros horizontales y cualquier voladizo de 90° que tendría una esfera o disco simple apoyado sobre un mango estrecho.

- **Intersección y Fusión de Cuerpos:**
  En lugar de encajes mecánicos con holguras, las piezas se modelan con **intersección volumétrica**:
  - La lengüeta del mango de la pala (8.0 mm de ancho, 15.0 mm de largo) penetra profundamente en el pedestal negro.
  - La pelota (esfera de 24 mm) se inserta 2 mm en el pedestal.
  Al laminar el modelo multi-cuerpo en OrcaSlicer, el laminador gestiona estas intersecciones de forma nativa: resta el volumen del pedestal al de la pala y pelota según la asignación de materiales, imprimiendo las interfaces perfectamente fundidas para una máxima solidez.
- **Voladizo de la Pelota:**
  La pelota esférica, al estar embutida en el pedestal, no comienza a imprimirse en el "aire" en un único punto. En su lugar, nace desde la superficie superior del pedestal con un diámetro de base plano de 13.2 mm. El ángulo de salida del voladizo en esa base es de 56°, reduciéndose progresivamente a medida que sube. Esto asegura que la pelota se imprima de forma estable y limpia sin soportes.

## 4. Evitar Pie de Elefante en el Pedestal
Para corregir el aplastamiento de la primera capa sobre la cama caliente, el pedestal cuenta con un chaflán inferior de **0.5 mm** en todo su contorno.
