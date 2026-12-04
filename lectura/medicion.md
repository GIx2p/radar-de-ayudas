# Medición del acierto del lector automático (H5)

Medido el 2026-12-04 (método en `METODO.md`, sección 7, punto 5). Un lector automático lee de una sola vez la norma de cada ficha cerrada, sin ver la ficha, y saca el filtro preliminar con las etiquetas del libro de códigos, el importe, el plazo y el territorio. Después `lector/comparar.py` lo compara con la hoja de respuestas (`lector/respuestas.json`, sacada de la parte 5 del libro de códigos) y Claude revisa a mano cada caso grave.

- **Instrucciones del lector:** `lector/instrucciones.md`, versión 3.
- **Modelos:** Claude Haiku (el más barato) y Claude Sonnet (el intermedio), como subagentes de Claude Code con la suscripción de Gigi, uno por ficha. Cada subagente solo leía las instrucciones, el nombre de la ayuda y el texto de la norma: ni las fichas, ni la hoja de respuestas, ni internet.
- **Fichas medidas:** 27 de las 28 de la primera muestra. **La M03 queda fuera:** la página del boletín de Cataluña (DOGC) carga el texto con JavaScript y no se pudo bajar el texto completo de la norma para dárselo al lector.

## Qué se cuenta

| Cuenta | Qué es |
| --- | --- |
| **Esconde** | Una vía de la hoja que ninguna vía del lector deja pasar: la ayuda se escondería a una familia que puede pedirla. Es lo más grave |
| **De más** | Una vía del lector que deja pasar a familias que la hoja no deja pasar: ruido |
| **Territorio** | Ámbito, lugar o excepciones distintos |
| **Importe** | No aparece al menos la mitad de las cifras clave (las fichas sin cifras clave no se puntúan: M15, M27 y M28) |
| **Plazo** | El tipo de plazo no es uno de los aceptados |
| **Cómo se obtiene** | Por derecho o concurrencia competitiva (en M08, M09, M10 y M12 no se puntúa: la ficha solo da lo que dice la BDNS) |
| **Ingresos** (aparte) | No ve el límite de ingresos, lo inventa o usa otra medida. Se cuenta aparte porque hoy los ingresos no filtran |

## Resultado

### Cuentas automáticas (`comparar.py`)

| Cuenta | Haiku | Sonnet |
| --- | --- | --- |
| Esconde | 8 (en 4 fichas) | 5 (en 3 fichas) |
| De más | 9 (en 5 fichas) | 2 (en 2 fichas) |
| Territorio | 0 | 0 |
| Importe | 0 | 0 |
| Plazo | 0 | 0 |
| Cómo se obtiene | 0 | 2 |
| Ingresos (aparte) | 2 | 1 |

### Después de revisar cada caso a mano

| Cuenta | Haiku | Sonnet |
| --- | --- | --- |
| Esconde, error real | **5** (M26: 3; M27: 2) | **3** (M24: 1; M26: 2) |
| Esconde, discutible | 2 (M02) | 2 (M02) |
| Esconde, diferencia de diseño | 1 (M28) | 0 |
| De más, error real | 7 (M04: 1; M18: 1; M24: 1; M45: 4) | 1 (M06) |
| De más, no es error | 2 (M09) | 1 (M09) |
| Cómo se obtiene, error real | 0 | 2 (M04, M05) |
| Ingresos, discutible | 2 (M15, M26) | 1 (M26) |

**Fichas sin ningún error real** (sin contar las discutibles): Haiku, 21 de 27; Sonnet, 22 de 27. Solo en el filtro preliminar: Haiku, 21; Sonnet, 24 (sus otros dos fallos, en la M04 y la M05, son de cómo se obtiene).

### Por ficha (cuentas automáticas: esconde / de más; y los demás fallos)

