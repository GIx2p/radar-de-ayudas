"""La cuenta de los ingresos del primer filtro, para banco.py.

La regla está en PROYECTO.md, sección 6, y en el libro de códigos, parte 4. Los límites salen de las fichas (lectura/fichas).

Cómo cuenta:
- Cada límite se compara con lo que mide su norma: el sueldo bruto, lo que queda tras cotizaciones e impuestos («neto»),
  la cifra de la declaración de la renta («declaración») o esa cifra menos el impuesto («renta familiar», la de las becas).
- Solo cuentan los ingresos de las personas que cuenta esa norma.
- La cuenta es la más favorable: la parte baja de los ingresos, todas las rebajas posibles y, si no se sabe cómo se reparten
  entre las personas, el reparto que da la cifra más baja.
- Solo descarta. Si puede caber, o si la cuenta no basta, el resultado es «no se sabe» y la ayuda sale.

Cuándo no basta la cuenta (en la web se preguntaría directamente por el límite):
- trabajo por cuenta propia, o no se sabe a qué se dedica la persona;
- ingresos que no van en la declaración: pensión de incapacidad o de orfandad, o permiso por la llegada reciente de un hijo;
- Navarra, Álava y Gipuzkoa, hasta comprobar su escala.
"""
from types import SimpleNamespace

IPREM = 8400                 # euros al año en 14 pagas, 2026 (M04, M30)
RENTA_GARANTIZADA = 8803.20  # euros al año para una persona, 2026 (M13, «Cifras de 2026»)
COTIZACION = 0.0648          # lo que paga a la Seguridad Social quien trabaja por cuenta ajena
PARTES = 200                 # en cuántas partes se reparten los ingresos de la familia para buscar el reparto más favorable

INGRESAN = {'trabaja por cuenta ajena', 'trabaja por cuenta propia', 'en excedencia', 'en paro', 'pensionista'}
SIN_ESCALA = {'Navarra', 'Araba/Álava', 'Álava', 'Araba', 'Gipuzkoa', 'Guipúzcoa'}


# --- Del sueldo bruto a lo que mide la norma --------------------------------

def tras_cotizar(bruto, p):
    """Las pensiones no cotizan."""
    return bruto if p['dedicacion'] == ['pensionista'] else bruto * (1 - COTIZACION)


def declaracion_comun(bruto, p, rebajas=True):
    """Ley 35/2006, artículos 19 y 20. Con «rebajas», también las que no son para todos."""
    cuotas = 1000 if rebajas else 0    # sindicato, colegio profesional y defensa jurídica (letras d y e)
    gastos = 2000 + (2000 if rebajas else 0) + (7750 if rebajas and p.get('discapacidad') else 0)  # letra f: traslado y discapacidad
    previo = max(0, tras_cotizar(bruto, p) - cuotas)
    if previo <= 14852:
        reduccion = 7302
    elif previo <= 17673.52:
        reduccion = 7302 - 1.75 * (previo - 14852)
    else:
        reduccion = max(0, 2364.34 - 1.14 * (previo - 17673.52))
    return max(0, previo - gastos - reduccion)


def declaracion_bizkaia(bruto, p, rebajas=True):
    """Norma Foral 13/2013 de Bizkaia, artículo 23, desde 2025."""
    previo = max(0, tras_cotizar(bruto, p) - (1000 if rebajas else 0))
    if previo <= 14800:
        bonificacion = 8000
    elif previo <= 23000:
        bonificacion = 8000 - 0.6098 * (previo - 14800)
    else:
        bonificacion = 3000
    return max(0, previo - bonificacion * (3.5 if rebajas and p.get('discapacidad') else 1))


def impuesto_maximo(declaracion):
    """Por encima de lo que se paga de verdad, sin deducciones familiares: así lo que queda nunca sale de más."""
    return 0.36 * max(0, min(declaracion, 75000) - 5550) + 0.54 * max(0, declaracion - 75000)


