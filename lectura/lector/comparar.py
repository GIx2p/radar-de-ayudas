"""Compara las salidas del lector automático con la hoja de respuestas (respuestas.json).

Uso: python comparar.py carpeta_del_modelo mapa.json respuestas.json
- carpeta_del_modelo: carpeta con subcarpetas L01, L02... que tienen salida.json.
- mapa.json: qué ficha es cada Lxx.
Cuenta, por ficha y en total:
- esconde: alguna vía de la respuesta que ninguna vía del lector deja pasar (el lector pide más, o un límite más estrecho, o un territorio distinto). Es lo más grave.
- de_mas: alguna vía del lector que deja pasar a familias que ninguna vía de la respuesta deja pasar.
- territorio: ámbito, lugar o excepciones distintos.
- ingresos: no ve el límite de ingresos, lo inventa o usa otra medida (se cuenta aparte, porque hoy no filtra).
- importe: no aparece al menos la mitad de las cifras clave (sin cifras clave, no se puntúa).
- plazo: el tipo de plazo no es uno de los aceptados.
"""
import json, re, sys, os, unicodedata

def sin_tildes(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn')

def num(s):
    m = re.findall(r'\d+(?:[.,]\d+)?', s)
    return [float(x.replace('.', '').replace(',', '.')) if ',' in x else float(x.replace('.', '')) for x in m]

def cond_lector(c):
    """Convierte una condición del lector a la forma de la respuesta: {'e':..., 'min':..., 'max':..., 'nacido':...}"""
    e = sin_tildes(c.get('etiqueta', '')).strip()
    v = sin_tildes(c.get('valor', ''))
    r = {'e': e}
    if e == 'edad':
        if 'nacido' in v:
            fechas = re.findall(r'\d{4}-\d{2}-\d{2}', c.get('valor', ''))
            r['nacido'] = '/'.join(fechas[:2])
        else:
            n = num(v)
            if 'entre' in v and len(n) >= 2:
                r['min'], r['max'] = n[0], n[1] + (1 if 'inclu' in v or 'entre' in v else 0)
            elif 'menor de' in v and n:
                r['max'] = n[0]
            elif 'hasta' in v and n:
                r['max'] = n[0] + 1
            elif ('o mas' in v or 'mayor' in v) and n:
                r['min'] = n[0] + (1 if 'mayor de' in v else 0)
    elif e == 'discapacidad':
        n = num(v)
        r['min'] = n[0] if n and 'cualquier' not in v else 0
    elif e == 'dependencia':
        palabras = re.findall(r'\b(i{1,3})\b', v)
        r['min'] = min(len(p) for p in palabras) if palabras and 'cualquier' not in v else 1
    return r

def cubre(a, b):
    """¿La condición a (del lector) deja pasar a todos los que deja pasar b (de la respuesta)?
    En discapacidad, un grado del 33 % equivale a cualquier grado: es el mínimo legal de la discapacidad reconocida."""
    if a['e'] == b['e'] == 'discapacidad':
        a = dict(a, min=0 if a.get('min', 0) <= 33 else a['min'])
        b = dict(b, min=0 if b.get('min', 0) <= 33 else b['min'])
    if a['e'] != b['e']:
        return False
    if 'nacido' in b or 'nacido' in a:
        if 'nacido' in a and 'nacido' in b:
            a1, a2 = (a['nacido'].split('/') + ['', ''])[:2]
            b1, b2 = (b['nacido'].split('/') + ['', ''])[:2]
            return (not a1 or a1 <= b1) and (not a2 or a2 >= b2)
        return 'nacido' in b and not ('min' in a or 'max' in a)
    if 'min' in a and a['min'] > b.get('min', 0):
        return False
    if 'max' in a and a['max'] < b.get('max', 999):
        return False
    return True

def via_cubre(va, vb):
    """La vía del lector va deja pasar a todos los de la vía vb si cada condición de va la cubre alguna de vb."""
    return all(any(cubre(ca, cb) for cb in vb) for ca in va)

def comparar(sal, res):
    out = {}
    vl = [[cond_lector(c) for c in via] for via in sal.get('vias', [])]
    vr = res['vias']
    if not vr:
        vr = [[]]
    if not vl:
        vl = [[]]
    out['esconde'] = sum(1 for b in vr if not any(via_cubre(a, b) for a in vl))
    out['de_mas'] = sum(1 for a in vl if not any(via_cubre(b, a) for b in vr))
    t, tr = sal.get('territorio', {}), res['territorio']
    ok_t = sin_tildes(t.get('ambito', '')).startswith(tr['ambito'][:5])
    if tr['lugar']:
        ok_t = ok_t and sin_tildes(tr['lugar'])[:6] in sin_tildes(t.get('lugar', '') + ' ' + t.get('condicion', ''))
    for x in tr['excepto']:
        ok_t = ok_t and sin_tildes(x)[:6] in sin_tildes(' '.join(t.get('excepto', [])))
    out['territorio'] = 0 if ok_t else 1
    ing = sal.get('ingresos', {})
    if res['ingresos']:
        texto = sin_tildes(ing.get('medida', '') + ' ' + ing.get('limite', '') + ' ' + ing.get('cita', ''))
        out['ingresos'] = 0 if ing.get('hay_limite') and any(sin_tildes(k) in texto for k in res['ingresos_clave']) else 1
    else:
        out['ingresos'] = 1 if ing.get('hay_limite') else 0
    if res['cifras_clave']:
        imp = json.dumps(sal.get('importe', {}), ensure_ascii=False)
        nums = set(num(imp))
        clave = [num(c)[0] for c in res['cifras_clave']]
        hits = sum(1 for c in clave if c in nums)
        out['importe'] = 0 if hits * 2 >= len(clave) else 1
    else:
        out['importe'] = None
    p = sin_tildes(sal.get('plazo', {}).get('tipo', ''))
    out['plazo'] = 0 if any(sin_tildes(x) in p for x in res['plazo_ok']) else 1
    if res.get('como') != 'no_puntua':
        out['como'] = 0 if sin_tildes(res['como'])[:8] in sin_tildes(sal.get('como_se_obtiene', '')) else 1
    out['tipo'] = 0 if sin_tildes(res['tipo'])[:8] in sin_tildes(sal.get('tipo', '')) else 1
    return out

if __name__ == '__main__':
    carpeta, mapa, resp = sys.argv[1], json.load(open(sys.argv[2])), json.load(open(sys.argv[3], encoding='utf-8'))
    total = {}
    filas = []
    for L in sorted(mapa):
        f = mapa[L]
        p = os.path.join(carpeta, L, 'salida.json')
        if not os.path.exists(p):
            filas.append((f, None)); continue
        try:
            sal = json.load(open(p, encoding='utf-8'))
        except Exception as e:
            filas.append((f, 'JSON roto: ' + str(e)[:60])); continue
        r = comparar(sal, resp[f])
        filas.append((f, r))
        for k, v in r.items():
            if v is not None:
                total[k] = total.get(k, 0) + v
    for f, r in sorted(filas):
        print(f, r)
    print('TOTAL', total, '| fichas leídas:', sum(1 for _, r in filas if isinstance(r, dict)))