| Ficha | Haiku | Sonnet |
| --- | --- | --- |
| M01 | 0 / 0 | 0 / 0 |
| M02 | 2 / 0 | 2 / 0 |
| M04 | 0 / 1 | 0 / 0; cómo se obtiene |
| M05 | 0 / 0 | 0 / 0; cómo se obtiene |
| M06 | 0 / 0 | 0 / 1 |
| M07 | 0 / 0 | 0 / 0 |
| M08 | 0 / 0 | 0 / 0 |
| M09 | 0 / 2 | 0 / 1 |
| M10 | 0 / 0 | 0 / 0 |
| M12 | 0 / 0 | 0 / 0 |
| M13 | 0 / 0 | 0 / 0 |
| M14 | 0 / 0 | 0 / 0 |
| M15 | 0 / 0; ingresos | 0 / 0 |
| M17 | 0 / 0 | 0 / 0 |
| M18 | 0 / 1 | 0 / 0 |
| M19 | 0 / 0 | 0 / 0 |
| M20 | 0 / 0 | 0 / 0 |
| M21 | 0 / 0 | 0 / 0 |
| M24 | 0 / 1 | 1 / 0 |
| M25 | 0 / 0 | 0 / 0 |
| M26 | 3 / 0; ingresos | 2 / 0; ingresos |
| M27 | 2 / 0 | 0 / 0 |
| M28 | 1 / 0 | 0 / 0 |
| M30 | 0 / 0 | 0 / 0 |
| M31 | 0 / 0 | 0 / 0 |
| M45 | 0 / 4 | 0 / 0 |
| M47 | 0 / 0 | 0 / 0 |

## Los casos graves, uno a uno

**Esconde:**
- **M26, deducción por descendientes de Bizkaia (los dos modelos; error real).** La hoja tiene cuatro vías: descendiente de 30 años o menos, o con discapacidad, o en dependencia (a cualquier edad), o en acogimiento. Haiku solo saca la de la edad; Sonnet, la edad y el acogimiento. A una familia con un hijo de más de 30 años con discapacidad se le escondería la deducción.
- **M27, reducción de jornada (Haiku; error real).** Haiku liga la enfermedad grave del menor a límites de edad y la dependencia solo al grado III con enfermedad. Se esconden las vías de la dependencia en cualquier grado (cuidado de un familiar) y de la enfermedad grave sin más. Sonnet la saca bien.
- **M24, deducción por nacimiento o adopción de Cataluña (Sonnet; error real).** Sonnet pone "menor de 1 año", y la hoja, nacido en el año en curso o el anterior, porque la deducción se aplica en la declaración del año siguiente. A una familia que hace la declaración con un hijo que ya ha cumplido un año se le escondería.
- **M02, alumnado con necesidad específica de apoyo educativo (los dos modelos; discutible).** Los dos lectores exigen ser estudiante en todas las vías. La norma exige estar escolarizado, así que la lectura es defendible, pero la hoja no lo exige porque el perfil puede no tener marcada esa situación. Se decide en el H6.
- **M28, permiso parental (Haiku; diferencia de diseño).** Haiku pide el acogimiento junto con la edad de menos de 8 años, que es lo que dice la norma. La hoja deja pasar el acogimiento solo, por criterio generoso. No es un error de lectura.

**De más:**
- **M45, empleados de hogar de Madrid (Haiku, 4):** se olvida en las cuatro vías de que hace falta tener empleado o empleada del hogar.
- **M18 y M24 (Haiku):** deja las vías vacías, y una ficha sin vías sale a todas las familias.
- **M04 (Haiku):** "hasta 35 años" sin el mínimo de 18.
- **M06 (Sonnet):** añade una vía "menor de 18 años" que la norma no da.
- **M09 (los dos; no es error):** sacan la orfandad absoluta como vía alternativa a la mayoría de edad. El libro de códigos la recoge así en la etiqueta `orfandad`, aunque la hoja de la M09 no la tiene. Además, Haiku escribe "mayor de edad" en lugar de "18 años o más" y el programa no lo entiende: es un fallo de formato, no de contenido.

**Cómo se obtiene (Sonnet):** en la M04 y la M05 pone "concurrencia competitiva". La M04 es de mera concurrencia de requisitos y la M05, según su convocatoria, de concurrencia no competitiva (la BDNS dice competitiva; manda la convocatoria).

**Ingresos (discutible):** en la M15 y la M26 los lectores ven un límite de rentas del propio hijo y lo ponen como límite de ingresos. El libro de códigos lleva las rentas de cada persona al hueco "ingresos o rentas de cada persona", no a la etiqueta `ingresos`. La lectura es correcta; lo que no coincide es dónde se anota.

## Qué se concluye

