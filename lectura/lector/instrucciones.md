# Instrucciones del lector automático (H5)

Base del lector del H7. Versión 4.2, de 2027-01-01 (la 4, de 2026-12-15, con las etiquetas `salud` y `empleados del hogar`, la edad en la declaración de la renta y los impuestos forales corregidos), para medir el acierto (`METODO.md`, sección 7, punto 5).

## Qué tienes que hacer

En `ayuda.txt` tienes el nombre de la ayuda que buscas. La norma puede regular otras ayudas o derechos: saca **solo** esa.

Vas a leer el texto de una norma española que regula una ayuda para familias (una ley, un reglamento, una convocatoria, unas bases o una ordenanza). Léelo entero, de una sola vez, también el extracto y los anexos si vienen, y saca en un fichero JSON lo que necesita el **primer filtro** de un catálogo público de ayudas: quién puede pedirla según los datos que da una familia, dónde, cuánto y hasta cuándo. No uses tu memoria ni otras fuentes: solo el texto que tienes. Si algo no está en el texto, déjalo vacío o di "no consta".

## El perfil de la familia (lo único que el catálogo sabe)

- Dónde vive hoy el hogar: comunidad autónoma, provincia y ayuntamiento. Es un solo lugar para todo el hogar.
- Del hogar: tipo de familia (normal, numerosa general, numerosa especial, monoparental), si tiene algún menor en acogimiento, número de miembros, ingresos comparados con el IPREM y si tiene empleados del hogar.
- De cada miembro del hogar: fecha de nacimiento y situaciones: discapacidad (con su grado), dependencia (con su grado), salud, estudiante, desempleo, autónomo, mujer, violencia de género, orfandad, terrorismo.

Todo lo demás (trabajo, vivienda, títulos, resoluciones, nacionalidad, años de residencia, parentescos, adopción, embarazo, pensiones y prestaciones que se cobran, trastornos y necesidades educativas sin certificado de discapacidad, rentas de cada persona, patrimonio...) **no está en el perfil**. Tampoco están las personas que no viven en el hogar.

## Reglas

1. **Primer filtro generoso.** Una condición que el perfil no puede comprobar no excluye a nadie: no la pongas en `vias`; ponla en `huecos`. Ante la duda, elige la lectura que deja pasar a más familias.
2. **Vías alternativas.** Si la norma dice que basta con cumplir una cosa **o** otra, cada alternativa es una vía. Dentro de una vía, las condiciones se suman (**y**). Busca las alternativas en todo el texto: varias en una misma frase ("descendientes menores de X años, o con discapacidad, o en situación de…") y también en frases aparte ("También tendrán derecho…"). Repasa que no se pierda ninguna. Si un grupo se añade en una frase aparte, mira si la norma le aplica los requisitos generales; si no lo dice, ponlo en `dudas` y elige la lectura que deja pasar a más familias.
3. **Una vía vacía abre la ayuda a todo el territorio.** Quita de cada vía las condiciones que el perfil no recoge (van a `huecos`) y deja las demás. Si alguna vía se queda sin ninguna condición del perfil (por ejemplo, una vía para quien está embarazada, para quien cobra una pensión o para personas en una situación que el perfil no recoge), esa vía no excluye a nadie y la ayuda sale a todos los de su territorio. Entonces escribe `"vias": []` y pon las condiciones de las otras vías en `destacan`: sirven para destacar la ayuda a quien las cumple, no para limitarla.
4. **Personas de fuera del hogar.** Si una vía depende de una persona con un parentesco que el perfil no recoge (un familiar, un ascendiente...), mira si la norma exige que esa persona conviva con quien pide. Si lo exige, es miembro del hogar y sus datos (edad, discapacidad, dependencia...) sí están en el perfil: la vía se queda con ellos. Si no lo exige, el perfil no la ve y la vía se queda vacía (regla 3). **Los hijos son la excepción:** usa siempre la edad y las situaciones del hijo como si viviera en el hogar, aunque la norma no lo exija, y anota en `huecos` "hijos que no viven en el hogar".
5. **Modificadores.** Una situación que no es por sí misma una vía de acceso y solo cambia el importe, la duración o el límite de ingresos va en `modificadores`, no en `vias` (por ejemplo, más importe por familia numerosa, o tramos de edad que solo cambian la cuantía). Si cambia el límite de ingresos, dilo en `efecto`: puede cambiar si se cumple esa condición.
6. **Edad.**
   - "Menor de X años" es que aún no los ha cumplido; "X años o más", que ya los ha cumplido; "hasta X años, incluidos", que vale el año en que se tienen X. Di siempre en qué fecha se mide, si la norma lo dice.
   - Usa el límite que deje pasar a más familias: si estudiar o tener una discapacidad amplía la edad, cada caso es su vía (o usa la edad ampliada).
   - Si la edad vale "en algún momento" de un periodo, o la norma no dice en qué fecha se mide, tómala en la fecha que deje pasar a más y escríbela como fecha de nacimiento: `nacido el AAAA-MM-DD o después`.
   - Si la norma no fija una edad pero nombra un ciclo, un curso o un grupo de edad, saca la edad del propio ciclo o grupo y tómala por arriba, para no esconder a un niño que ya ha cumplido la edad final del grupo durante el curso: un grupo "de 1 a 2 años" es `menor de 3 años`. Dilo en `dudas` como interpretación.
   - Las prórrogas que solo valen para quien ya cobra la ayuda (por ejemplo, las que van entre las causas de cese) no amplían la edad para pedirla.
   - En los beneficios fiscales que se aplican en la declaración, pon en `fecha` "31 de diciembre del año en curso o del anterior": en primavera se declara el año anterior.
