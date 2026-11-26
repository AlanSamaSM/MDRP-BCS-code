# Registro de cambios para la carta de respuesta (borrador)

**Artículo:** "Last-mile logistics on real road networks: a reproducible MDRP in La Paz, B.C.S."
**Segunda iteración:** entrega el 27 de noviembre de 2026

Aquí se registra cada cambio conforme se hace. Al final, con este registro se redacta la carta formal: un agradecimiento, y para cada comentario la respuesta y la ubicación del cambio.

Cada entrada tiene estos campos:
- **Estado:** pendiente, en curso o hecho.
- **Comentario:** el resumen de lo que pide el revisor.
- **Respuesta:** la idea central que se le contesta.
- **Cambios:** qué se modificó y dónde (sección, tabla o figura).
- **Notas:** detalles útiles para la carta o para defender el cambio.

---

## Revisor 1

### R1.1 Sesgo en la simulación (orden de las fases por época)
- **Estado:** hecho (24-nov-2026)
- **Comentario:** el orden de procesamiento de las épocas afecta de forma desigual a las políticas; en S2 la mejora de RH baja de 36.8 % a 14.6 %. Se pide justificar qué configuración representa mejor el sistema y cómo afecta la interpretación.
- **Respuesta:**
  - El orden inverso (registrar las rutas terminadas y luego asignar) es el que mejor representa la operación, por tres razones:
    - cada decisión usa el estado actualizado al instante de la época;
    - la única espera es la propia época (0–5 min), que es inherente al despacho por épocas;
    - el tiempo mínimo entre el fin de un viaje y la siguiente recolección baja de 8.4–8.9 min a 3.3–5.0 min, lo que corresponde al regreso al restaurante.
  - La configuración base agrega una época de espera por viaje. Como FCFS hace un viaje por pedido, esa espera favorece a RH, así que la base es una **cota superior** de la ventaja de RH.
  - Lo que se mantiene en las dos configuraciones: FCFS gana en S1 y RH en S2–S4, en CtD y SLA, en las 10 semillas (p = 0.002), y el cambio de política sigue entre ρ = 18 y ρ = 26 pedidos por repartidor. Lo que cambia es la magnitud.
  - La base se conserva como principal porque los controles de la red vial se corrieron con ella, y así el efecto de la red se compara con la misma configuración.
- **Cambios:**
  - *Resultados:* nueva subsección "Sensibilidad al orden de las fases de cada época", con la justificación y la interpretación.
  - *Nueva Tabla 4:* ΔCtD (%), ΔSLA (pp) y semillas ganadas en las dos configuraciones, S1–S4.
  - *Limitaciones:* el párrafo sobre el reloj quedó en una frase que remite a la Tabla 4, con el matiz de que un FCFS continuo, sin épocas, no tendría esa espera, así que la ventaja real de RH podría ser algo menor.
  - *Conclusiones:* "FCFS entrega antes que RH (entre 1.4 y 6.8 min, según el orden de las fases)" y una oración nueva sobre lo que se mantiene en las dos configuraciones.
  - *Resumen y Abstract:* se quitaron las cifras que dependen de la configuración ("FCFS entrega antes"; "hasta en 63–67 %").
  - *Metodología:* sin cambios.
- **Notas:**
  - El revisor cita 14.6 % y el artículo ahora dice 14.8 %. 14.6 % es el promedio de los porcentajes por semilla, como se calculó en la versión anterior. 14.8 % se calcula sobre los CtD promedio, igual que la Tabla 2. Se unificó el cálculo para que todas las tablas sean consistentes, y conviene explicarlo en la carta para que no parezca un error.
  - Datos: `results/experiments/20261024_updfirst_osrm/experiment_comparison.csv`, frente a `20261023_233115_osrm` para la base.
  - El artículo pasó de 9 a 10 páginas.

### R1.2 Reproducibilidad (repositorio)
- **Estado:** pendiente
- **Comentario:** no hay enlace al repositorio ni a los recursos para ejecutar el simulador; se pide el código, las instrucciones de instalación, las configuraciones y los archivos para regenerar los resultados.
- **Respuesta:**
- **Cambios:**
- **Notas:** cuidar el anonimato (enlace anónimo durante la revisión) y actualizar el README.

