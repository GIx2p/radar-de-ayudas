# Medición del acierto del lector automático (H5)

Primera medición, el 2026-12-04; la segunda, con las instrucciones en su versión 4, está al final («Segunda medición»). Método en `METODO.md`, sección 7, punto 5. Un lector automático lee de una sola vez la norma de cada ficha cerrada, sin ver la ficha, y saca el filtro preliminar con las etiquetas del libro de códigos, el importe, el plazo y el territorio. Después `lector/comparar.py` lo compara con la hoja de respuestas (`lector/respuestas.json`, sacada de la parte 5 del libro de códigos) y Claude revisa a mano cada caso grave.

- **Instrucciones del lector:** `lector/instrucciones.md`, versión 3 (las versiones siguientes están en «Segunda medición»).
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
- **M26, deducción por descendientes de Bizkaia (los dos modelos; error real).** La hoja tiene cuatro vías: descendiente de 30 años o menos, o con discapacidad, o en dependencia (a cualquier edad), o en acogimiento. Haiku solo saca la de la edad; Sonnet, la edad y el acogimiento. A una familia con un hijo de más de 30 años con discapacidad se le escondería la deducción. *Nota del 2027-01-01:* las vías de la discapacidad y de la dependencia están en el artículo 82, que no se les dio a los lectores; esas dos omisiones, en los dos modelos, vienen del texto de entrada y no solo del lector. Sin contarlas, Sonnet sigue escondiendo menos que Haiku.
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

## Segunda medición: instrucciones versión 4 (2027-01-01)

Lo pide el cierre del H5 (`PROYECTO.md`, sección 8, decisión del 2026-12-11).

- **Instrucciones del lector:** `lector/instrucciones.md`, versión 4, con el libro de códigos ampliado y lo aprendido en la segunda muestra y en el repaso final del filtro preliminar.
- **Modelo:** solo Claude Sonnet, en las mismas condiciones que la primera medición: un subagente por ficha, que solo leía las instrucciones, el nombre de la ayuda y el texto de la norma.
- **Fichas medidas:** las 9 de la segunda muestra (M35, M36, M38, M42, M43, M46, M48, M50 y M51) y, como control, las 6 en que Sonnet falló en la primera medición (M02, M04, M05, M06, M24 y M26), con la misma norma que entonces. La norma de la M46 se volvió a bajar del BOCM el 2026-12-12, porque no estaba guardada; coincide con los artículos pegados en sus dos prompts de revisión.
- **Hoja de respuestas:** `lector/respuestas.json`, puesta al día el 2026-12-12 con el repaso final. En la M06 y la M24 la respuesta cambió desde la primera medición.
- **Aviso:** las reglas nuevas salen de las revisiones de estas mismas fichas, así que el resultado es optimista: mide si el lector aplica las reglas, no cómo lee una norma que nadie ha revisado. Las instrucciones usan ejemplos genéricos, no los de las fichas. La prueba de verdad llegará en el H7.

### Cuentas automáticas (`comparar.py`)

| Cuenta | Sonnet, versión 4 (15 fichas) |
| --- | --- |
| Esconde | 5 (en 2 fichas: M02, 3; M26, 2) |
| De más | 0 |
| Territorio | 0 |
| Importe | 0 |
| Plazo | 1 (M50) |
| Cómo se obtiene | 0 |
| Tipo | 1 (M48) |
| Ingresos (aparte) | 0 |

### Después de revisar cada caso a mano

| Cuenta | Sonnet, versión 4 |
| --- | --- |
| Esconde, error real | **1** (M02) |
| Esconde, por la norma que se dio al lector | 1 (M26) |
| Esconde, discutible | 3 (M02: 2; M26: 1) |
| De más | 0 |
| Plazo, no es error | 1 (M50) |
| Tipo, probable error de la hoja | 1 (M48) |

**Fichas sin ningún error real:** 14 de 15, todas menos la M02. Las 9 de la segunda muestra salen sin errores reales.

### Los casos, uno a uno

