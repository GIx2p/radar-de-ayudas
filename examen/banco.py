"""Banco de pruebas del H6: pasa las diez familias del examen por el primer filtro y mide qué falta y qué sobra.

Uso: python examen/banco.py
No usa internet ni IA, y no escribe ningún fichero: el resultado sale en la pantalla.

Qué lee:
- familias.json: las familias, como contestarían a las preguntas del Radar.
- filtros.json: los filtros de las fichas y de los reconocimientos, pasados del libro de códigos.
- emparejamiento.json: qué ficha corresponde a cada ayuda esperada.
- ../lectura/libro-de-codigos.md: para comprobar que sus filtros no han cambiado.
- ingresos.py: la cuenta de los ingresos y el límite de cada ficha.
- familias.md y F1.md a F10.md: el examen, para comprobar que los datos de arriba coinciden con él.

Cómo filtra (reglas generales del libro de códigos):
- Cada condición se cumple, no se cumple o no se sabe. Lo que no se sabe no descarta.
- Una ficha sale si el territorio incluye el lugar donde vive la familia y nada la descarta.
- Las condiciones de una persona las tiene que cumplir todas la misma persona.
- Los ingresos descartan cuando pasan del límite incluso con la cuenta más favorable (ingresos.py).
- El patrimonio es una pregunta complementaria y el examen no lo dice: no descarta. Las ayudas con el plazo cerrado salen igual.
- Si la familia puede pedir un reconocimiento, las fichas que solo esperan por él salen «detrás», aparte.

Qué mide:
- Cobertura: qué parte de las ayudas esperadas sale, sobre todas y solo sobre las que tienen ficha.
- Ruido: qué parte de lo que sale no está entre las esperadas. Se separa lo que el examen descarta por su nombre
  de lo que no nombra, que puede sobrar o ser un olvido del examen.
- Reconocimientos: si salen los que el examen dice que la familia podría pedir.
"""
import hashlib, json, re, sys
from datetime import date
from pathlib import Path

from ingresos import DE_UNA_PERSONA, MEDIDAS, SOLO_AVISAN, cabe

EXAMEN = Path(__file__).resolve().parent
LECTURA = EXAMEN.parent / 'lectura'

# Lo que pueden decir las familias y los filtros. Cualquier otra palabra es un error de escritura y no se mide.
CLAVES_FAMILIA = {'lugar', 'personas', 'pareja', 'titulo_familia_numerosa', 'embarazo', 'cuida_a_un_familiar', 'vivienda',
                  'ingresos_iprem', 'ingresos_desde', 'complementarias', 'notas'}
CLAVES_PERSONA = {'quien', 'es', 'nacimiento', 'dedicacion', 'vive_en_otra_casa', 'llegada', 'discapacidad', 'dependencia',
                  'enfermedad_grave', 'ayuda_en_el_dia_a_dia', 'busca_alquiler', 'pension', 'nivel_de_estudios', 'apoyo_para_estudiar',
                  'problemas_de_desarrollo', 'gafas', 'guarderia_municipal', 'cotizado', 'la_cuida_su_familia', 'tipo_de_acogimiento'}
CLAVES_COMPLEMENTARIAS = {'la_pareja_es_progenitor', 'alquiler_al_mes', 'cobra', 'meses_de_residencia'}
SER = {'progenitor', 'hijo', 'menor acogido', 'nieto', 'adulto', 'madre o padre de un adulto'}
DEDICACION = {'trabaja por cuenta ajena', 'trabaja por cuenta propia', 'en excedencia', 'en paro', 'pensionista', 'estudia',
              'cuida a un familiar', 'no trabaja ni busca trabajo'}
VIVIENDA = {'propiedad', 'alquiler', 'otra'}
QUIEN = {'cualquiera', 'adulto', 'hijo', 'descendiente', 'menor acogido', 'progenitor'}
EN_CASA = ' que vive en casa'
DE_LA_PERSONA = {'edad', 'discapacidad', 'dependencia', 'enfermedad grave', 'ayuda en el día a día', 'estudiante', 'trabaja', 'desempleo',
                 'pensionista', 'llegada de un hijo', 'nivel de estudios', 'apoyo para estudiar', 'problemas de desarrollo',
                 'gafas o lentillas', 'guardería municipal', 'lo cotizado', 'la cuida alguien de su familia o de su entorno',
                 'tipo de acogimiento', 'cuenta para el título'}