def lo_que_mide(tipo, p, perfil):
    """Función que pasa del sueldo bruto de una persona a lo que mide la norma; None si la cuenta no basta."""
    dedicacion = p.get('dedicacion')
    if dedicacion is None or 'trabaja por cuenta propia' in dedicacion:
        return None
    if tipo == 'bruto':
        return lambda bruto: bruto
    lugar = perfil.f['lugar']
    if lugar['comunidad'] in SIN_ESCALA or lugar['provincia'] in SIN_ESCALA:
        return None
    declaracion = declaracion_bizkaia if lugar['provincia'] == 'Bizkaia' else declaracion_comun

    def impuesto(bruto):
        return impuesto_maximo(declaracion(bruto, p, rebajas=False))

    if tipo == 'neto':
        return lambda bruto: max(0, tras_cotizar(bruto, p) - impuesto(bruto))
    if 'pensionista' in dedicacion and any(x in (p.get('pension') or 'incapacidad') for x in ('incapacidad', 'orfandad')):
        return None
    llegadas = [x.get('llegada', {'fecha': x['nacimiento']})['fecha'] for x in perfil.personas('hijo')]
    # La declaración que se mira es la del año pasado o la del anterior; el permiso puede caer en el año siguiente a la llegada.
    if p['es'] not in {'hijo', 'nieto', 'menor acogido'} and any(-3 <= int(x[:4]) - perfil.ref.year <= -1 for x in llegadas):
        return None
    if tipo == 'renta familiar':
        return lambda bruto: max(0, declaracion(bruto, p) - impuesto(bruto))
    return lambda bruto: declaracion(bruto, p)


def menor_suma(cuentas, total):
    """La suma más baja que puede salir al repartir el total entre las personas. Como el reparto se prueba a saltos, se deja
    una parte sin repartir por cada persona de más: así el resultado nunca queda por encima del verdadero."""
    mejor = [cuentas[0](total * i / PARTES) for i in range(PARTES + 1)]
    for cuenta in cuentas[1:]:
        suya = [cuenta(total * i / PARTES) for i in range(PARTES + 1)]
        mejor = [min(mejor[j] + suya[i - j] for j in range(i + 1)) for i in range(PARTES + 1)]
    return mejor[PARTES - len(cuentas) + 1]


# --- De quién cuentan los ingresos: 1, enteros; 0,5, la mitad; 0, nada -------

def de_todos(perfil, p, persona):
    return 1


def de_la_persona(perfil, p, persona):
    return 1 if p is persona else 0


def de_quien_alquila(perfil, p, persona):
    """M04, fila 5: cuentan los de quienes viven con la persona joven. Solo los suyos si todavía busca casa o si alquila una
    habitación, que no puede costar más de 450 euros al mes (fila 11)."""
    casa_entera = (perfil.compl.get('alquiler_al_mes') or 0) > 450
    return 1 if p is persona or casa_entera and not persona.get('busca_alquiler') else 0


def de_los_progenitores(perfil, p, persona):
    """Los de la pareja de un progenitor no se cuentan: no todas las normas la incluyen, o solo si está registrada."""
    return 1 if p['es'] == 'progenitor' else 0


def del_titulo(perfil, p, persona):
    """M43, fila 6: los titulares de la familia numerosa y los hijos incluidos en el título."""
    return 1 if p['es'] in {'progenitor', 'hijo'} else 0


def de_las_becas(perfil, p, persona):
    """M01, filas 5, 7 y 11: los progenitores y su pareja; de los hijos, la mitad; los abuelos, solo si justifican que viven allí."""
    pareja = [x for x in perfil.f['personas'] if x['quien'] in perfil.f.get('pareja', [])]
    es_pareja = p in pareja and any(x['es'] == 'progenitor' for x in pareja)
    return 0.5 if p['es'] in {'hijo', 'menor acogido'} else 1 if p['es'] == 'progenitor' or es_pareja else 0


# --- Los límites, en euros al año. «h» resume el hogar; None, si no se puede saber ----

