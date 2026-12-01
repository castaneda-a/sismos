"""Recocido simulado de cardinalidad fija para la cobertura poblacional."""
from dataclasses import dataclass
from math import exp, fsum, isfinite, log
from operator import index
from random import Random


@dataclass
class ResultadoRecocido:
    seleccion: tuple
    fracciones: tuple
    poblacion_alertada: float
    poblacion_inicial: float
    aceptados: int
    historial: list


def recocido_simulado(malla, fraccion_local, k, *, inicial=None, pasos=250_000,
                      temperatura_inicial=30., temperatura_final=0.1, semilla=42):
    """Devuelve la mejor selección visitada, incluida la selección inicial.

    Sin 'inicial', arranca con k sitios al azar, sin reemplazo. Las temperaturas
    se expresan en habitantes. El callback fraccion_local(h, mascara) comparte
    la geometría del greedy y puede almacenar en caché sus resultados.
    """
    n = len(malla.xy)
    k, pasos = index(k), index(pasos)
    if not 0 <= k <= n or pasos < 2:
        raise ValueError("Se requiere 0 <= k <= número de sitios y al menos dos pasos.")
    if not (0 < temperatura_final <= temperatura_inicial and isfinite(temperatura_inicial)):
        raise ValueError("Se requiere 0 < temperatura_final <= temperatura_inicial finita.")
    rng = Random(semilla)
    activos = (rng.sample(range(n), k) if inicial is None
               else [index(j) for j in inicial])
    conjunto = set(activos)
    if len(activos) != k or len(conjunto) != k or any(j < 0 or j >= n for j in conjunto):
        raise ValueError("La selección inicial debe contener k sitios válidos y distintos.")
    libres = [j for j in range(n) if j not in conjunto]

    incidencias = [[] for _ in range(n)]
    for h, fila in enumerate(malla.candidatos_por_tesela):
        for b, j in enumerate(fila):
            incidencias[j].append((h, 1 << b))

    def mascaras_de(sitios):
        mascaras = [0] * len(malla.poblacion)
        for j in sitios:
            for h, bit in incidencias[j]:
                mascaras[h] |= bit
        return mascaras

    def coberturas(mascaras):
        return [fraccion_local(h, mascara) for h, mascara in enumerate(mascaras)]

    poblacion = list(map(float, malla.poblacion))
    mascaras = mascaras_de(activos)
    fracciones = coberturas(mascaras)
    actual = inicio = mejor = fsum(p*f for p, f in zip(poblacion, fracciones))
    total = fsum(poblacion)
    mejores = activos.copy()
    aceptados = 0
    historial = [(0, temperatura_inicial, actual, mejor)]
    intervalo = max(1, pasos // 200)
    pendiente = (log(temperatura_final) - log(temperatura_inicial)) / (pasos - 1)
    for paso in range(1, pasos + 1):
        if not activos or not libres or mejor >= total - 1e-8:
            break
        t = temperatura_inicial * exp(pendiente * (paso - 1))
        # Cada intercambio y su inverso tienen la misma probabilidad de propuesta.
        i, j = rng.randrange(k), rng.randrange(n-k)
        sale, entra = activos[i], libres[j]
        cambios = {h: mascaras[h] & ~bit for h, bit in incidencias[sale]}
        for h, bit in incidencias[entra]:
            # Un solo cálculo conjunto si ambos sitios afectan a la misma tesela.
            cambios[h] = cambios.get(h, mascaras[h]) | bit
        nuevas = {h: fraccion_local(h, mascara) for h, mascara in cambios.items()}
        delta = fsum(poblacion[h] * (f - fracciones[h]) for h, f in nuevas.items())
        if delta >= 0 or rng.random() < exp(delta / t):
            activos[i], libres[j] = entra, sale
            for h, mascara in cambios.items():
                mascaras[h], fracciones[h] = mascara, nuevas[h]
            aceptados += 1
            actual += delta
            if actual > mejor:
                mejor, mejores = actual, activos.copy()
        if paso % intervalo == 0 or paso == pasos or mejor >= total - 1e-8:
            historial.append((paso, t, actual, mejor))

    # Reevaluación completa del mejor conjunto para reportar el objetivo.
    finales = tuple(coberturas(mascaras_de(mejores)))
    objetivo = fsum(p*f for p, f in zip(poblacion, finales))
    return ResultadoRecocido(tuple(sorted(mejores)), finales, objetivo, inicio,
                             aceptados, historial)