DEL_HOGAR = {'ingresos', 'embarazo', 'familia numerosa', 'monoparental', 'vivienda', 'cuida a un familiar', 'importe del alquiler',
             'cobra el ingreso mínimo vital', 'tiempo de residencia', 'fecha de la consulta'}

# Fichas que el examen descarta por su nombre: {familia: {ficha: texto de la fila de «Descartadas»}}.
DESCARTADAS = {
    'F1': {'M13': 'Ingreso Mínimo Vital'},
    'F2': {'M21': 'Deducciones del IRPF por maternidad, por familia numerosa', 'M27': 'Permisos y reducciones de jornada',
           'M28': 'Permisos y reducciones de jornada'},
    'F3': {'M13': 'Ingreso Mínimo Vital', 'M19': 'Prestación económica para cuidados en el entorno familiar'},
    'F4': {'M13': 'Ingreso Mínimo Vital'},
    'F6': {'M14': 'Ayudas por hijos (complemento de infancia', 'M17': 'Prestaciones por desempleo'},
    'F7': {'M27': 'Permisos y reducciones de jornada'},
    'F8': {'M27': 'Permisos y reducciones de jornada', 'M28': 'Permisos y reducciones de jornada'},
    'F9': {'M01': 'Becas generales del Ministerio de Educación', 'M13': 'Ingreso Mínimo Vital',
           'M21': 'Deducciones estatales del IRPF (maternidad, familia numerosa', 'M28': 'Permiso parental'},
    'F10': {'M13': 'Ingreso Mínimo Vital', 'M15': 'Asignación por hijo o menor a cargo', 'M28': 'Permiso parental'},
}


def lee(ruta):
    return ruta.read_text(encoding='utf-8')


def edad(nacimiento, ref):
    """Años cumplidos en la fecha de referencia (METODO.md, sección 4, comprobación 1)."""
    n = date.fromisoformat(nacimiento)
    return ref.year - n.year - ((ref.month, ref.day) < (n.month, n.day))


# --- El primer filtro -------------------------------------------------------
# Un resultado es (valor, dudas): True se cumple, False no se cumple, None no se sabe; dudas dice qué falta por saber.

def todas(resultados):
    resultados = list(resultados)
    if any(v is False for v, _ in resultados):
        return False, set()
    dudas = set().union(*(d for v, d in resultados if v is None))
    return (None, dudas) if any(v is None for v, _ in resultados) else (True, set())


def al_reves(resultado):
    valor, dudas = resultado
    return (None if valor is None else not valor), dudas


def alguna(resultados):
    return al_reves(todas(al_reves(r) for r in resultados))


def si_lo_dice(datos, clave, prueba=bool):
    """Pregunta complementaria: lo que la familia no ha dicho no se sabe."""
    return None if datos.get(clave) is None else prueba(datos[clave])


