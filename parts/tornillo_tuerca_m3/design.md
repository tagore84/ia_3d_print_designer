# Tornillo y Tuerca M3 Imprimibles en 3D (FDM-Optimized)

## 1. Propósito y Funcionalidad
Esta pieza consiste en un tornillo y una tuerca M3 totalmente imprimibles en 3D, diseñados para sustituir a la tornillería metálica en el ensamblaje de la `parts/bandeja_router`. 
Dado que el ensamblaje no sufrirá cargas estructurales elevadas ni altas temperaturas, los componentes se han diseñado con roscas modificadas de paso ancho y holguras calibradas para que puedan imprimirse de manera confiable con una boquilla estándar de 0.4 mm.

## 2. Parámetros del Diseño
Los parámetros se especifican detalladamente en `params.yaml`:
- **Tornillo (M3 nominal):**
  - Diámetro exterior de rosca (`bolt_outer_dia`): `2.9 mm` (para un deslizamiento holgado en orificios de 3.2 mm).
  - Diámetro de núcleo (`bolt_core_dia`): `2.3 mm`.
  - Paso de rosca (`thread_pitch`): `0.8 mm` (paso grueso para FDM, en lugar del estándar de 0.5 mm).
  - Tipo de cabeza (`head_type`): Hexagonal (5.5 mm entre caras, 2.0 mm de espesor).
  - Longitudes generadas: `8.0 mm` y `12.0 mm`.
- **Tuerca (M3 nominal):**
  - Ancho entre caras (`nut_width_ff`): `5.5 mm` (para encajar en los alojamientos de 6.0 mm).
  - Espesor (`nut_thickness`): `2.4 mm` (para encajar en los bolsillos de 3.0 mm).
  - Diámetro interior del orificio (`nut_inner_dia`): `3.1 mm`.
  - Diámetro de fondo de rosca (`nut_groove_dia`): `3.7 mm`.
  - Holgura de rosca radial: `0.2 mm` nominal en comparación con el tornillo.

## 3. Decisiones de Diseño FDM
- **Perfil de Rosca Trapezoidal Modificado:** En lugar de una rosca métrica de 60° con puntas afiladas, se emplea un perfil trapezoidal con un ángulo de rampa de ~33° respecto al plano horizontal y una punta plana de 0.2 mm. Esto garantiza que las caras inclinadas se impriman limpiamente en el aire y que el diámetro exterior no sufra de sobredimensión por flujo.
- **Refuerzo en Cuello (Neck Fillet):** Para mitigar la fragilidad inherente de los tornillos impresos en vertical (debido a la debilidad entre capas en el eje Z), se añade un pequeño chaflán de transición de 0.5 mm en la unión entre la cabeza hexagonal y el vástago roscado.
- **Kit de Impresión:** Para facilitar la fabricación, la macro genera y posiciona en una matriz plana el total de tornillos y tuercas requeridos para la bandeja del router:
  - 6 tornillos de 8 mm
  - 6 tornillos de 12 mm
  - 12 tuercas M3
  - Distribuidos de forma ordenada a 15 mm de distancia entre sí sobre el plano XY.

## 4. Ensamblaje
- Los tornillos pasantes de 8 mm se utilizan para fijar la pletina de unión inferior de la bandeja.
- Los tornillos de 12 mm se emplean para la junta modular de los soportes y para sujetar la bandeja a las repisas de los soportes.
- La tuerca se desliza lateralmente o se introduce a presión en los alojamientos hexagonales correspondientes.