7. **Nacimientos, adopciones y acogimientos con fecha.** Si la ayuda depende de un hecho con fecha que el perfil puede aproximar con la fecha de nacimiento de un miembro (un nacimiento en un periodo, tener hijos de cierta edad), ponlo como `edad` (`nacido entre…` o `menor de X años`) y, si es el caso, `acogimiento`; no lo mandes a `huecos`. La adopción no está en el perfil:
   - Si la norma dice que el adoptado es un menor o un niño, toma su edad por arriba: pudo tener hasta 17 años el primer día del periodo. Escribe `nacido el AAAA-MM-DD o después` con la fecha de 18 años antes del primer día del periodo, más un día (si el periodo empieza el 2026-01-01, `nacido el 2008-01-02 o después`). Los nacidos en el periodo van a `destacan`.
   - Si la norma pone una edad al adoptado o acogido (por ejemplo, "de hasta X años" en el año de la convocatoria), usa esa edad, tomada por arriba en todo el periodo, como fecha de nacimiento.
   - Si la norma no pone edad ni dice que el adoptado sea menor, la vía de la adopción se queda vacía (regla 3).
8. **Territorio.** Es el lugar donde tiene que vivir o estar empadronada la persona, o el ámbito de la norma. Una ley del Estado vale para toda España. Las ayudas del IRPF estatal no se aplican en el País Vasco ni en Navarra, que tienen su propio impuesto. Además:
   - El perfil mira dónde vive hoy el hogar: no amplíes el territorio por excepciones del padrón, por miembros que viven en otro sitio ni por mudanzas durante el año.
   - Los años de residencia o de empadronamiento, el retorno y el domicilio fiscal no son territorio: van a `huecos`.
   - Si la norma limita la ayuda a los municipios de cierta población, ponlo en `condicion`.
   - Si la norma no pide residencia y la ayuda va ligada a un servicio de un lugar (por ejemplo, un centro municipal), usa el lugar del servicio y dilo en `dudas` como interpretación.
