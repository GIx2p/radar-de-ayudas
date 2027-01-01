"""Banco de pruebas del H6: pasa las diez familias del examen por el primer filtro y mide qué falta y qué sobra.

Uso: python examen/banco.py
No usa internet ni IA, y no escribe ningún fichero: el resultado sale en la pantalla.

Qué lee:
- familias.json: las familias, como rellenarían el perfil.
- emparejamiento.json: qué ficha corresponde a cada ayuda esperada, y las correcciones de los filtros.
- ../lectura/lector/respuestas.json: los filtros de las fichas (libro de códigos, parte 5).
- familias.md y F1.md a F10.md: el examen, para comprobar que los datos de arriba coinciden con él.

Cómo filtra (regla general del libro de códigos):
- Una ficha sale si coincide el territorio y se cumple alguna de sus vías. Una vía vacía sale a todo su territorio.
- Las condiciones de una persona (edad, discapacidad…) las tiene que cumplir todas el mismo miembro.
- Lo que el perfil no puede comprobar no excluye: los ingresos no cuentan y las ayudas con el plazo cerrado salen igual.

Qué mide:
- Cobertura: qué parte de las ayudas esperadas sale, sobre todas y solo sobre las que tienen ficha.
- Ruido: qué parte de lo que sale no está entre las esperadas. Se separa lo que el examen descarta por su nombre
  de lo que no nombra, que puede sobrar o ser un olvido del examen.
"""
import json, re, sys
from datetime import date
from pathlib import Path

EXAMEN = Path(__file__).resolve().parent
LECTURA = EXAMEN.parent / 'lectura'

DEL_HOGAR = {'familia numerosa', 'monoparental', 'acogimiento', 'miembros'}
CON_GRADO = {'discapacidad', 'dependencia'}
DE_LA_PERSONA = CON_GRADO | {'desempleo', 'estudiante', 'violencia de género', 'salud', 'orfandad', 'terrorismo'}

# Fichas que el examen descarta por su nombre: {familia: {ficha: texto de la fila de «Descartadas»}}.
# En la F1 no está la M14: el examen la descarta y la espera a la vez, y se cuenta como esperada (emparejamiento.json).
DESCARTADAS = {
    'F1': {'M13': 'Ingreso Mínimo Vital y complemento de ayuda para la infancia'},
    'F2': {'M21': 'Deducciones del IRPF por maternidad, por familia numerosa', 'M27': 'Permisos y reducciones de jornada',
           'M28': 'Permisos y reducciones de jornada'},
    'F3': {'M13': 'Ingreso Mínimo Vital', 'M19': 'Prestación económica para cuidados en el entorno familiar'},
    'F4': {'M13': 'Ingreso Mínimo Vital', 'M30': 'Bono social eléctrico'},
    'F6': {'M14': 'Ayudas por hijos (complemento de infancia', 'M17': 'Prestaciones por desempleo'},
    'F7': {'M27': 'Permisos y reducciones de jornada'},
    'F8': {'M27': 'Permisos y reducciones de jornada', 'M28': 'Permisos y reducciones de jornada'},
    'F9': {'M01': 'Becas generales del Ministerio de Educación', 'M13': 'Ingreso Mínimo Vital',
           'M21': 'Deducciones estatales del IRPF (maternidad, familia numerosa', 'M28': 'Permiso parental',
           'M30': 'Bono social eléctrico'},
    'F10': {'M13': 'Ingreso Mínimo Vital', 'M15': 'Asignación por hijo o menor a cargo', 'M28': 'Permiso parental'},
}


def lee(ruta):
    return ruta.read_text(encoding='utf-8')


def edad(nacimiento, ref):
    """Años cumplidos en la fecha de referencia (METODO.md, sección 4, comprobación 1)."""
    n = date.fromisoformat(nacimiento)
    return ref.year - n.year - ((ref.month, ref.day) < (n.month, n.day))


# --- El primer filtro -------------------------------------------------------

