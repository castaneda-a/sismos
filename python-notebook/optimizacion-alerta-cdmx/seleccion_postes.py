"""Selección greedy de postes con actualización local de la población cubierta."""

from dataclasses import dataclass
import heapq
from math import fsum, isfinite
from operator import index


@dataclass
class ResultadoSeleccion:
    """Los historiales siguen el orden de instalación y las fracciones el de las teselas."""

    seleccionados: list
    ganancias: list
    acumulados: list
    fracciones: list
    mascaras: list
    poblacion_total: float
    motivo: str


def seleccionar_postes(poblaciones, candidatos_por_tesela, fraccion_cubierta, k,
                       *, n_candidatos=None):
    """Instala hasta k postes y maximiza la ganancia marginal en cada paso.

    poblaciones[h] es la población total de la tesela h. candidatos_por_tesela[h]
    contiene, en orden fijo, todos los sitios cuyo disco puede cubrir parte
    de h. Cada sitio tiene un ID global entero entre 0 y n_candidatos - 1.
    Por ejemplo, un mismo vértice figura con el mismo ID en sus tres hexágonos.

    fraccion_cubierta(h, mascara) devuelve el área de la unión de los discos
    recortada por h, dividida por el área de h. El bit i de la máscara indica
    si está seleccionado el sitio candidatos_por_tesela[h][i]. La máscara
    vacía tiene fracción cero. n_candidatos permite incluir sitios aislados.

    La ganancia de un sitio se obtiene sumando P_h * (f_h(nueva) - f_h(actual)).
    La cola escoge la mayor ganancia y, ante igualdad, el menor ID global.
    Tras cada instalación sólo se recalcula la geometría de las teselas
    afectadas. La selección termina por presupuesto o por cobertura completa
    de las teselas con población. Las ganancias representan habitantes
    esperados, por lo que conservan decimales.
    """
    poblacion = [float(p) for p in poblaciones]
    if any(not isfinite(p) or p < 0 for p in poblacion):
        raise ValueError("Las poblaciones deben ser finitas y no negativas.")
    sitios = [tuple(index(c) for c in fila) for fila in candidatos_por_tesela]
    if len(sitios) != len(poblacion):
        raise ValueError("Debe haber una fila de sitios por cada población.")
    if n_candidatos is None:
        n_candidatos = 1 + max((max(fila) for fila in sitios if fila), default=-1)
    n_candidatos, k = index(n_candidatos), index(k)
    if not 0 <= k <= n_candidatos:
        raise ValueError("El presupuesto debe estar entre cero y el total de sitios.")

    # Índice inverso: para cada sitio, identifica la tesela y el bit que activa.
    incidencias = [[] for _ in range(n_candidatos)]
    for h, fila in enumerate(sitios):
        if len(set(fila)) != len(fila):
            raise ValueError(f"Hay IDs de sitio repetidos en la tesela {h}.")
        for i, candidato in enumerate(fila):
            if not 0 <= candidato < n_candidatos:
                raise ValueError(f"ID de sitio fuera de rango en la tesela {h}.")
            incidencias[candidato].append((h, i))

    def evaluar(h, mascara, anterior):
        # Compensa únicamente errores de redondeo de la integración geométrica.
        tolerancia = 1e-12
        valor = float(fraccion_cubierta(h, mascara))
        if not isfinite(valor) or valor < anterior - tolerancia or valor > 1 + tolerancia:
            raise ValueError(f"Fracción inválida en la tesela {h}, máscara {mascara}: {valor}.")
        return 1.0 if valor >= 1 - tolerancia else max(anterior, valor)

    mascaras = [0] * len(sitios)
    fracciones = [0.0] * len(sitios)
    total = fsum(poblacion)
    pendientes = sum(p > 0 for p in poblacion)
    seleccionados, ganancias, acumulados = [], [], []
    if not pendientes or not k:
        motivo = "cobertura_total" if not pendientes else "presupuesto_agotado"
        return ResultadoSeleccion(seleccionados, ganancias, acumulados, fracciones,
                                  mascaras, total, motivo)

    # alternativas[h][i] guarda la fracción que alcanzaría h si se añadiera i.
    # Al elegir un sitio podemos reutilizar esa fracción como nueva base.
    alternativas = [
        [evaluar(h, 1 << i, 0.0) for i in range(len(fila))] if poblacion[h] else []
        for h, fila in enumerate(sitios)
    ]

    def ganancia(candidato):
        return fsum(poblacion[h] * (alternativas[h][i] - fracciones[h])
                    for h, i in incidencias[candidato] if poblacion[h])

    # Las versiones distinguen las entradas vigentes de las obsoletas sin
    # buscar ni borrar elementos intermedios de la cola de prioridad.
    versiones = [0] * n_candidatos
    cola = [(-ganancia(c), c, 0) for c in range(n_candidatos)]
    heapq.heapify(cola)
    usados = set()
    acumulado = compensacion = 0.0

    while len(seleccionados) < k and pendientes:
        negativa, elegido, version = heapq.heappop(cola)
        if elegido in usados or version != versiones[elegido]:
            continue
        usados.add(elegido)
        seleccionados.append(elegido)
        ganancias.append(-negativa)
        # Suma compensada para conservar precisión en el historial acumulado.
        incremento = -negativa - compensacion
        siguiente = acumulado + incremento
        compensacion = (siguiente - acumulado) - incremento
        acumulado = siguiente
        afectados = set()
        for h, i in incidencias[elegido]:
            mascaras[h] |= 1 << i
            if not poblacion[h] or fracciones[h] == 1.0:
                continue
            nueva = alternativas[h][i]
            fracciones[h] = nueva
            if nueva == 1.0:
                pendientes -= 1
            if len(seleccionados) == k:
                continue
            for j, otro in enumerate(sitios[h]):
                if otro not in usados:
                    alternativas[h][j] = (1.0 if nueva == 1.0 else
                                           evaluar(h, mascaras[h] | (1 << j), nueva))
                    afectados.add(otro)
        acumulados.append(acumulado if pendientes else total)
        for otro in afectados:
            versiones[otro] += 1
            heapq.heappush(cola, (-ganancia(otro), otro, versiones[otro]))

    # La cobertura física de las teselas vacías también queda disponible para
    # los mapas, aunque no influya en la decisión de instalar ningún poste.
    for h, p in enumerate(poblacion):
        if p == 0 and mascaras[h]:
            fracciones[h] = evaluar(h, mascaras[h], 0.0)
    motivo = "cobertura_total" if not pendientes else "presupuesto_agotado"
    return ResultadoSeleccion(seleccionados, ganancias, acumulados, fracciones,
                              mascaras, total, motivo)