- **M02, alumnado con necesidad específica de apoyo educativo.** Dos de los tres casos son los mismos discutibles de la primera medición: el lector exige ser estudiante en todas las vías, porque la norma exige estar escolarizado, y no saca la vía de la edad (menor de edad) que la hoja pone por los grupos que el perfil no recoge. El tercero es un **error real nuevo, causado por la versión 4**: el lector pone el trastorno del espectro autista y los trastornos graves de conducta o de la comunicación en la etiqueta `salud`, "como interpretación". La versión 4 define `salud` como "Algún miembro con una enfermedad grave o con alteraciones en el desarrollo", y eso lo invita. El libro de códigos los tiene como hueco («necesidades educativas sin certificado de discapacidad»): con la regla 3, esas vías se quedarían en `estudiante`. En cambio, la vía de las altas capacidades con `6 años o más` sí sale de la norma: "Tener cumplidos seis años de edad a 31 de diciembre de 2026" (artículo 3.2).
- **M26, deducción por descendientes de Bizkaia.** Faltan dos de las cuatro vías. La de la **dependencia** no se puede sacar del texto que se le dio: el artículo 79.3.a remite a "la deducción contemplada en el artículo 82", y el texto dado al lector no trae ese artículo. El lector supuso discapacidad de cualquier grado y lo dijo en sus dudas. La del **acogimiento** sí está en el texto (artículo 79.6: se asimilan a los descendientes las personas vinculadas "por razón de tutela o acogimiento") y el lector no la saca. Es discutible, porque un menor acogido pasa igualmente por la vía de la edad (30 años o menos). El límite de rentas del descendiente, que en la primera medición se contó mal, ahora va bien a huecos.
- **M48, Ayudas Económicas Familiares de Sevilla (probable error de la hoja).** El lector dice `prestación` y la hoja, `subvención`. El propio acuerdo recuerda que la orden andaluza define estas ayudas "como prestación del Sistema Público de Servicios Sociales de Andalucía", así que la lectura tiene apoyo en la norma. La ficha la trata como subvención, por la convocatoria; pero el libro de códigos dice que manda la naturaleza legal, y en un caso igual, la M12, puso prestación. Se decide en el H7. Además, el lector marca como duda que las normas reparten por baremo y el extracto dice que no hay concurrencia competitiva; en esta ficha ese dato no puntúa.
- **M50, escoles bressol de Barcelona (no es error).** El lector pone el plazo como `por cada hecho` ("Con la signatura del full de matrícula", una vez por curso). La hoja acepta `permanente`, `matrícula` o `cada curso`, pero `matrícula` y `cada curso` no son tipos de la versión 4. El contenido es el mismo.

### Comparación con la primera medición (las 6 fichas de control)

| Ficha | Sonnet, versión 3 (2026-12-04) | Sonnet, versión 4 |
| --- | --- | --- |
| M02 | Esconde 2, discutibles | Esconde 3: los 2 discutibles de entonces y 1 error real nuevo |
| M04 | Cómo se obtiene, error | Sin errores |
| M05 | Cómo se obtiene, error | Sin errores |
| M06 | De más 1 (una vía «menor de 18 años» que la norma no da) | Sin errores |
| M24 | Esconde 1, error real («menor de 1 año») | Sin errores (sale a todos los de Cataluña) |
| M26 | Esconde 2, contados como error real (por el artículo 82, que tampoco se dio); ingresos, discutible | Esconde 2: 1 por la norma que se dio al lector y 1 discutible; ingresos, bien |

### Qué se concluye

- **Se corrigen los fallos que tenían regla nueva:** cómo se obtiene (M04 y M05), la vía que la norma no da (M06), la adopción sin edad (M24) y las rentas del descendiente (M26).
- **Queda un error real, y lo causa la versión 4:** la definición de `salud`, que lleva al lector a poner en esa etiqueta condiciones que el perfil no recoge.
- **La M26 enseña un límite de la entrada:** si la norma remite a otro artículo que cambia quién tiene derecho, el lector necesita también ese artículo. En el H7 hay que dárselo (regla R1).
- **Coste:** las 15 lecturas gastaron unos 1,46 millones de tokens, unos 97.000 por ficha (lo dice Claude Code al terminar cada subagente; en la primera medición fueron unos 111.000). No es el tamaño de la norma: unos 58.000 los carga Claude Code antes de leer nada. El resto, unos 39.000, son las instrucciones, la norma y la respuesta; la norma media tiene unos 25.000 (estimación).
- **Los 15 lectores dicen que leyeron entero el texto que se les dio.** El de la M46 no es el decreto completo: trae los artículos 1 a 3 y 25 a 36 y las disposiciones, los que usa la ficha.
- **Observación menor, que no se puntúa:** en la M06, la fecha del plazo que da el lector no es la última (el 30-11-2026, según la ficha), aunque el texto del plazo sí trae los dos casos.

