# Design Principles

Este documento recoge los principios de diseño que deben aplicarse al crear piezas funcionales para impresión FDM en este repositorio. El objetivo no es solo que la pieza se vea bien, sino que sea imprimible, robusta, paramétrica y fácil de revisar.

## 1. Objetivo general

Las piezas deben ser:

- funcionales y mecánicamente sensatas;
- compatibles con impresión FDM en una BambuLab P1S;
- fáciles de parametrizar en FreeCAD;
- tolerantes a las limitaciones del proceso de fabricación aditiva.

## 2. Prioridades de diseño

Al diseñar una pieza, se debe priorizar en este orden:

1. Cumplimiento de la función requerida.
2. Imprimibilidad y estabilidad del proceso.
3. Parametrización y facilidad de edición.
4. Robustez mecánica.
5. Claridad del modelo y del código.

## 3. Principios generales

- Definir la función real de la pieza antes de empezar a modelar.
- Preferir geometrías simples y limpias sobre formas decorativas complejas.
- Mantener todas las dimensiones explícitas y expresadas en milímetros.
- Evitar números mágicos; usar parámetros claros y nombrados.
- Diseñar pensando en el montaje, la tolerancia y el uso real, no solo en la apariencia.
- Cuando sea posible, consolidar varias piezas en una sola si eso mejora la resistencia y reduce el número de ensamblajes.

## 4. Diseño para FDM

### 4.1 Orientación de impresión

- La pieza debe diseñarse considerando su orientación de impresión más natural, normalmente con la mayor superficie plana sobre la cama.
- La orientación influye en la resistencia, el acabado y la necesidad de soportes.
- Si una cara cargada debe ser fuerte, conviene evitar que quede expuesta a capas débiles o a uniones entre capas que puedan fallar.

### 4.2 Soportes y voladizos

- Evitar voladizos excesivamente empinados; si superan aproximadamente 45° se vuelve difícil imprimirlos sin soporte.
- Reducir puentes largos y evitar geometrías que requieran soporte innecesario.
- Intentar que las superficies visibles y funcionales no dependan de soportes para quedar bien.

### 4.3 Espesores de pared

- Mínimo práctico de pared: 1.2 mm.
- Rango preferido para estructura sólida: 1.6 a 2.4 mm.
- Para piezas grandes, conviene usar un cuerpo hueco con refuerzos en lugar de un bloque macizo.

### 4.4 Características pequeñas y detalles finos

- Evitar detalles demasiado pequeños para la boquilla y la resolución del proceso.
- Tamaño mínimo de característica práctico: 0.8 mm.
- Si un detalle es crítico, comprobarlo con una revisión previa a la impresión.

## 5. Agujeros, ejes y ensambles

- Los agujeros verticales suelen imprimir algo más pequeños que su tamaño CAD; conviene añadir una holgura para compensar la contracción.
- Para tornillos métricos, usar diámetros de referencia adecuados:
  - M3: 3.2 a 3.4 mm de diámetro libre.
  - M4: 4.3 a 4.5 mm.
  - M5: 5.3 a 5.5 mm.
- Para piezas que deben encajar a mano, usar holguras de montaje adecuadas y no asumir tolerancias de inyección.
- Para piezas móviles, evitar un ajuste excesivamente apretado salvo que se haya validado con pruebas.

## 6. Fuerza y robustez mecánica

- Las uniones entre capas son más débiles que las uniones en el plano de la capa; por eso conviene orientar la pieza para que las cargas principales actúen en la dirección más fuerte.
- En esquinas internas rectas, añadir radios o filetes para reducir concentraciones de tensión.
- Preferir nervaduras, costillas y refuerzos locales sobre bloques de material excesivamente gruesos.
- En zonas de carga, preferir geometrías que distribuyan el esfuerzo en lugar de concentrarlo.

## 7. Reglas de manufactura práctica

- Mantener la pieza dentro del volumen útil de impresión del equipo empleado.
- Evitar bordes muy delgados o zonas frágiles que puedan romperse durante el montaje.
- Añadir chaflán o redondeo en bordes que toquen la cama cuando sea útil para mejorar la adherencia y reducir el efecto de pie de elefante.
- Diseñar para que la pieza sea fácil de retirar de la cama y de postproceso si hace falta.

## 8. Reglas de parametrización

- Todas las dimensiones clave deben estar en variables al inicio del script.
- Los cambios de tamaño deben poder hacerse sin reescribir la geometría completa.
- Los parámetros deben representar intención de diseño, no solo valores numéricos aislados.
- El modelo debe poder regenerarse desde cero sin depender de operaciones manuales.

## 9. Revisión previa a exportar

Antes de considerar una pieza lista para exportar o imprimir, comprobar:

- que cabe dentro del volumen de impresión;
- que las paredes y agujeros son realistas para FDM;
- que la orientación de impresión es razonable;
- que las tolerancias de montaje son adecuadas;
- que no se han dejado zonas propensas a fallo mecánico;
- que la pieza puede generarse de forma reproducible desde el macro.

## 10. Documentos relacionados

- [docs/tolerances.md](tolerances.md)
- [docs/design-review-checklist.md](design-review-checklist.md)
- [AGENTS.md](../AGENTS.md)

## 11. Resumen práctico

Una buena pieza para impresión FDM no es solo una pieza que “se ve bien” en CAD: es una pieza que cumple su función, se imprime con poco riesgo, se ensambla correctamente y puede modificarse fácilmente cuando cambian los requisitos.