def cumple_persona(c, miembro, ref):
    if c['e'] == 'edad':
        if 'nacido' in c:
            desde, hasta = c['nacido'].split('/')
            return (not desde or miembro['nacimiento'] >= desde) and (not hasta or miembro['nacimiento'] <= hasta)
        return c.get('min', 0) <= edad(miembro['nacimiento'], ref) < c.get('max', 999)
    if c['e'] in CON_GRADO:
        return miembro['situaciones'].get(c['e'], -1) >= c['min']
    if c['e'] in DE_LA_PERSONA:
        return bool(miembro['situaciones'].get(c['e']))
    raise ValueError(f"etiqueta que el programa no conoce: «{c['e']}»")


def cumple_hogar(c, familia, ref):
    if c['e'] == 'familia numerosa':
        return familia['tipo_familia'].startswith('numerosa')
    if c['e'] == 'monoparental':
        return familia['tipo_familia'] == 'monoparental'
    if c['e'] == 'acogimiento':
        return familia['acogimiento']
    # «miembros»: al menos tantos miembros que cumplan alguna de las condiciones
    return sum(any(cumple_persona(q, m, ref) for q in c['alguna_de']) for m in familia['miembros']) >= c['minimo']


def cumple_via(via, familia, ref):
    persona = [c for c in via if c['e'] not in DEL_HOGAR]
    return (all(cumple_hogar(c, familia, ref) for c in via if c['e'] in DEL_HOGAR)
            and (not persona or any(all(cumple_persona(c, m, ref) for c in persona) for m in familia['miembros'])))


def cumple_territorio(t, lugar):
    if lugar['comunidad'] in t['excepto']:
        return False
    return t['ambito'] == 'estado' or lugar[t['ambito']] == t['lugar']


def sale(ficha, familia, ref):
    return (cumple_territorio(ficha['territorio'], familia['lugar'])
            and any(cumple_via(v, familia, ref) for v in ficha['vias'] or [[]]))


# --- Comprobación de los datos ----------------------------------------------

def comprueba(familias, pares, fichas, ref):
    """Devuelve la lista de errores. Con un solo error no se mide nada."""
    errores = []
    tabla = re.findall(r'^\| (F\d+) \| ([^|]+?) \| (\d\d)/(\d\d)/(\d{4}) \| (\d+)', lee(EXAMEN / 'familias.md'), re.M)
    del_examen = {(f, quien.split(' (')[0], f'{a}-{m}-{d}', int(e)) for f, quien, d, m, a, e in tabla}
    nuestros = {(k, m['quien'], m['nacimiento'], edad(m['nacimiento'], ref)) for k, f in familias.items() for m in f['miembros']}
    for x in sorted(del_examen ^ nuestros):
        errores.append(f"{x[0]}: la fecha de nacimiento de «{x[1]}» no coincide entre familias.md y familias.json ({x[2]}, {x[3]} años)")
    for k, f in familias.items():
        for m in f['miembros']:
            for s in set(m['situaciones']) - DE_LA_PERSONA:
                errores.append(f"{k}: situación que el programa no conoce en «{m['quien']}»: «{s}»")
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
                if m and m not in fichas:
                    errores.append(f"{k} {p['n']}: la ficha {m} no está en respuestas.json")
        descartes = texto.split('## Descartadas')[-1]
        for m, fila in DESCARTADAS.get(k, {}).items():
            if f'| {fila}' not in descartes:
                errores.append(f'{k}: «{fila}» ya no está en las descartadas del examen ({m})')
    return errores


# --- La medida --------------------------------------------------------------

def mide(familia, lista, descartadas, fichas, ref):
    salen = [m for m in sorted(fichas) if sale(fichas[m], familia, ref)]
    con_ficha = [p for p in lista if p['ficha']]
    falta = [p for p in con_ficha if p['ficha'] not in salen]
    previas = {p['detras_de'] for p in falta if p.get('detras_de') in salen}
    resto = [m for m in salen if m not in {p['ficha'] for p in con_ficha} | previas]
    return {
        'salen': salen, 'esperadas': lista, 'con_ficha': con_ficha,
        'aciertos': [p for p in con_ficha if p['ficha'] in salen],
        'detras': [p for p in falta if p.get('detras_de') in previas],
        'escondidas': [p for p in falta if p.get('detras_de') not in previas],
        'previas': sorted(previas),
        'descartadas': [m for m in resto if m in descartadas],
        'sin_nombrar': [m for m in resto if m not in descartadas],
    }


