# Checklist: segunda iteración RIIM

**Artículo:** "Last-mile logistics on real road networks: a reproducible MDRP in La Paz, B.C.S."
**Entrega:** 27 de noviembre de 2026
**Límite:** de 7 a 10 páginas. Después de R1.1 tiene **10**, así que ya no hay margen y cada cambio nuevo necesita recortes.
**Archivo:** `ponencia/producto_academico/articulo_RIIM.tex`. Se compila en dos versiones: la ciega y `_autores`.

---

## Revisor 1

### R1.1 Sesgo en la simulación (orden de las épocas): ✅ HECHO (24-nov)
> Justificar cuál configuración representa mejor el sistema y cómo esta decisión afecta la interpretación.

- [x] Elegir el enfoque: **A, versión breve**. Los resultados principales se quedan con la configuración base y Metodología no cambia.
- [x] Justificar en **Resultados** (nueva subsección "Sensibilidad al orden de las fases de cada época") que el orden inverso es el más realista, por tres razones:
  - decide con el estado actualizado;
  - la única espera es la de la época, de 0 a 5 min;
  - el hueco mínimo entre viajes baja de 8.4–8.9 a 3.3–5.0 min.
- [x] Agregar una tabla comparativa nueva, la **Tabla 4**, con ΔCtD %, ΔSLA pp y semillas ganadas en las dos configuraciones.
  - [x] Valores tomados de `20261024_updfirst_osrm/experiment_comparison.csv`, calculados sobre los promedios: −14.8 / −41.5 / −63.1 % en S2–S4.
- [x] Interpretar los resultados: la base es la **cota superior** de la ventaja de RH, y el signo y el cruce no cambian (10/10 semillas, p = 0.002).
- [x] Resumen y Abstract: "FCFS entrega antes" y "hasta en 63–67 %". Ahora tienen 147 y 135 palabras.
- [x] Conclusiones: "entre 1.4 y 6.8 min" y una oración nueva que dice que RH gana desde S2 y el cruce sigue entre 18 y 26 pedidos por repartidor.
- [x] Limitaciones: quité las cifras y lo dejé en una frase que remite a la Tabla 4, junto con el matiz de que un FCFS continuo no tendría la espera de la época.
- ⚠️ El artículo subió de 9 a **10 páginas**, que es el límite. Los siguientes cambios necesitan recortes en otras partes.

### R1.2 Reproducibilidad (repositorio): prioridad alta
> Incorporar el acceso al código, instrucciones de instalación, configuraciones y archivos para regenerar resultados.

- [ ] **No romper el anonimato:** el repositorio `github.com/AlanSamaSM/MDRP-BCS-code` es público y lleva el nombre del autor.
  - [ ] Crear una rama limpia sin `docs/` ni `ponencia/`, porque ahí están la tesis y el artículo con el nombre.
  - [ ] Publicar un espejo anónimo (por ejemplo, anonymous.4open.science) y revisar que no aparezcan el nombre, el usuario ni el correo en el código, los commits o el README.
  - [ ] Poner el enlace anónimo en el artículo y guardar el enlace real para la versión final aceptada.
- [ ] Actualizar el `README.md`:
  - [ ] Corregir la versión de OSRM: dice 5.26.0 y la real es **5.27.1**.
  - [ ] Corregir el script: dice `generate_results.py` y el que se usa es `scripts/run_experiments.py`.
  - [ ] Agregar los comandos exactos para cada campaña: semillas 2025–2034, `--euclidean`, `--speed`, `--update-first`.
  - [ ] Documentar el posprocesamiento: `statistical_analysis.py`, `plot_results.py` y `check_results.py`.
  - [ ] Agregar la circuidad (`scripts/circuity.py`) y los requisitos (Python, `requirements.txt`, Docker o el binario `osrm-routed`).
  - [ ] Indicar qué archivo de `results/` genera cada tabla y cada figura.
- [ ] Probar desde cero los pasos del README, por lo menos una corrida.
- [ ] Agregar al artículo, en la sección de reproducibilidad, una frase con el enlace.

### R1.3 Justificación de los datos sintéticos: ✅ HECHO (26-nov)
> Ampliar la justificación de los supuestos y explicar cómo influyen en la representatividad y la generalización.