### R1.3 Justificación de los datos sintéticos
- **Estado:** hecho (26-nov-2026)
- **Comentario:** los parámetros de demanda, preparación y distribución espacial no están calibrados con La Paz; se pide justificarlos y explicar cómo influyen en la representatividad y la generalización.
- **Respuesta:**
  - Se acepta la observación. Los supuestos se justifican por la falta de una fuente pública de datos de entregas de comida en La Paz. Ahora cada uno tiene en el texto su razón y lo que produce en las instancias:
    - **Demanda:** de LaDe (paquetería) se toman la ventana y la hora de los picos, 9:00 y 17:00. No son horas de comida, pero no alteran los resultados, porque el simulador no depende de la hora. Los demás parámetros son supuestos y hacen que la hora pico reciba casi el doble del promedio horario.
    - **Preparación:** se supone corta, poco variable e igual en todos los restaurantes. El 95 % de las órdenes está lista en 17 min.
    - **Ubicación:** es uniforme porque no hay datos de dónde se concentran los pedidos. Los 25 restaurantes son el número de establecimientos de un extracto de OpenStreetMap, y la distancia restaurante–cliente es de unos 2 km o más (2.4 km en promedio).
  - **Influencia.** No se evaluó en este estudio. Lo que sí se indica es en qué dirección movería cada supuesto el intervalo de cambio de política:
    - picos más altos lo bajan a un ρ menor, porque la flota es fija;
    - más restaurantes lo suben, porque RH solo agrupa órdenes del mismo restaurante;
    - una preparación más variable reduce la ventaja de RH, porque cada agrupamiento espera a su última orden.
  - **Generalización.** Los resultados comparan las políticas según la carga por repartidor y no predicen tiempos de entrega reales. El sentido del resultado (coordinar conviene con la flota saturada) debería mantenerse, y la calibración con datos locales es la primera línea de trabajo a futuro.
- **Cambios:**
  - *Metodología, Generación de instancias:* se reescribió el párrafo con la justificación de cada supuesto.
  - *Resultados, Limitaciones:* párrafo nuevo sobre la influencia de los supuestos y el alcance de los resultados.
  - Para seguir en 10 páginas se compactó la redacción en otras partes: los pasos de RH, el párrafo y la altura de la Fig. 2, Trabajo a futuro, Reproducibilidad y la última frase de Conclusiones. No se quitó ningún resultado.