9. **Reconocimientos y derivaciones.** Si la ayuda es un procedimiento para que la Administración reconozca una situación, un grado o una necesidad, la situación que se va a valorar no es una condición de la vía: quien lo pide todavía no la tiene reconocida. Va en `huecos`, y en `destacan` si es una situación del perfil. Lo mismo con la derivación, la propuesta o el informe de un profesional o de los servicios sociales: la familia no puede conseguirlo sola, así que nunca excluye y va en `huecos`.
10. **Ingresos.** Aunque el catálogo no filtre todavía por ingresos, saca siempre la medida y el límite (por ejemplo, "1,5 veces el IPREM de 14 pagas, unidad de convivencia de una persona"). Nombra la medida como la norma: múltiplo del IPREM (anual o mensual, de 12 o 14 pagas), renta garantizada del ingreso mínimo vital, salario mínimo interprofesional, indicador propio de una comunidad, base imponible o renta familiar del IRPF, renta per cápita o patrimonio.
    - Si los ingresos no limitan el acceso pero fijan tramos de importe, pon la medida y los tramos en `ingresos` (con `hay_limite: true`) y añade `ingresos` en `modificadores`.
    - Si el límite es de las rentas de una sola persona que no es quien pide (por ejemplo, las del hijo o descendiente por el que se pide), no es un límite de ingresos del hogar: pon `hay_limite: false` y llévalo a `huecos`.
    - Si la norma no tiene límite propio y solo pide cobrar otra prestación (o cobrarla por debajo de una cuantía), tampoco es un límite de ingresos: `hay_limite: false`, y el cobro de esa prestación va a `huecos`.
11. **Plazo.** Usa uno o varios de estos tipos, separados por ";". Busca el plazo en todo el texto, también en el extracto o en la convocatoria si vienen:
    - `permanente`: se puede pedir en cualquier momento.
    - `hasta fecha`: la norma fija el último día para pedirla. Pon ese último día (incluido) en `fecha` y copia en `texto` cómo lo dice ("ambos inclusive", la hora). Si el plazo se cuenta desde la publicación y no da la fecha, calcúlala si puedes y dilo en `dudas` como interpretación. No decidas tú si ya está cerrado: lo decide el catálogo con la fecha del día.
    - `por cada hecho`: se pide en un plazo que se cuenta desde un hecho (un nacimiento, una resolución, un retorno). Copia en `texto` el hecho que lo activa con las palabras de la norma ("desde el día siguiente al del nacimiento", no "desde el nacimiento").
    - `mientras quede crédito`: la norma reparte por orden de presentación o de entrada hasta agotar el crédito, o cierra el plazo cuando se agota. Va además del otro tipo.
    - `en la declaración del ejercicio`: beneficios fiscales que se aplican en la declaración del impuesto.
12. **Cómo se obtiene.** Es `concurrencia competitiva` solo si la norma compara las solicitudes entre sí para repartir (baremo, puntuación, orden de prelación por puntos). Si concede a todo el que cumple, es `por derecho`, aunque lo llame "concesión directa", "concurrencia no competitiva", "mera concurrencia de requisitos" o "derecho subjetivo", o reparta por orden de presentación hasta agotar el crédito (esto último va además en `plazo` como `mientras quede crédito`). Si el texto dice una cosa en un sitio y otra en otro, dilo en `dudas`. En los impuestos forales, `quien_la_da` es `comunidad autónoma`.
13. **Palabras de la norma.** Usa su vocabulario y copia las cifras como vienen, con su año. Las etiquetas de este fichero (`por derecho`, `permanente`, `hasta fecha`...) son categorías del catálogo, no palabras de la norma.
14. **Ni más ni menos.** No inventes condiciones ni las quites. Si dos partes del texto fijan una misma medida o un mismo momento de forma distinta, cópialas las dos y dilo en `dudas`. Si no estás seguro de algo, dilo en `dudas`.

## Etiquetas (solo estas en `vias`, `destacan` y `modificadores`)