def titulo(m):
    """Nombre de la ayuda, sacado de la primera línea de su ficha."""
    linea = lee(LECTURA / 'fichas' / f'{m}.md').splitlines()[0]
    return re.sub(r'\s*(★|— ficha ligera)\s*$', '', linea.split('—', 1)[-1]).strip()


def parte(n, total):
    return f'{n} de {total} ({100 * n / total:.0f} %)' if total else '0 de 0'


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    datos = json.loads(lee(EXAMEN / 'familias.json'))
    emparejamiento = json.loads(lee(EXAMEN / 'emparejamiento.json'))
    familias, pares, ref = datos['familias'], emparejamiento['familias'], date.fromisoformat(datos['fecha_referencia'])
    fichas = {m: f for m, f in json.loads(lee(LECTURA / 'lector' / 'respuestas.json')).items() if not m.startswith('_')}
    for m, c in emparejamiento['correcciones'].items():
        if not m.startswith('_'):
            fichas[m] = {**fichas[m], 'vias': c['vias']}

    errores = comprueba(familias, pares, fichas, ref)
    if errores:
        print('No se mide nada: los datos no coinciden con el examen.')
        for e in errores:
            print('  -', e)
        return 1

    res = {k: mide(f, pares[k], DESCARTADAS.get(k, {}), fichas, ref) for k, f in familias.items()}
    for k, r in res.items():
        print(f"\n{k} · {familias[k]['lugar']['municipio'] or 'pueblo de ' + familias[k]['lugar']['provincia']}"
              f" · salen {len(r['salen'])} fichas · esperadas {len(r['esperadas'])}, con ficha {len(r['con_ficha'])}")
        for rotulo, lineas in (
            ('Bien', [f"{p['n']} {p['ficha']} {p['ayuda']}" for p in r['aciertos']]),
            ('FALTA', [f"{p['n']} {p['ficha']} {p['ayuda']}" for p in r['escondidas']]),
            ('Detrás de un reconocimiento', [f"{p['n']} {p['ficha']} {p['ayuda']}: sale antes la {p['detras_de']}" for p in r['detras']]),
            ('Sobra, el examen la descarta', [f'{m} {titulo(m)}' for m in r['descartadas']]),
            ('Sale y el examen no la nombra', [f'{m} {titulo(m)}' for m in r['sin_nombrar']]),
        ):
            if lineas:
                print(f'  {rotulo}:')
                for linea in lineas:
                    print('    ', linea)

    n = {c: sum(len(r[c]) for r in res.values()) for c in next(iter(res.values()))}
    print('\n' + '=' * 70)
    print('Cobertura de todo el examen:     ', parte(n['aciertos'], n['esperadas']))
    print('Cobertura de las que tienen ficha:', parte(n['aciertos'], n['con_ficha']))
    print('  Detrás de un reconocimiento:   ', n['detras'])
    print('  Escondidas:                    ', n['escondidas'])
    print('Ruido:                           ', parte(n['descartadas'] + n['sin_nombrar'], n['salen']))
    print('  El examen las descarta:        ', n['descartadas'])
    print('  El examen no las nombra:       ', n['sin_nombrar'])

    sobran = {}
    for k, r in res.items():
        for m in r['descartadas'] + r['sin_nombrar']:
            sobran.setdefault(m, []).append(k)
    print('\nFichas que salen sin estar entre las esperadas, de más a menos familias:')
    for m, ks in sorted(sobran.items(), key=lambda x: (-len(x[1]), x[0])):
        print(f"  {m} en {len(ks)}: {', '.join(ks)} · {titulo(m)}")
    print('\nFichas que no salen a ninguna familia (el examen no las prueba):',
          ', '.join(m for m in sorted(fichas) if not any(m in r['salen'] for r in res.values())))
    return 0


if __name__ == '__main__':
    sys.exit(main())