- **Notas:**
  - Las cifras nuevas (176 frente a 93 pedidos/h, P95 de 17 min, 2.4 y 4.2 km) se calcularon sobre los 10 CSV de `data/`.
  - Se corrigió "entre 2 y 5 km": el tope de 5 km nunca opera en un polígono de 4.6 km de diámetro. La tesis dice lo mismo ([tesisss.tex:1893](../../docs/tesisss.tex#L1893)) y conviene alinearla en el cierre.

### R1.4 Nivel de saturación (umbral de 26)
- **Estado:** hecho (26-nov-2026)
- **Comentario:** solo hay cuatro escenarios; se pide no presentar 26 como un umbral definitivo y precisar que el cambio de política ocurre dentro del intervalo evaluado.
- **Respuesta:**
  - Se acepta la observación. Con cuatro niveles de saturación (ρ = 18, 26, 35 y 52 pedidos por repartidor), lo único que se puede afirmar es que el cambio de política ocurre **entre ρ = 18 y ρ = 26**. El punto exacto no se determina porque no se evaluaron niveles intermedios.
  - El valor de 26 ya no aparece como umbral. Se presenta como el primer nivel evaluado en el que RH gana en todas las instancias, y en todo el texto se habla de un intervalo y no de un punto.
- **Cambios:**
  - *Resumen y Abstract:* antes decían "con 26 o más pedidos por repartidor, RH reduce…". Ahora dicen: "Con 18 pedidos por repartidor en la jornada, FCFS entrega antes; desde 26, RH reduce el tiempo de entrega en todas las instancias (hasta 63–67 %), y el cambio ocurre entre ambos niveles." En inglés: "…and the policy switch lies between these two levels."
  - *Introducción, PI1:* "a partir de qué nivel cambia la política más conveniente" → "entre qué niveles cambia la política más conveniente".
  - *Introducción, contribución (i):* "que ubica el punto a partir del cual coordinar compensa" → "que acota el intervalo de saturación en el que coordinar empieza a compensar".
  - *Resultados (párrafo de la Fig. 3):* se agregó que el cruce de las curvas de CtD ocurre entre ρ = 18 y ρ = 26, y que "el punto exacto no se determina, porque no se evaluaron niveles intermedios".
  - *Conclusiones:* "El cambio de política ocurre entre 18 y 26 pedidos por repartidor; como no se evaluaron niveles intermedios, este intervalo no debe leerse como un umbral preciso."
- **Notas:**
  - En Trabajo a futuro ya se proponía "explorar valores de ρ entre 18 y 26 para ubicar con precisión el punto de cruce", así que la carta puede remitir ahí como el paso que responde a esta limitación.
  - Este cambio va junto con R1.1: el cruce sigue en el mismo intervalo con los dos órdenes de fases (Tabla 4), lo que refuerza que el intervalo es robusto aunque su punto exacto no se conozca.
  - Resumen: 149 palabras, y para no pasar de 150 se quitó "de política" en "el cambio ocurre". Abstract: 141 palabras.

### R1.5 Presentación del manuscrito
- **Estado:** pendiente
- **Comentario:** revisión final de redacción, notación, consistencia de términos y legibilidad de tablas y figuras.
- **Respuesta:**
- **Cambios:**
- **Notas:**

---

## Revisor 2

### R2.1 Alcance de las conclusiones
- **Estado:** hecho (26-nov-2026)
- **Comentario:** los resultados son de simulación (sin congestión, sin variación real de la preparación ni demanda local); se pide distinguir los resultados experimentales de las recomendaciones para operaciones reales.
- **Respuesta:**
  - Se acepta la observación. Las Conclusiones se reorganizaron en dos párrafos que separan lo observado de lo que podría implicar.
    - **(a) Lo que se observó en la simulación:**
      - en qué niveles gana cada política;
      - que el cambio ocurre entre 18 y 26 pedidos por repartidor;
      - que los resultados se mantienen con los dos órdenes de fases;
      - el efecto de la red vial.
    - **(b) Lo que implicaría para una operación real:** se redacta en condicional. Los resultados "sugieren, sin constituir todavía una recomendación" que la decisión de coordinar *podría* tomarse en función de la carga por repartidor.
  - Se dice de forma explícita que llevar los resultados a la práctica requiere calibrar el modelo con la **demanda local**, los **tiempos de preparación reales** y la **congestión**, porque nada de eso se representó en el estudio.
- **Cambios:**
  - *Conclusiones, párrafo 1:* "En las instancias evaluadas" → "En las instancias simuladas". El efecto de la red vial (trayectos 38 % más largos, subestimación con el modelo euclidiano) pasó a este párrafo, junto con los demás resultados observados.
  - *Conclusiones, párrafo 2 (nuevo):* sobre las implicaciones para una operación real, en condicional y con lo que no se modeló. Antes se afirmaba "Para un operador, esto sugiere que la decisión de coordinar **debe** tomarse…"; ahora dice "estos resultados sugieren, sin constituir todavía una recomendación, que la decisión de coordinar **podría** tomarse…".
  - *Introducción, último párrafo:* "caracterizar cuándo conviene coordinar en un entorno realista" → "…en un entorno **simulado** realista".
  - *Resumen y Abstract:* revisados. Solo reportan resultados ("FCFS entrega antes", "RH reduce el tiempo de entrega") y no hacen recomendaciones operativas, así que no se cambiaron por R2.1.
- **Notas:**
  - La frase sobre reproducibilidad ("accesible para operadores y desarrolladores de ciudades medias…") se dejó igual, porque describe la herramienta y no recomienda una política.
  - En Limitaciones ya se dice que la demanda es sintética y que no se modela la congestión. En la carta se puede mencionar que las Conclusiones ahora remiten a esas mismas limitaciones.
  - El artículo sigue en 10 páginas.

### R2.2 Originalidad y antecedentes
- **Estado:** hecho (26-nov-2026)
- **Comentario:** se pide fortalecer el estado del arte, precisar las aportaciones propias frente a métodos previos e incorporar trabajos recientes.
- **Respuesta:**
  - Se acepta la observación. Se agregaron cinco trabajos de 2022–2026, que ahora sirven tanto para los antecedentes como para interpretar los resultados:
    - una revisión sistemática de modelos de decisión para plataformas de entrega de comida [Ashraf y Bardhan, 2025];
    - dos artículos de *Transportation Science* con datos reales de Meituan: uno sobre la posposición estratégica de la asignación [Auad *et al.*, 2026] y otro con una heurística de agrupamiento y posposición evaluada en un simulador abierto [de Jong *et al.*, 2026];
    - una comparación, con simulación por agentes, entre una política miope y otras que reoptimizan, con distintos niveles de disponibilidad de repartidores [Simoni y Winkenbach, 2023];
    - el agrupamiento y la asignación sobre la red vial con datos reales [Joshi *et al.*, 2022].
  - Ahora se separa de forma explícita lo **previo**, que se toma de la literatura (la formulación del MDRP, FCFS y RH de Reyes *et al.*, *Contraction Hierarchies* y OSRM), de lo **propio**:
    - (i) la comparación pareada por nivel de saturación, con la prueba de robustez del orden de las fases;
    - (ii) la circuidad y los dos controles euclidianos;
    - (iii) el entorno abierto y reproducible aplicado a una ciudad media mexicana.
  - Ahora también se dice de forma explícita que el estudio no propone un algoritmo nuevo.
  - La diferencia con la literatura reciente: esos trabajos miden cuánto mejora una política coordinada a otra de referencia. Este trabajo busca **a partir de qué nivel de saturación deja de convenir la política reactiva**, en una ciudad media y sobre su red vial.
- **Cambios:**
  - *Introducción, párrafo 3 (antecedentes):* reescrito con los cinco trabajos nuevos. Ulmer y Hildebrandt quedaron en una sola oración, y el párrafo cierra con la brecha que atiende este trabajo.
  - *Introducción, último párrafo (contribuciones):* una oración nueva sobre lo previo, con las citas de Reyes, Geisberger y Luxen–Vetter. Las aportaciones (i)–(iii) ahora dicen "propias", y se les agregaron la prueba de robustez del orden de las fases y el caso de la ciudad media.
  - *Resultados, "Calidad de servicio…":* una oración nueva tras el cruce entre ρ = 18 y 26. El patrón concuerda con Auad *et al.*, donde la mayor mejora ocurre cuando escasean los repartidores; aquí, además, con flota holgada conviene la política reactiva.
  - *Trabajo a futuro:* la comparación con políticas anticipatorias basadas en aprendizaje automático ahora cita [Auad *et al.*; de Jong *et al.*].
  - *Referencias:* de 15 a 20, reordenadas por orden de primera cita (IEEE). Las de 2021 o después son 13 de 20 (65 %), así que se cumple la regla de la plantilla.
- **Notas:**
  - Los 20 DOI resuelven en doi.org, y los metadatos de las 5 referencias nuevas (autores, revista, volumen, páginas) se tomaron de Crossref el 26-nov. Auad *et al.* y de Jong *et al.* se publicaron en línea en 2026 y todavía no tienen volumen, así que se citan "en prensa". Antes de la versión final, revisar si ya lo tienen.
  - Cada afirmación sobre los trabajos nuevos sale de su resumen publicado. El texto completo de Simoni y Winkenbach no se pudo leer (ScienceDirect bloquea la descarga automática), así que no se afirma nada que el resumen no diga.
  - La brecha se redactó en positivo ("aquí interesa, en cambio…") para no afirmar qué no hicieron otros autores.
  - de Jong *et al.* también publican un simulador abierto del MDRP. Si el revisor pregunta, la diferencia es que aquí el entorno obtiene los tiempos de la red vial real con OSRM y que con dos controles euclidianos se aísla el efecto de la red.
  - El artículo sigue en 10 páginas, con ~2 líneas libres en la última. No hizo falta recortar nada.

---

## Cambios no solicitados (para mencionarlos en la carta si aplica)
- *Resumen, corrección de redacción (26-nov-2026):*
  - "deciden sin conocer los pedidos futuros, si asignan" → "deciden, sin conocer los pedidos futuros, si asignan", porque faltaba la coma de apertura del inciso;
  - "cuanto cambia la evaluación" → "cuánto cambia la evaluación", por el acento.
  - Son correcciones menores y no hace falta detallarlas en la carta; basta una mención general a "correcciones de redacción".
