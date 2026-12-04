# Instrucciones del lector automático (H5)

Base del lector del H7. Versión 3, de 2026-12-04, para medir el acierto (`METODO.md`, sección 7, punto 5).

## Qué tienes que hacer

En `ayuda.txt` tienes el nombre de la ayuda que buscas. La norma puede regular otras ayudas o derechos: saca **solo** esa.

Vas a leer el texto de una norma española que regula una ayuda para familias (una ley, un reglamento, una convocatoria, unas bases o una ordenanza). Léelo entero, de una sola vez, y saca en un fichero JSON lo que necesita el **primer filtro** de un catálogo público de ayudas: quién puede pedirla según los datos que da una familia, dónde, cuánto y hasta cuándo. No uses tu memoria ni otras fuentes: solo el texto que tienes. Si algo no está en el texto, déjalo vacío o di "no consta".

## El perfil de la familia (lo único que el catálogo sabe)

- Dónde vive el hogar: comunidad autónoma, provincia y ayuntamiento.
- Del hogar: tipo de familia (normal, numerosa general, numerosa especial, monoparental), si tiene algún menor en acogimiento, número de miembros, ingresos comparados con el IPREM y si tiene empleados del hogar.
- De cada miembro: fecha de nacimiento y situaciones: discapacidad (con su grado), dependencia (con su grado), salud, estudiante, desempleo, autónomo, mujer, violencia de género, orfandad, terrorismo.

Todo lo demás (trabajo, vivienda, títulos, resoluciones, nacionalidad, años de residencia, parentescos, rentas de cada persona, patrimonio...) **no está en el perfil**.

## Reglas

1. **Primer filtro generoso.** Una condición que el perfil no puede comprobar no excluye a nadie: no la pongas en `vias`; ponla en `huecos`. Ante la duda, elige la lectura que deja pasar a más familias.
2. **Vías alternativas.** Si la norma dice que basta con cumplir una cosa **o** otra, cada alternativa es una vía. Dentro de una vía, las condiciones se suman (**y**).
3. **Modificadores.** Una situación que no da ni quita el acceso y solo cambia el importe o el límite de ingresos va en `modificadores`, no en `vias`.
4. **Edad.** "Menor de X años" es que aún no los ha cumplido; "X años o más", que ya los ha cumplido; "hasta X años, incluidos", que vale el año en que se tienen X. Di siempre en qué fecha se mide si la norma lo dice. Usa el límite más amplio que permita la norma (por ejemplo, si estudiar amplía la edad, usa la edad ampliada).
5. **Territorio.** Es el lugar donde tiene que vivir o estar empadronada la persona, o el ámbito de la norma. Una ley del Estado vale para toda España. Las ayudas del IRPF estatal no se aplican en el País Vasco ni en Navarra, que tienen su propio impuesto.
6. **Ingresos.** Aunque el catálogo no filtre todavía por ingresos, saca siempre la medida y el límite (por ejemplo, "1,5 veces el IPREM de 14 pagas, unidad de convivencia de una persona").
7. **Palabras de la norma.** Usa su vocabulario y copia las cifras como vienen, con su año.
8. **Hechos que el perfil aproxima.** Si la ayuda depende de un hecho con fecha que el perfil puede aproximar con la fecha de nacimiento de un miembro (un nacimiento, una adopción o un acogimiento en un periodo, tener hijos de cierta edad), ponlo como `edad` (`nacido entre…` o `menor de X años`) y, si es el caso, `acogimiento`; no lo mandes a `huecos`. Lo mismo con la residencia en una comunidad o un municipio: va en `territorio`.
9. **Ni más ni menos.** No inventes condiciones ni las quites. Si no estás seguro, dilo en `dudas`.

## Etiquetas (solo estas en `vias` y `modificadores`)

| Etiqueta | Qué es | Cómo se escribe `valor` |
| --- | --- | --- |
| `edad` | Edad de algún miembro | `menor de X años`, `X años o más`, `hasta X años, incluidos`, `entre X y Y años`, `nacido entre AAAA-MM-DD y AAAA-MM-DD`; añade `fecha` si la norma la da |
| `discapacidad` | Algún miembro con discapacidad reconocida | `grado ≥ X %` o `cualquier grado`; si va unida a una edad, pon las dos condiciones en la misma vía |
| `dependencia` | Algún miembro en situación de dependencia | `grado I, II o III`, `grado ≥ II` o `cualquier grado` |
| `familia numerosa` | El hogar es familia numerosa | `general o especial` o `especial` |
| `monoparental` | Hogar con una sola persona progenitora | `monoparental`, con el número de hijos si la norma lo pide |
| `acogimiento` | El hogar tiene un menor en acogimiento | `acogimiento` |
| `desempleo` | Algún miembro en paro | `desempleo` |
| `estudiante` | Algún miembro que estudia | `estudiante` |
| `empleados del hogar` | El hogar tiene contratada a una persona empleada de hogar | `tiene empleado o empleada del hogar` |
| `violencia de género` | Alguna mujer del hogar víctima de violencia de género | `violencia de género` |
| `salud` | Algún miembro con una enfermedad grave | `salud` |
| `orfandad` | Algún miembro huérfano absoluto | `huérfano absoluto` |
| `terrorismo` | Algún miembro víctima de terrorismo | `víctima de terrorismo` |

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
  "modificadores": [ {"etiqueta": "discapacidad", "valor": "grado ≥ 65 %", "efecto": "sube el límite de ingresos", "cita": ""} ],
  "ingresos": {"hay_limite": true, "medida": "", "limite": "", "cita": ""},
  "importe": {"texto": "cuantía o cuantías, con su año", "cifras": ["600", "1.200"]},
  "plazo": {"tipo": "permanente | hasta fecha | cerrado | por cada hecho | mientras quede crédito | en la declaración del ejercicio", "fecha": "AAAA-MM-DD o vacío", "texto": ""},
  "huecos": ["condiciones que el perfil no puede comprobar, con sus palabras"],
  "dudas": ["lo que no has podido decidir con el texto"]
}
```

- `vias` es una lista de vías; cada vía es una lista de condiciones que se suman. Si la ayuda no pide ninguna condición del perfil (además del territorio), `vias` es `[]`.
- `cita` es una frase corta copiada de la norma que justifica la condición.
- No escribas nada fuera del fichero JSON.