- [x] Justificar cada supuesto en Metodología, Generación de instancias. La razón de fondo es que no hay datos locales.
  - [x] Demanda: los picos (9:00 y 17:00) vienen de LaDe, que es de paquetería. No son horas de comida, pero no alteran los resultados porque el simulador no depende de la hora. El resto de los valores son supuestos, y en la hora pico llegan unos 176 pedidos, casi el doble del promedio.
  - [x] Preparación: max(5, N(12, 3²)) se supone corta, poco variable e igual en todos los restaurantes. El 95 % está lista en 17 min.
  - [x] Ubicación: es uniforme porque no hay datos de dónde se concentran los pedidos. Los 25 restaurantes son el número de establecimientos del extracto de OSM. La distancia ahora dice "unos 2 km o más" (2.4 km en promedio y 4.2 km como máximo).
- [x] Explicar cómo influye cada supuesto, en un párrafo nuevo de Limitaciones. Se aclara que no se evaluó, y se da la dirección de cada efecto:
  - picos más altos mueven el cambio a un ρ menor, porque la flota es fija;
  - más restaurantes lo mueven a un ρ mayor, porque RH agrupa solo dentro de un restaurante;
  - una preparación más variable reduce la ventaja de RH, porque el agrupamiento espera a su última orden.
- [x] Resultados como comparación según la carga por repartidor, no como predicción de tiempos reales. El sentido del resultado debería mantenerse.
- [x] Remitir a Trabajo a futuro.
- Se descartó la viñeta "fijar ρ hace la comparación independiente del volumen", porque no es exacta: con más pedidos por restaurante hay más oportunidades de agrupar.
- Corrección de dato: "entre 2 y 5 km" no era exacto. Con el código (111 km/° en los dos ejes), las distancias quedan entre 1.8 y 4.2 km, y el tope de 5 km nunca se alcanza, porque el polígono mide 4.6 km de diámetro.
- **Páginas:** con R1.3 el artículo pasó a 11, y se volvió a dejar en **10** (las dos versiones, sin referencias indefinidas ni overfull). Recortes:
  - los aprobados: pasos de RH 1, 2, 4 y 5; párrafo de la Fig. 2; altura de la Fig. 2, de y=0.0100 a 0.0072 cm; Trabajo a futuro;
  - redacción más directa en Limitaciones (épocas y R1.3), Reproducibilidad ("(de haber fallado OSRM)") y la última frase de Conclusiones;
  - "costo por pedido" quedó en "solo difiere en S1, donde muchos repartidores reciben el pago mínimo".
  - La página 10 queda llena, sin margen.

### R1.4 Nivel de saturación (umbral de 26): ✅ HECHO (26-nov)
> Precisar que el cambio de política se observa dentro del intervalo evaluado y no presentar 26 como umbral definitivo.

- [x] Resumen: "Con 18 pedidos por repartidor… FCFS entrega antes; desde 26, RH reduce…, y el cambio ocurre entre ambos niveles". Tiene 149 palabras.
- [x] Abstract: el mismo cambio ("the policy switch lies between these two levels"). Tiene 141 palabras.
- [x] Conclusiones: el cambio ocurre entre 18 y 26, y el intervalo no debe leerse como un umbral preciso, porque no se evaluaron niveles intermedios.
- [x] Revisar las demás menciones:
  - PI1: "entre qué niveles";
  - contribución (i): "acota el intervalo";
  - párrafo de la Fig. 3: "el punto exacto no se determina".
  - El pie de la Fig. 3 no menciona 26, así que no se cambió.

### R1.5 Presentación del manuscrito: prioridad media, al final
- [ ] Revisar la redacción completa: oraciones largas y repeticiones.
- [ ] Revisar que la notación sea la misma en todo el texto (ρ, CtD, SLA, f, B_max, κ…).
- [ ] Revisar que los términos sean los mismos: repartidor, agrupamiento, época, corrida, escenario.
- [ ] Revisar que tablas y figuras se lean bien: tamaño de letra en las figuras TikZ y ancho de las tablas.
- [ ] Revisar que cada tabla y figura se mencione en el texto antes de aparecer.

---

## Revisor 2

### R2.1 Alcance de las conclusiones: ✅ HECHO (26-nov)
> Distinguir los resultados experimentales de las recomendaciones para operaciones reales.