class Perfil:
    """Una familia en una fecha. «supuestos»: reconocimientos y trámites que le faltan y se dan por posibles."""

    def __init__(self, familia, ref, reconocimientos, supuestos=()):
        self.f, self.ref, self.reconocimientos, self.supuestos = familia, ref, reconocimientos, set(supuestos)
        self.compl = familia.get('complementarias', {})

    def edad(self, p):
        return edad(p['nacimiento'], self.ref)

    def personas(self, quien):
        en_casa, quien = quien.endswith(EN_CASA), quien.removesuffix(EN_CASA)
        es = {'cualquiera': lambda p: True,
              'adulto': lambda p: edad(p['nacimiento'], self.ref) >= 18,
              'hijo': lambda p: p['es'] in {'hijo', 'menor acogido'},
              'descendiente': lambda p: p['es'] in {'hijo', 'menor acogido', 'nieto'},
              'menor acogido': lambda p: p['es'] == 'menor acogido',
              'progenitor': lambda p: p['es'] == 'progenitor'}[quien]
        return [p for p in self.f['personas'] if es(p) and not (en_casa and p.get('vive_en_otra_casa'))]

    def cumple(self, c, p=None):
        if 'y' in c:
            return todas(self.cumple(x, p) for x in c['y'])
        if 'o' in c:
            return alguna(self.cumple(x, p) for x in c['o'])
        if 'no' in c:
            return al_reves(self.cumple(c['no'], p))
        if 'reconocimiento' in c:
            return self.cumple(self.reconocimientos[c['reconocimiento']]['filtro'])
        if 'su_pareja' in c:
            pareja = self.f.get('pareja', [])
            otra = [x for x in self.f['personas'] if p['quien'] in pareja and x['quien'] in pareja and x is not p]
            return self.cumple(c['su_pareja'], otra[0]) if otra else (False, set())
        if 'quien' in c:
            resultados = [self.cumple(c['cumple'], x) for x in self.personas(c['quien'])]
            seguras, dudas = sum(v is True for v, _ in resultados), [d for v, d in resultados if v is None]
            if seguras >= c.get('al_menos', 1):
                return True, set()
            return (None, set().union(*dudas)) if seguras + len(dudas) >= c.get('al_menos', 1) else (False, set())
        valor = self.de_la_persona(c, p) if c['e'] in DE_LA_PERSONA else self.del_hogar(c, p)
        return valor, ({c['e']} if valor is None else set())

    def puede_pedir(self, reconocimiento, p):
        """Si el reconocimiento está entre los supuestos y es esta persona quien lo puede pedir."""
        if reconocimiento not in self.supuestos:
            return False
        sola = Perfil({**self.f, 'personas': [p]}, self.ref, self.reconocimientos)
        return sola.cumple(self.reconocimientos[reconocimiento]['filtro'])[0] is not False

    def de_la_persona(self, c, p):
        e, anios = c['e'], edad(p['nacimiento'], self.ref)
        dedicacion = p.get('dedicacion', [] if anios < 16 else None)
        if e == 'edad':
            if 'nacido' in c:
                desde, hasta = c['nacido'].split('/')
                return (not desde or p['nacimiento'] >= desde) and (not hasta or p['nacimiento'] <= hasta)
            return c.get('min', 0) <= anios < c.get('max', 999)
        if e == 'discapacidad':
            grado = p.get('discapacidad')
            if grado == 'sin certificado' and c.get('aunque_sin_certificado'):
                return True
            if grado in (None, 'sin certificado'):
                return None if self.puede_pedir('certificado de discapacidad', p) else False
            return grado >= c.get('min', 0)
        if e == 'dependencia':
            if p.get('dependencia') is None:
                return None if self.puede_pedir('grado de dependencia', p) else False
            return p['dependencia'] >= c['min']
        if e == 'enfermedad grave':
            return bool(p.get('enfermedad_grave'))
        if e == 'ayuda en el día a día':
            return bool(p.get('ayuda_en_el_dia_a_dia'))
        if e == 'llegada de un hijo':
            llegada = p.get('llegada', {'forma': 'nacimiento', 'fecha': p['nacimiento']})
            return (c.get('desde', '') <= llegada['fecha'] <= c.get('hasta', '9999')
                    and ('formas' not in c or llegada['forma'] in c['formas']) and anios < c.get('con_menos_de', 999))
        if e == 'cuenta para el título':  # Ley 40/2003, artículo 3: se usa el límite de edad más amplio
            return anios < 25 or self.de_la_persona({'e': 'discapacidad', 'min': 33}, p)
        if e == 'estudiante' and anios < 16:
            return True
        if e in ('estudiante', 'trabaja', 'desempleo', 'pensionista'):
            if dedicacion is None:
                return None
            if e == 'trabaja':
                return any(d.startswith('trabaja') if 'como' not in c else d.removeprefix('trabaja ') in c['como'] for d in dedicacion) \
                    or ('como' not in c or c.get('tambien_en_excedencia', False)) and 'en excedencia' in dedicacion
            if e == 'pensionista' and 'vale' in c and 'pensionista' in dedicacion:
                return si_lo_dice(p, 'pension', lambda x: x in c['vale'])
            return {'estudiante': 'estudia', 'desempleo': 'en paro', 'pensionista': 'pensionista'}[e] in dedicacion
        clave = {'nivel de estudios': 'nivel_de_estudios', 'apoyo para estudiar': 'apoyo_para_estudiar', 'gafas o lentillas': 'gafas',
                 'problemas de desarrollo': 'problemas_de_desarrollo', 'guardería municipal': 'guarderia_municipal',
                 'lo cotizado': 'cotizado', 'la cuida alguien de su familia o de su entorno': 'la_cuida_su_familia',
                 'tipo de acogimiento': 'tipo_de_acogimiento'}[e]
        return si_lo_dice(p, clave, (lambda x: x in c['vale']) if 'vale' in c else bool)

    def del_hogar(self, c, p):
        e = c['e']
        if e == 'ingresos':
            return cabe(c['medida'], self, p)
        if e == 'embarazo':
            return bool(self.f.get('embarazo'))
        if e == 'cuida a un familiar':
            return bool(self.f.get('cuida_a_un_familiar'))
        if e == 'familia numerosa':
            return True if self.f.get('titulo_familia_numerosa') else None if 'título de familia numerosa' in self.supuestos else False
        if e == 'monoparental':
            if len(self.personas('progenitor')) != 1 or not self.personas('hijo' + EN_CASA):
                return False
            return True if not self.f.get('pareja') else si_lo_dice(self.compl, 'la_pareja_es_progenitor', lambda x: not x)
        if e == 'vivienda':
            return self.f['vivienda'] in c['vale'] or 'busca alquiler' in c['vale'] and bool(p and p.get('busca_alquiler'))
        if e == 'importe del alquiler':
            return si_lo_dice(self.compl, 'alquiler_al_mes', lambda x: x <= c['hasta'])
        if e == 'cobra el ingreso mínimo vital':
            valor = si_lo_dice(self.compl, 'cobra', lambda x: x in c['vale'])
            return None if valor is False and e in self.supuestos else valor
        if e == 'tiempo de residencia':
            return si_lo_dice(self.compl.get('meses_de_residencia', {}), c['donde'], lambda x: x >= c['meses'])
        return self.ref.isoformat() >= c['desde']  # fecha de la consulta


