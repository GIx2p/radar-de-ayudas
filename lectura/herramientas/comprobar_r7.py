"""Comprueba la regla R7: el segundo filtro remite a todas las filas de
"Requisitos de la norma" y a todos los apartados de "Importe, plazo y cómo se pide".

Uso: python comprobar_r7.py Mxx.md
- Filas: se buscan referencias "fila N", "filas A a B", "filas A, B y C".
- Apartados: se buscan sus nombres entre comillas ("Cómo se pide").
- Si "Cómo se pide" es un apartado propio de nivel 2 (ficha ligera), el segundo
  filtro tiene que nombrarlo, entre comillas o entre comillas angulares («Cómo se pide»).
- Aviso, que no cuenta como error: las filas que no están ni en el "Filtro preliminar"
  ni en "Lo que el Radar no puede comprobar", que es donde se dice por qué el Radar no
  puede comprobarlas. Solo sirve si esos dos apartados citan las filas por su número.
"""
import re
import sys

t = open(sys.argv[1], encoding='utf-8').read()


def seccion(titulo):
    """Desde el título hasta el siguiente título de nivel 2 (vale para la ficha completa y la ligera)."""
    a = t.index('## ' + titulo)
    m = re.search(r'^## ', t[a + 3:], re.M)
    return t[a:a + 3 + m.start()] if m else t[a:]


def bloque(inicio):
    """Desde una viñeta de primer nivel ("- **...") hasta la siguiente; None si no está."""
    a = t.find(inicio)
    if a < 0:
        return None
    m = re.search(r'^- \*\*', t[a + 3:], re.M)
    return t[a:a + 3 + m.start()] if m else t[a:]


def filas_citadas(txt):
    s = set()
    for m in re.finditer(r'filas? ((?:\d+(?:\s*(?:a|,|y)\s*)?)+)', txt):
        g = m.group(1)
        for x, y in re.findall(r'(\d+)\s*a\s*(\d+)', g):
            s.update(range(int(x), int(y) + 1))
        s.update(int(n) for n in re.findall(r'\d+', g))
    return s


req = seccion('Requisitos de la norma')
imp = seccion('Importe')
filas = {int(n) for n in re.findall(r'^\| (\d+) \|', req, re.M)}
apartados = [re.sub(r'[:\s]+$', '', x).strip()
             for x in re.findall(r'^- \*\*([^*]+)\*\*', imp, re.M)]

a = t.index('- **Segundo filtro**')
sf = t[a:]

citadas = filas_citadas(sf)

faltan_filas = sorted(filas - citadas)
faltan_apartados = [p for p in apartados if '"' + p + '"' not in sf]
if re.search(r'^## Cómo se pide', t, re.M) and \
        '"Cómo se pide"' not in sf and '«Cómo se pide»' not in sf:
    faltan_apartados.append('Cómo se pide (apartado propio)')
sobran = sorted(citadas - filas)

print('Filas en la ficha:', len(filas), '| apartados:', len(apartados))
print('Filas que el segundo filtro no cita:', faltan_filas or 'ninguna')
print('Apartados que el segundo filtro no cita:', faltan_apartados or 'ninguno')
print('Filas citadas que no existen:', sobran or 'ninguna')

# Aviso (no cuenta como error): el porqué de cada fila que no usa el filtro preliminar.
fp = bloque('- **Filtro preliminar**') or ''
nc = bloque('- **Lo que el Radar no puede comprobar')
if nc is None:
    print('Aviso: no hay apartado "Lo que el Radar no puede comprobar"')
else:
    sin_porque = sorted(filas - filas_citadas(fp) - filas_citadas(nc))
    print('Aviso: filas que no están ni en el filtro preliminar ni en '
          '"Lo que el Radar no puede comprobar":', sin_porque or 'ninguna')

sys.exit(1 if (faltan_filas or faltan_apartados or sobran) else 0)