- **Sonnet acierta más que Haiku:** esconde 3 frente a 5 en errores reales, y mete mucho menos ruido (1 frente a 7). Haiku falla sobre todo por omisión: vías vacías o condiciones que se olvida.
- **Ningún modelo falla en territorio ni en importe**, y los dos sacan bien el plazo con la hoja corregida.
- **El error que se repite en los dos es la M26:** una deducción con varias vías alternativas en la misma frase. Es el tipo de norma que más vigilancia pide en el H7.
- **Coste:** las 10 lecturas de Sonnet relanzadas el 2026-12-04 gastaron unos 1,1 millones de tokens, unos 111.000 por ficha (lo dice Claude Code al terminar cada subagente). El de Haiku no se anotó. Con estos datos, el H6 estima el coste del H7.
- **Avisos sobre la lectura de Sonnet:** en dos fichas el lector dice que no leyó entera la norma: la L15 (M01) se saltó los artículos de control y reintegro y los de tramitación y pago, y la L20 (M05) no leyó los formularios de los anexos. Ninguna de las dos partes cambia el filtro preliminar, y las dos fichas salen sin errores; pero en el H7 hará falta partir las normas largas.

## Cambios de método durante la medición

- **De la versión 1 a la 2 de las instrucciones:** Haiku dejaba las vías vacías cuando la ayuda depende de un nacimiento o una adopción. Se añadió la regla 8: los hechos con fecha que el perfil aproxima con la fecha de nacimiento van como `edad` o `acogimiento`, y la residencia como `territorio`.
- **De la versión 2 a la 3:** las normas que regulan varias ayudas (M21, M27 y M31) hacían que el lector sacara vías de las otras. Se añadió `ayuda.txt`, con el nombre de la ayuda que hay que sacar.
- **Entrada de la M25:** se le daba el artículo 5 entero de la ley gallega; se recortó a su apartado Siete, que es la deducción de la ficha.
- **Correcciones de la hoja de respuestas** (errores de la hoja, no del lector), antes de las cuentas finales: M04, M08 y M45, que ahora acepta "mientras quede crédito" como plazo, porque la norma reparte hasta agotar el crédito y así lo manda el libro de códigos en la etiqueta `plazo`.
- Solo cuentan las salidas de la versión 3. Las de las versiones anteriores no se usan.

## Errores de la primera versión de cada ficha

Lo que encontró la revisión externa (ChatGPT) en la primera versión de cada ficha, sacado del historial de las fichas y de las conversaciones guardadas. "Ciertas" son las objeciones que Claude comprobó contra la norma. La separación entre errores importantes y menores se fijó el 2026-12-03, así que de las fichas anteriores no se puede dar con seguridad; donde hay cifra, "importantes según el revisor" es lo que marcó ChatGPT, sin comprobar.

| Ficha | Objeciones del informe | Importantes según el revisor | Ciertas |
| --- | --- | --- | --- |
| M01 | 7 | 4 | no consta |
| M02 | 3 | 3 | 3 |
| M03 | 2 | 0 | 0 (cerrada en la versión 1) |
| M04 | 5 | 4 | no consta |
| M05 | 1 | 0 | 0 (cerrada en la versión 1) |
| M06 | 6 | no consta | 3, menores |
| M07 | no consta | no consta | 2 |
| M08 | no consta | no consta | 1 |
| M09 | 4 | 2 | 1 |
| M10 | 7 | no consta | 5, menores |
| M12 | no consta | no consta | 5 |
| M13 | 30 | 22 | 30 |
| M14 | 10 | 8 | 5 |
| M15 | 6 | 5 | 6 |
| M17 | 17 | 14 | 16 |
| M18 | 13 | 0 | 12 |
| M19 | 7 | 0 | 5 |
| M21 | 10 | 4 | 8 |

**De las fichas de octubre no hay informes de la versión 1 guardados:** M20, M24, M25, M26, M27, M28, M30, M31, M45 y M47 se rehicieron con las reglas nuevas y sus primeras revisiones no están en las conversaciones conservadas.

**Lo que se ve:** las fichas largas (M13, M17, M18) traían muchas precisiones en la primera versión, casi todas de resúmenes que perdían una condición (regla R10). En las fichas cortas de convocatoria (M03, M05 a M10) la primera versión traía pocas o ninguna.