def es_su_territorio(t, lugar):
    if lugar['comunidad'] in t.get('excepto', []):
        return False
    if t['ambito'] != 'estado' and lugar[t['ambito']] != t['lugar']:
        return False
    return 'habitantes_menos_de' not in t or lugar.get('habitantes', 0) < t['habitantes_menos_de']


def filtra(familia, filtros, ref):
    """Devuelve lo que sale, con lo que falta por saber; lo que sale detrás; los reconocimientos; y la línea siempre visible."""
    suyas = {m: f for m, f in filtros['fichas'].items() if es_su_territorio(f['territorio'], familia['lugar'])}
    perfil = Perfil(familia, ref, filtros['reconocimientos'])
    resultado = {m: perfil.cumple(f['filtro']) for m, f in suyas.items()}
    salen = {m: dudas for m, (valor, dudas) in sorted(resultado.items()) if valor is not False}
    puede_pedir = [r for r, x in filtros['reconocimientos'].items() if perfil.cumple(x['filtro'])[0] is not False]
    detras = {}
    for m in sorted(set(suyas) - set(salen)):
        antes = [x for x in suyas[m].get('detras_de', []) if x in salen]
        supuestos = puede_pedir + (['cobra el ingreso mínimo vital'] if antes else [])
        if Perfil(familia, ref, filtros['reconocimientos'], supuestos).cumple(suyas[m]['filtro'])[0] is not False:
            detras[m] = antes or [r for r in puede_pedir
                                  if Perfil(familia, ref, filtros['reconocimientos'], [r]).cumple(suyas[m]['filtro'])[0] is not False]
    visibles = [m for m in sorted(suyas) if suyas[m].get('linea_visible') and m not in salen]
    return salen, detras, puede_pedir, visibles


# --- Comprobación de los datos ----------------------------------------------

def sello(texto):
    return hashlib.md5(texto.strip().encode('utf-8')).hexdigest()[:8]