- [x] Dividir las conclusiones en dos partes: (a) qué se observó en simulación y (b) qué implicaciones podría tener para una operación real.
- [x] Nombrar en (b) lo que no se modeló: congestión, variación real de la preparación y demanda local.
- [x] Cambiar las afirmaciones absolutas por condicionales: "sugieren, sin constituir todavía una recomendación", "podría tomarse" e "instancias simuladas". En la Introducción: "entorno simulado realista".
- [x] Revisar que el resumen y el abstract tampoco presenten los resultados como recomendaciones operativas. Solo reportan resultados, así que no se cambiaron.
- Además se corrigieron dos errores de redacción en el Resumen: una coma faltante y "cuánto" sin acento.
- El artículo sigue en **10 páginas** después de R1.4 y R2.1.

### R2.2 Originalidad y antecedentes: ✅ HECHO (26-nov)
> Fortalecer el estado del arte, precisar qué aportaciones son propias e incorporar trabajos recientes.

- [x] Buscar trabajos recientes. Se agregaron 5:
  - Ashraf y Bardhan 2025 (*IJPR*, revisión sistemática);
  - Auad *et al.* 2026 (*Transp. Sci.*, Meituan, posposición);
  - de Jong *et al.* 2026 (*Transp. Sci.*, simulador abierto, agrupamiento y posposición);
  - Simoni y Winkenbach 2023 (*TR-C*, miope frente a reoptimizar);
  - Joshi *et al.* 2022 (*ACM TSAS*, FoodMatch sobre la red vial).
- [x] Verificar cada referencia en línea. Los 20 DOI resuelven en doi.org, y los metadatos de las nuevas se tomaron de Crossref.
  - Auad y de Jong están "en prensa" porque todavía no tienen volumen. ⚠️ Revisarlo antes de la versión final.
- [x] Escribir el párrafo de antecedentes: se reescribió el párrafo 3 de la Introducción, que ahora cierra con la brecha en positivo.
- [x] Dejar explícito qué es previo y qué es propio:
  - [x] **Previo:** una oración con Reyes, Geisberger y Luxen–Vetter, más "no propone un algoritmo nuevo".
  - [x] **Propio:**
    - [x] simulador abierto sobre OSM y OSRM, en (iii);
    - [x] análisis pareado por nivel de saturación, en (i);
    - [x] medición de la circuidad con dos controles, en (ii);
    - [x] caso de una ciudad media mexicana, en (iii);
    - [x] prueba de robustez del orden de las épocas, en (i).
- [x] Ajustar el párrafo de contribuciones (i)–(iii), conservando "acota el intervalo" (R1.4) y "entorno simulado realista" (R2.1).
- [x] Contextualizar los resultados:
  - oración en "Calidad de servicio" que conecta el cruce con Auad *et al.*;
  - citas a Auad y de Jong en Trabajo a futuro.
- [x] Regla de la plantilla: 13 de 20 referencias son de 2021 o después (65 %). La bibliografía se reordenó por primera cita, y cada referencia se cita.
- El artículo sigue en **10 páginas**, con ~23 pt (~2 líneas) libres en la última. No hubo que recortar. Para R1.2 y R1.3 se aprobaron estos recortes: compactar el texto (los pasos de RH, el párrafo de la Fig. 2 y Trabajo a futuro) y reducir la altura de la Fig. 2.

---

## Cierre

- [ ] Compilar las dos versiones (ciega y `_autores`): de 7 a 10 páginas, sin errores ni referencias rotas.
- [ ] Revisar el anonimato de la versión ciega: sin nombre, correo ni institución, sin `/Author` en el PDF y con el enlace anónimo del repositorio.
- [ ] Verificar en línea las referencias nuevas.
- [ ] Redactar la **carta de respuesta a los revisores**: cada comentario, qué se cambió y dónde (sección y página).
- [ ] Revisar si algún cambio debe reflejarse también en la tesis (por ejemplo, la URL de Reyes, que ya se corrigió).
- [ ] Hacer el commit. El push lo hace Alan con GitHub Desktop.
- [ ] Subir a la plataforma RIIM el PDF ciego y la carta antes del 27 de noviembre.

## Orden sugerido

1. R1.4 y R2.1: cambios de texto rápidos.
2. R1.1: tabla con las dos configuraciones y su interpretación.
3. R2.2: búsqueda bibliográfica y párrafo de antecedentes.
4. R1.3: párrafo sobre los datos sintéticos.
5. R1.2: repositorio anónimo y README.
6. R1.5 y cierre: revisión final, carta y envío.
