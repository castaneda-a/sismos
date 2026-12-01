"""Área de una celda cubierta por discos mediante la integral de Green.

Las coordenadas y el radio deben usar la misma unidad plana (metros para la
teselación de CDMX). Los arcos se integran analíticamente en doble precisión.
No se discretizan los discos ni se toman muestras aleatorias.
"""

from math import acos, atan2, cos, fsum, hypot, isfinite, sin, sqrt, tau


def _punto(par):
    x, y = map(float, par[:2])
    if not (isfinite(x) and isfinite(y)):
        raise ValueError("Las coordenadas deben ser finitas.")
    return x, y


def _anillos(poligono):
    """Cada elemento representa un polígono con su exterior y sus huecos."""
    tipo = getattr(poligono, "geom_type", None)
    if tipo is None:
        return [[list(map(_punto, poligono))]]
    if tipo == "MultiPolygon":
        return [parte for geom in poligono.geoms for parte in _anillos(geom)]
    if tipo != "Polygon":
        raise ValueError("Se requiere un Polygon, MultiPolygon o lista de vértices.")
    return [[list(map(_punto, a.coords)) for a in (poligono.exterior, *poligono.interiors)]]


def _preparar(anillos):
    # El origen local evita cancelar productos de coordenadas UTM grandes.
    if not anillos[0]:
        raise ValueError("La celda debe tener área positiva.")
    ox, oy = anillos[0][0]
    lados = []
    areas = []
    for i, anillo in enumerate(anillos):
        puntos = [(x - ox, y - oy) for x, y in anillo]
        pares = [(a, b) for a, b in zip(puntos, puntos[1:] + puntos[:1]) if a != b]
        area = 0.5 * fsum(x * v - y * u for (x, y), (u, v) in pares)
        if area == 0:
            raise ValueError("Se encontró un anillo degenerado.")
        # En cada componente, la región interior queda a la izquierda al
        # avanzar sobre su borde (exterior antihorario y huecos horarios).
        if (area > 0) != (i == 0):
            pares = [(b, a) for a, b in pares]
            area *= -1
        lados.extend(pares)
        areas.append(area)
    return (ox, oy), lados, fsum(areas)


def _interior(x, y, lados):
    """Paridad de cruces de un rayo horizontal, incluidos posibles huecos."""
    dentro = False
    for (a, b), (c, d) in lados:
        if (b > y) != (d > y) and x < a + (y - b) * (c - a) / (d - b):
            dentro = not dentro
    return dentro


def _cortes_circulos(centros, radio, angulos):
    # Un arco sólo cambia de cubierto a expuesto en un cruce de circunferencias.
    for i, (x, y) in enumerate(centros):
        for j in range(i):
            u, v = centros[j]
            d = hypot(u - x, v - y)
            if d > 2 * radio:
                continue
            direccion = atan2(v - y, u - x)
            apertura = acos(min(1.0, d / (2 * radio)))
            for signo in (-1, 1):
                angulos[i].append((direccion + signo * apertura) % tau)
                angulos[j].append((direccion + tau / 2 + signo * apertura) % tau)


def _area_union(lados, centros, radio):
    """Suma las integrales (x dy - y dx)/2 de los bordes de la intersección."""
    radio2 = radio * radio
    contribuciones = []
    angulos = [[0.0, tau] for _ in centros]
    _cortes_circulos(centros, radio, angulos)
    for (x, y), (u, v) in lados:
        dx, dy = u - x, v - y
        largo = hypot(dx, dy)
        ux, uy = dx / largo, dy / largo
        intervalos = []
        for j, (cx, cy) in enumerate(centros):
            # Intersección de la recta parametrizada por longitud con el disco.
            proy = (cx - x) * ux + (cy - y) * uy
            dist = abs((cx - x) * uy - (cy - y) * ux)
            if dist > radio:
                continue
            mitad = sqrt((radio - dist) * (radio + dist))
            a, b = proy - mitad, proy + mitad
            for t in (a, b):
                if 0 <= t <= largo:
                    angulos[j].append(atan2(y + t * uy - cy, x + t * ux - cx) % tau)
            if a < largo and b > 0:
                intervalos.append((max(0.0, a), min(largo, b)))
        # Unión de intervalos cubiertos sobre el lado. Su integral de Green
        # es proporcional a la longitud porque x dy - y dx es constante allí.
        extremo = longitud = 0.0
        for a, b in sorted(intervalos):
            longitud += max(0.0, b - max(a, extremo))
            extremo = max(extremo, b)
        contribuciones.append((x * uy - y * ux) * longitud)

    for i, (cx, cy) in enumerate(centros):
        cortes = sorted(set(angulos[i]))
        otros = centros[:i] + centros[i + 1:]
        for a, b in zip(cortes, cortes[1:]):
            # Entre cruces no cambia la pertenencia a los demás discos ni al
            # polígono. Un punto interior al arco clasifica el intervalo entero.
            medio = (a + b) / 2
            x = cx + radio * cos(medio)
            y = cy + radio * sin(medio)
            if not _interior(x, y, lados):
                continue
            if any((x - u) ** 2 + (y - v) ** 2 < radio2 for u, v in otros):
                continue
            amplitud = b - a
            contribuciones.append(
                radio2 * amplitud
                + 2 * radio * sin(amplitud / 2) * (cx * cos(medio) + cy * sin(medio))
            )
    return 0.5 * fsum(contribuciones)


def _medir(poligono, postes, radio):
    radio = float(radio)
    if not isfinite(radio) or radio < 0:
        raise ValueError("El radio debe ser finito y no negativo.")
    centros = list(dict.fromkeys(map(_punto, postes)))
    areas, cubiertas = [], []
    for anillos in _anillos(poligono):
        (ox, oy), lados, area = _preparar(anillos)
        areas.append(area)
        # Se descartan únicamente círculos cuya caja no toca la del polígono.
        xs, ys = zip(*(a for a, _ in lados))
        xmin, xmax = min(xs) - radio, max(xs) + radio
        ymin, ymax = min(ys) - radio, max(ys) + radio
        trasladados = ((x - ox, y - oy) for x, y in centros)
        locales = [(x, y) for x, y in trasladados if xmin <= x <= xmax and ymin <= y <= ymax]
        cubierta = _area_union(lados, locales, radio) if locales and radio else 0.0
        # El redondeo en un borde tangente puede exceder los límites por unos ulp.
        cubiertas.append(min(area, max(0.0, cubierta)))
    area_total = fsum(areas)
    if area_total <= 0:
        raise ValueError("La celda debe tener área positiva.")
    return fsum(cubiertas), area_total


def area_cubierta(poligono, postes, radio=200.0):
    """Área de intersección del polígono y la unión de los discos de los postes.

    poligono admite una secuencia de vértices exteriores en orden perimetral
    (con o sin repetir el primero), o un Polygon/MultiPolygon válido de Shapely.
    postes es un iterable de pares (x, y). Incluya también centros exteriores
    cuyos discos penetren en la celda. Los postes repetidos cuentan una sola vez.
    El resultado está en unidades cuadradas del sistema de coordenadas.
    """
    return _medir(poligono, postes, radio)[0]


def proporcion_cubierta(poligono, postes, radio=200.0):
    """Fracción del área cubierta, entre 0 y 1. Parámetros como en area_cubierta."""
    cubierta, total = _medir(poligono, postes, radio)
    return cubierta / total