def filtros_del_libro():
    """Texto del filtro de cada ficha (parte 5) y de cada reconocimiento (parte 1), como está hoy en el libro de códigos."""
    libro = lee(LECTURA / 'libro-de-codigos.md')
    fichas, reconocimientos = {}, {}
    for linea in libro.split('\n## 5.')[1].split('\n## 6.')[0].splitlines():
        if re.match(r'\| M\d\d ', linea):
            celdas = linea.split(' | ')
            fichas[celdas[0][2:5]] = celdas[2]
    for linea in libro.split('| Reconocimiento | A quién se enseña |')[1].split('\n\n')[0].splitlines()[2:]:
        celdas = linea.split(' | ')
        reconocimientos[celdas[0][2:].lower()] = celdas[1]
    return fichas, reconocimientos


def errores_del_filtro(c, con_persona=False):
    """Repasa un filtro entero, también el de las fichas que no son del territorio de ninguna familia."""
    for clave in ('y', 'o'):
        if clave in c:
            return [x for parte_ in c[clave] for x in errores_del_filtro(parte_, con_persona)]
    if 'no' in c:
        return errores_del_filtro(c['no'], con_persona)
    if 'su_pareja' in c:
        return errores_del_filtro(c['su_pareja'], True)
    if 'quien' in c:
        mal = [] if c['quien'].removesuffix(EN_CASA) in QUIEN else [f"no conoce a quién es «{c['quien']}»"]
        return mal + errores_del_filtro(c['cumple'], True)
    if 'reconocimiento' in c:
        return []
    if c.get('e') not in DE_LA_PERSONA | DEL_HOGAR:
        return [f"no conoce la etiqueta «{c.get('e')}»"]
    if c['e'] == 'ingresos' and c.get('medida') not in set(MEDIDAS) | SOLO_AVISAN:
        return [f"no conoce la medida de ingresos «{c.get('medida')}»"]
    if c['e'] == 'ingresos' and c['medida'] in DE_UNA_PERSONA and not con_persona:
        return ['no sabe de quién son los ingresos']
    return [] if con_persona or c['e'] in DEL_HOGAR else [f"la etiqueta «{c['e']}» no dice de quién es"]


def comprueba(familias, pares, filtros, ref):
    """Devuelve la lista de errores. Con un solo error no se mide nada."""
    errores = []
    examen = lee(EXAMEN / 'familias.md')
    tabla = re.findall(r'^\| (F\d+) \| ([^|]+?) \| (\d\d)/(\d\d)/(\d{4}) \| (\d+)', examen, re.M)
    del_examen = {(f, quien.split(' (')[0], f'{a}-{m}-{d}', int(e)) for f, quien, d, m, a, e in tabla}
    nuestros = {(k, p['quien'], p['nacimiento'], edad(p['nacimiento'], ref)) for k, f in familias.items() for p in f['personas']}
    for x in sorted(del_examen ^ nuestros):
        errores.append(f"{x[0]}: la fecha de nacimiento de «{x[1]}» no coincide entre familias.md y familias.json ({x[2]}, {x[3]} años)")
    viviendas = dict(re.findall(r'^\| (F\d+) \| [^|]+ \| (En propiedad|Alquiler)', examen, re.M))
    for k, f in familias.items():
        if viviendas.get(k, '').lower().removeprefix('en ') != f['vivienda']:
            errores.append(f'{k}: la vivienda no coincide entre familias.md y familias.json')
        raras = set(f) - CLAVES_FAMILIA | set(f.get('complementarias', {})) - CLAVES_COMPLEMENTARIAS | {f['vivienda']} - VIVIENDA
        raras |= set(f.get('pareja', [])) - {p['quien'] for p in f['personas']}
        for p in f['personas']:
            raras |= set(p) - CLAVES_PERSONA | {p['es']} - SER | set(p.get('dedicacion') or []) - DEDICACION
            if edad(p['nacimiento'], ref) >= 16 and 'dedicacion' not in p:
                errores.append(f"{k}: falta a qué se dedica «{p['quien']}» (null si no se sabe)")
        errores += [f'{k}: el programa no conoce «{x}»' for x in sorted(raras)]

    fichas, reconocimientos = filtros_del_libro()
    for apuntados, libro in ((filtros['fichas'], fichas), (filtros['reconocimientos'], reconocimientos)):
        for x in sorted(set(apuntados) ^ set(libro)):
            errores.append(f'{x}: está en el libro de códigos o en filtros.json, pero no en los dos')
        for x in sorted(set(apuntados) & set(libro)):
            if apuntados[x].get('sello') != sello(libro[x]):
                errores.append(f'{x}: su filtro ha cambiado en el libro de códigos. Repasar filtros.json y poner el sello {sello(libro[x])}')
            errores += [f'{x}: el programa {e}' for e in errores_del_filtro(apuntados[x]['filtro'])]
            if set(re.findall(r'"medida": "(.+?)"', json.dumps(apuntados[x]['filtro']))) - {x}:
                errores.append(f'{x}: usa la medida de ingresos de otra ficha')

    if set(familias) != set(pares):
        errores.append('familias.json y emparejamiento.json no tienen las mismas familias')
    for k, lista in pares.items():
        texto = lee(EXAMEN / f'{k}.md')
        esperadas = re.findall(r'^\| ([ECDA]\d+) \|', texto, re.M)
        nuestras = [p['n'] for p in lista]
        if esperadas != nuestras:
            distintas = sorted(set(esperadas) ^ set(nuestras)) or 'mismo contenido, en otro orden o repetido'
            errores.append(f'{k}: las ayudas del examen y las de emparejamiento.json no coinciden: {distintas}')
        for p in lista:
            for m in (p['ficha'], p.get('detras_de')):
                if m and m not in filtros['fichas']:
                    errores.append(f"{k} {p['n']}: la ficha {m} no está en filtros.json")
        descartes = texto.split('## Descartadas')[-1]
        for m, fila in DESCARTADAS.get(k, {}).items():
            if f'| {fila}' not in descartes:
                errores.append(f'{k}: «{fila}» ya no está en las descartadas del examen ({m})')
    return errores