def resumen(perfil):
    en_casa = perfil.personas('cualquiera que vive en casa')
    grado = [33 if p.get('discapacidad') == 'sin certificado' else p.get('discapacidad') or 0 for p in en_casa]
    menores = [p for p in en_casa if perfil.edad(p) < 18]
    return SimpleNamespace(
        n=len(en_casa), menores=menores, adultos=len(en_casa) - len(menores),
        hijos=perfil.personas('hijo'), titulo=perfil.f.get('titulo_familia_numerosa'), embarazo=bool(perfil.f.get('embarazo')),
        monoparental=perfil.del_hogar({'e': 'monoparental'}, None) is not False,
        con_33=sum(g >= 33 for g in grado), con_65=sum(g >= 65 for g in grado) + ('sin certificado' in [p.get('discapacidad') for p in en_casa]),
        dependencia=max([p.get('dependencia') or 0 for p in en_casa]),
        incapacidad=any('pensionista' in (p.get('dedicacion') or []) and 'incapacidad' in (p.get('pension') or 'incapacidad') for p in en_casa),
        enfermedad=any(p.get('enfermedad_grave') or p.get('ayuda_en_el_dia_a_dia') for p in en_casa),
        tres_generaciones=any(p['es'] in {'nieto', 'madre o padre de un adulto'} for p in en_casa),
        con_nietos=any(p['es'] == 'nieto' for p in en_casa),
        sin_padres=not any(p['es'] == 'progenitor' for p in en_casa) and bool(menores),
        estudia_por_su_cuenta=any('estudia' in (p.get('dedicacion') or ['estudia']) and p['es'] not in {'hijo', 'menor acogido'}
                                  for p in en_casa if perfil.edad(p) >= 16),
        estudia_fuera=any(p.get('vive_en_otra_casa') for p in perfil.personas('hijo')),
        anio=perfil.ref.year)


def por_miembros(tabla, cada_mas, n):
    return tabla[min(n, len(tabla)) - 1] + cada_mas * max(0, n - len(tabla))


def becas(h):
    """M01, filas 11 a 14: el umbral 3 más las deducciones. No se sabe si cambia quién forma la familia o si hay orfandad
    (filas 6, 7 y 11): menores sin sus padres, nietos, hijos que viven en otra casa o adultos que estudian."""
    if h.sin_padres or h.con_nietos or h.estudia_por_su_cuenta or h.estudia_fuera:
        return None
    return (por_miembros([14818, 25293, 34332, 40773, 45572, 49196, 52780, 56348], 3561, h.n)
            + (2000 + 800 * len(h.hijos) if h.titulo else 0) + 2881 * h.con_33 + 1119 * bool(h.con_65)
            + 1176 * len(h.hijos) + 500 * h.monoparental)


def urgencia_social(h):
    """M12, filas 1 y 5: con tres generaciones en casa, una parte puede pedirla por su cuenta: no se sabe. El 0,8 es lo que
    se descuenta, como mucho, por alquiler o hipoteca."""
    return None if h.tres_generaciones else IPREM * (por_miembros([1.35, 1.55, 1.65, 1.70, 1.75, 1.80], 0, h.n) + 0.8)


def escala_minimo_vital(n):
    return min(1 + 0.3 * (n - 1), 2.2)


def minimo_vital(h):
    """M13, fila 12: la renta garantizada, con sus complementos y la ayuda para la infancia, menos 10 euros al mes. El de
    monoparentalidad también se da con dependencia de grado III o incapacidad, y a quien cuida solo de un menor."""
    def ayuda_infancia(p):  # por la edad el 1 de enero; cuantías de 2026 de la Guía de ayudas a las familias (F2.md y F4.md)
        anios = h.anio - int(p['nacimiento'][:4]) - (p['nacimiento'][5:] > '01-01')
        return 115 if anios < 3 else 80.5 if anios < 6 else 57.5
    sola = bool(h.menores) and (h.monoparental or h.adultos <= 1 or h.dependencia == 3 or h.incapacidad)
    escala = escala_minimo_vital(h.n) + 0.22 * sola + 0.22 * bool(h.con_65)
    return RENTA_GARANTIZADA * escala + 12 * (sum(map(ayuda_infancia, h.menores)) - 10)