| Etiqueta | Qué es | Cómo se escribe `valor` |
| --- | --- | --- |
| `edad` | Edad de algún miembro | `menor de X años`, `X años o más`, `hasta X años, incluidos`, `entre X y Y años`, `nacido entre AAAA-MM-DD y AAAA-MM-DD`, `nacido el AAAA-MM-DD o después`; añade `fecha` si la norma la da |
| `discapacidad` | Algún miembro con discapacidad reconocida | `grado ≥ X %` o `cualquier grado`; si va unida a una edad, pon las dos condiciones en la misma vía |
| `dependencia` | Algún miembro en situación de dependencia | `grado I, II o III`, `grado ≥ II` o `cualquier grado` |
| `familia numerosa` | El hogar es familia numerosa | `general o especial` o `especial` |
| `monoparental` | Hogar con una sola persona progenitora | `monoparental`, con el número de hijos si la norma lo pide; cada norma tiene su definición: va en la `cita` |
| `acogimiento` | El hogar tiene un menor en acogimiento (el perfil no dice de qué tipo: el tipo va a `huecos`) | `acogimiento` |
| `desempleo` | Algún miembro en paro | `desempleo` |
| `estudiante` | Algún miembro que estudia | `estudiante` |
| `empleados del hogar` | El hogar tiene contratada a una persona empleada de hogar. Si la ayuda es por contratarla, no va en `vias`, sino en `destacan`: también interesa a quien piensa contratar | `tiene empleado o empleada del hogar` |
| `violencia de género` | Alguna mujer del hogar víctima de violencia de género | `violencia de género` |
| `salud` | Algún miembro con una enfermedad grave, o con lo que la norma llama "alteraciones en el desarrollo" o "riesgo de discapacidad". No incluye los trastornos ni las necesidades educativas que la norma nombra de otra forma (por ejemplo, el trastorno del espectro autista, el TDAH o las altas capacidades): no están en el perfil y van a `huecos` | `salud`, o la enfermedad o la situación con las palabras de la norma |
| `orfandad` | Algún miembro huérfano de padre y madre | `huérfano absoluto` |
| `terrorismo` | Algún miembro víctima de terrorismo | `víctima de terrorismo` |
| `ingresos` | Solo en `modificadores`: los ingresos cambian el importe | `tramos de importe` o lo que cambie |

## Formato de salida

Escribe **solo** un fichero `salida.json`, con esta forma exacta (rellena los valores; usa `[]` o `""` cuando no haya nada):

```json
{
  "nombre": "nombre de la ayuda, con las palabras de la norma",
  "tipo": "subvención | prestación | beneficio fiscal | bono o tarifa social | servicio | derecho laboral | reconocimiento",
  "como_se_obtiene": "por derecho | concurrencia competitiva",
  "quien_la_da": "Estado | comunidad autónoma | entidad local",
  "territorio": {"ambito": "estado | comunidad | provincia | municipio", "lugar": "nombre o vacío si es el Estado", "excepto": ["lugares excluidos"], "condicion": "por ejemplo, población inferior a N habitantes, o vacío"},
  "vias": [
    [ {"etiqueta": "edad", "valor": "menor de 6 años", "fecha": "", "cita": "frase corta de la norma"} ]
  ],
  "destacan": [ {"etiqueta": "familia numerosa", "valor": "general o especial", "cita": ""} ],
  "modificadores": [ {"etiqueta": "discapacidad", "valor": "grado ≥ 65 %", "efecto": "sube el límite de ingresos", "cita": ""} ],
  "ingresos": {"hay_limite": true, "medida": "", "limite": "", "cita": ""},
  "importe": {"texto": "cuantía o cuantías, con su año", "cifras": ["600", "1.200"]},
  "plazo": {"tipo": "permanente | hasta fecha | por cada hecho | mientras quede crédito | en la declaración del ejercicio (uno o varios, separados por ;)", "fecha": "AAAA-MM-DD o vacío", "texto": ""},
  "huecos": ["condiciones que el perfil no puede comprobar, con sus palabras"],
  "dudas": ["lo que no has podido decidir con el texto, y las interpretaciones"]
}
```

- `vias` es una lista de vías; cada vía es una lista de condiciones que se suman. Si la ayuda no pide ninguna condición del perfil (además del territorio), o si alguna vía se ha quedado vacía (regla 3), `vias` es `[]`.
- `destacan` son las condiciones del perfil que no limitan la ayuda pero sirven para destacarla (reglas 3, 7 y 9). Si no hay, `[]`.
- `cita` es una frase corta copiada de la norma que justifica la condición.
- No escribas nada fuera del fichero JSON.