# --- La medida --------------------------------------------------------------

def mide(k, familia, lista, filtros, ref):
    salen, detras, puede_pedir, visibles = filtra(familia, filtros, ref)
    sin_mirar_ingresos = filtra({**familia, 'ingresos_iprem': None, 'ingresos_desde': None}, filtros, ref)[0]
    con_ficha = [p for p in lista if p['ficha']]
    falta = [p for p in con_ficha if p['ficha'] not in salen]
    por_detras = [p for p in falta if p['ficha'] in detras and p.get('detras_de') in salen]
    resto = [m for m in salen if m not in {p['ficha'] for p in con_ficha} | {p['detras_de'] for p in por_detras}]
    del_examen = re.findall(r'^\*\*Reconocimiento que podría pedir:\*\* el \*\*(.+?)\*\*', lee(EXAMEN / f'{k}.md'), re.M)
    return {
        'salen': salen, 'esperadas': lista, 'con_ficha': con_ficha,
        'aciertos': [p for p in con_ficha if p['ficha'] in salen],
        'detras': por_detras,
        'visibles': [p for p in falta if p not in por_detras and p['ficha'] in visibles],
        'escondidas': [p for p in falta if p not in por_detras and p['ficha'] not in visibles],
        'descartadas': [m for m in resto if m in DESCARTADAS.get(k, {})],
        'sin_nombrar': [m for m in resto if m not in DESCARTADAS.get(k, {})],
        'por_ingresos': [m for m in sin_mirar_ingresos if m not in salen],
        'detras_sin_esperar': [m for m in detras if m not in {p['ficha'] for p in con_ficha}],
        'reconocimientos': puede_pedir,
        'reconocimientos_mal': sorted(set(puede_pedir) ^ set(del_examen)),
    }, detras


def titulo(m):
    """Nombre de la ayuda, sacado de la primera línea de su ficha."""
    linea = lee(LECTURA / 'fichas' / f'{m}.md').splitlines()[0]
    return re.sub(r'\s*(★|— ficha ligera)\s*$', '', linea.split('—', 1)[-1]).strip()