def bono_social(h):
    """M30, filas 5 y 11 a 16. La electrodependencia no se pregunta: con una enfermedad grave se usa el límite más alto.
    La violencia de género y el terrorismo tampoco: la ayuda está en la línea siempre visible."""
    especial = h.con_33 or h.dependencia >= 2 or h.monoparental or h.enfermedad
    return IPREM * (1.5 + 0.3 * (h.adultos - 1) + 0.5 * len(h.menores) + bool(especial))


def familias_numerosas(h):
    """M43, fila 6: de 3 a 8 veces el IPREM según los hijos del título. Un hijo con discapacidad cuenta como dos."""
    if not h.titulo:
        return None  # menores que viven con un tutor (fila 2): la ficha no aclara si llevan límite
    hijos = len(h.hijos) + sum(bool(p.get('discapacidad')) for p in h.hijos)
    return IPREM * min(max(hijos, 2) + 1, 8)


def suministros(h):
    """M09, filas 4 a 6: límite al mes, con la deducción por alquiler o hipoteca. Por 14, por si las pagas extras van aparte."""
    especial = h.con_65 or h.dependencia
    return 14 * ((910 + 70 * (h.n - 1) if especial else 840 + 56 * (h.n - 1)) + 350)


# Ficha: qué mide, de quién cuenta los ingresos y hasta cuánto.
MEDIDAS = {
    'M01': ('renta familiar', de_las_becas, becas),
    'M03': ('neto', de_la_persona, lambda h: 33677.63),
    'M04': ('declaración', de_quien_alquila, lambda h: 3 * IPREM),
    'M05': ('declaración', de_los_progenitores, lambda h: 30000 * h.n),
    'M06': ('declaración', de_los_progenitores, lambda h: 45000),
    'M09': ('neto', de_todos, suministros),
    'M12': ('bruto', de_todos, urgencia_social),
    'M13': ('neto', de_todos, minimo_vital),
    'M14': ('neto', de_todos, lambda h: 3 * RENTA_GARANTIZADA * escala_minimo_vital(h.n)),
    'M25': ('declaración', de_la_persona, lambda h: 22000),
    'M30': ('declaración', de_todos, bono_social),
    'M42': ('declaración', de_los_progenitores, lambda h: max(45000, 13500 * (h.n + h.embarazo))),
    'M43': ('bruto', del_titulo, familias_numerosas),
    'M45': ('declaración', de_los_progenitores, lambda h: 30000 * h.n),
}
# Tienen límite, pero no descartan: miran los ingresos de hoy o no dicen de qué año (M17, M31), o el límite no cierra la puerta
# (M02, por el subsidio de 400 euros; M48 y M50).
SOLO_AVISAN = {'M02', 'M17', 'M31', 'M48', 'M50'}
DE_UNA_PERSONA = {m for m, (_, de_quien, _) in MEDIDAS.items() if de_quien in (de_la_persona, de_quien_alquila)}


def cabe(ficha, perfil, persona=None):
    """False si los ingresos pasan del límite incluso con la cuenta más favorable; None si pueden caber o no se sabe."""
    total = perfil.f.get('ingresos_desde') or (perfil.f.get('ingresos_iprem') or [0])[0] * IPREM
    if ficha in SOLO_AVISAN or not total:
        return None
    tipo, de_quien, limite = MEDIDAS[ficha]
    tope = limite(resumen(perfil))
    if tope is None:
        return None
    mayores = [p for p in perfil.personas('cualquiera que vive en casa') if perfil.edad(p) >= 16]
    cuentas = []
    for p in [p for p in mayores if p.get('dedicacion') is None or INGRESAN & set(p['dedicacion'])] or mayores:
        peso = de_quien(perfil, p, persona)
        cuenta = lo_que_mide(tipo, p, perfil) if peso else lambda bruto: 0
        if cuenta is None:
            return None
        cuentas.append(lambda bruto, cuenta=cuenta, peso=peso: peso * cuenta(bruto))
    return False if cuentas and menor_suma(cuentas, total) > tope else None