### Corrección de la etiqueta `salud` (versión 4.1, 2027-01-01)

Con la orden de Gigi, la etiqueta `salud` de las instrucciones se dejó solo para "una enfermedad grave", y se añadió que los trastornos y las necesidades educativas sin certificado de discapacidad no están en el perfil. Se volvió a lanzar el lector Sonnet solo con la M02, con la misma norma; gastó unos 114.000 tokens.

- **Resultado:** ya no usa `salud`. El programa sigue contando 3 «esconde», pero **ninguno es un error real**. Dos son los discutibles de siempre: exige ser estudiante en todas las vías y no saca la vía de la edad (menor de edad). El tercero es nuevo y no es un error del lector: en las vías de los trastornos graves y del TEA, el lector pide "Tener cumplidos dos años de edad a 31 de diciembre de 2025" (artículo 2.A.1), y la hoja no pone esa edad. La excepción para los menores de dos años vale solo "por razón de las características de la discapacidad", y el lector la aplica bien a la vía de la discapacidad.
- **Alcance:** con la versión 4.1 solo se volvió a leer la M02, que queda sin errores reales. Las otras 14 se leyeron con la versión 4; no se ha comprobado que den lo mismo.
- **Fallo de esta versión:** al corregir `salud` se quitaron también las «alteraciones en el desarrollo o riesgo de discapacidad», que el libro de códigos tiene en esa etiqueta (M46). Se arregla en la versión 4.2.

### Versión 4.2 (2027-01-01)

Al comparar las instrucciones enteras con el libro de códigos salieron, además de `salud`, otras diferencias. La versión 4.2 las corrige:
- `salud` vuelve a incluir las alteraciones en el desarrollo y el riesgo de discapacidad, con las palabras de la norma, y sigue dejando fuera los trastornos y las necesidades educativas.
- `empleados del hogar` destaca y no limita cuando la ayuda es por contratar (M45).
- En la declaración de la renta, la edad cuenta a 31 de diciembre del año en curso o del anterior (M25).
- En los impuestos forales, la da la comunidad autónoma (M26; este dato no lo mide `comparar.py` y no se ha vuelto a leer la ficha).

Se lanzó Sonnet, en las mismas condiciones, con cuatro fichas: la M02, la M46, la M45 y la M25. Las dos últimas no se habían medido con la versión 4. Gastó unos 380.000 tokens.

| Ficha | `comparar.py` | Después de revisarlo a mano |
| --- | --- | --- |
| M02 | Esconde 3 | Los mismos de la versión 4.1: 2 discutibles y 1 que no es error. El TEA y los trastornos graves van a `huecos` |
| M25 | Esconde 1, de más 1 | No es error, es el formato: «hasta 35 años, incluidos», a 31 de diciembre del año en curso o del anterior, es la misma fecha de nacimiento de la hoja (1-1-1990 o después) |
| M45 | Esconde 2, de más 2 | No es error, es el formato: «menor de 13» y «menor de 19 años» a 31 de diciembre del año anterior son las fechas de la hoja (1-1-2013 y 1-1-2007 o después). `empleados del hogar` va a `destacan` |
| M46 | Sin fallos | `salud`, `discapacidad` y `dependencia` van a `destacan`, como en el libro |

- **Resultado: ningún error real en las cuatro fichas.**
- **Alcance:** entre las versiones 4 y 4.2 se han medido 17 fichas. Las otras 13 se leyeron solo con la versión 4. Sigue valiendo el aviso de arriba: es un resultado optimista.