def parte(n, total):
    return f'{n} de {total} ({100 * n / total:.0f} %)' if total else '0 de 0'


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    datos, filtros = json.loads(lee(EXAMEN / 'familias.json')), json.loads(lee(EXAMEN / 'filtros.json'))
    familias, ref = datos['familias'], date.fromisoformat(datos['fecha_referencia'])
    pares = json.loads(lee(EXAMEN / 'emparejamiento.json'))['familias']

    errores = comprueba(familias, pares, filtros, ref)
    if errores:
        print('No se mide nada: los datos no coinciden con el examen o con el libro de códigos.')
        for e in errores:
            print('  -', e)
        return 1

    res = {}
    for k, f in familias.items():
        r, detras = mide(k, f, pares[k], filtros, ref)
        res[k] = r

        def por_saber(m):
            return f" · falta saber: {', '.join(sorted(r['salen'][m]))}" if r['salen'][m] else ''

        print(f"\n{k} · {f['lugar']['municipio'] or 'pueblo de ' + f['lugar']['provincia']}"
              f" · salen {len(r['salen'])} fichas · esperadas {len(r['esperadas'])}, con ficha {len(r['con_ficha'])}")
        for rotulo, lineas in (
            ('Bien', [f"{p['n']} {p['ficha']} {p['ayuda']}" for p in r['aciertos']]),
            ('FALTA', [f"{p['n']} {p['ficha']} {p['ayuda']}" for p in r['escondidas']]),
            ('Detrás de un reconocimiento', [f"{p['n']} {p['ficha']} {p['ayuda']}: sale antes la {p['detras_de']}" for p in r['detras']]),
            ('Solo en la línea siempre visible', [f"{p['n']} {p['ficha']} {p['ayuda']}" for p in r['visibles']]),
            ('Sobra, el examen la descarta', [f'{m} {titulo(m)}{por_saber(m)}' for m in r['descartadas']]),
            ('Sale y el examen no la nombra', [f'{m} {titulo(m)}{por_saber(m)}' for m in r['sin_nombrar']]),
            ('Descartadas por los ingresos', [f'{m} {titulo(m)}' for m in r['por_ingresos']]),
            ('Sale detrás de otra y el examen no la nombra', [f"{m} {titulo(m)}: {', '.join(detras[m])}" for m in r['detras_sin_esperar']]),
            ('Reconocimientos que podría pedir', r['reconocimientos']),
            ('Reconocimientos que no coinciden con el examen', r['reconocimientos_mal']),
        ):
            if lineas:
                print(f'  {rotulo}:')
                for linea in lineas:
                    print('    ', linea)

    n = {c: sum(len(r[c]) for r in res.values()) for c in next(iter(res.values()))}
    print('\n' + '=' * 70)
    print('Cobertura de todo el examen:      ', parte(n['aciertos'], n['esperadas']))
    print('Cobertura de las que tienen ficha:', parte(n['aciertos'], n['con_ficha']))
    print('  Detrás de un reconocimiento:    ', n['detras'])
    print('  Solo en la línea visible:       ', n['visibles'])
    print('  Escondidas:                     ', n['escondidas'])
    print('Ruido:                            ', parte(n['descartadas'] + n['sin_nombrar'], n['salen']))
    print('  El examen las descarta:         ', n['descartadas'])
    print('  El examen no las nombra:        ', n['sin_nombrar'])
    print('Descartadas por los ingresos:     ', n['por_ingresos'])
    print('Reconocimientos que salen:        ', n['reconocimientos'], '· no coinciden con el examen:', n['reconocimientos_mal'])

    sobran = {}
    for k, r in res.items():
        for m in r['descartadas'] + r['sin_nombrar']:
            sobran.setdefault(m, []).append(k)
    print('\nFichas que salen sin estar entre las esperadas, de más a menos familias:')
    for m, ks in sorted(sobran.items(), key=lambda x: (-len(x[1]), x[0])):
        print(f"  {m} en {len(ks)}: {', '.join(ks)} · {titulo(m)}")
    print('\nFichas que no salen a ninguna familia (el examen no las prueba):',
          ', '.join(m for m in sorted(filtros['fichas']) if not any(m in r['salen'] for r in res.values())))
    return 0


if __name__ == '__main__':
    sys.exit(main())
