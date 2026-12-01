"""Lee la malla poblacional de la CDMX y construye su catálogo de postes.

Las coordenadas y las longitudes están en metros de la proyección UTM 14N.
Los índices de teselas y candidatos comienzan en cero.
"""

from dataclasses import dataclass
from pathlib import Path

import geopandas as gpd
import numpy as np
import shapely


@dataclass
class Malla:
    """Geometría, población e índices espaciales del problema.

    `vertices[h]` contiene los seis vértices de h, en sentido antihorario,
    empezando por el más occidental. `xy[j]` es la posición del candidato j.
    Los primeros n candidatos son los n centros, uno por tesela en orden de
    lectura. En `candidatos_por_tesela[h]`, la posición 0 es su centro y
    las posiciones 1 a 6 corresponden a los vértices en el mismo orden.
    `teselas_por_candidato[j]` da los índices de TODAS las teselas que un
    poste en j puede cubrir. `id_fuente[h]` es el FID del registro original.
    """

    vertices: np.ndarray
    poblacion: np.ndarray
    xy: np.ndarray
    candidatos_por_tesela: np.ndarray
    teselas_por_candidato: tuple
    areas: np.ndarray
    crs: str
    id_fuente: np.ndarray
    radio: float


def _anillo(poligono):
    """Normaliza la orientación y el inicio sin redondear las coordenadas."""
    if poligono.geom_type != "Polygon" or len(poligono.interiors) != 0:
        raise ValueError("Se esperaba un polígono simple sin huecos por tesela.")
    xy = np.asarray(poligono.exterior.coords)[:-1, :2]
    if xy.shape != (6, 2):
        raise ValueError("La capa contiene una tesela que no tiene seis vértices.")
    if not poligono.exterior.is_ccw:
        xy = xy[::-1]
    return np.roll(xy, -np.argmin(xy[:, 0]), axis=0)


def _vertices_compartidos(vertices, tolerancia):
    """Asigna el mismo ID a las apariciones de un vértice a menos de 1 µm."""
    planos = vertices.reshape(-1, 2)
    puntos = shapely.points(planos)
    arbol = shapely.STRtree(puntos)
    indices, vecinos = arbol.query(puntos, predicate="dwithin", distance=tolerancia)

    # La primera aparición en el archivo representa cada posición física.
    # Consultar distancia evita separar dos puntos a ambos lados de un
    # límite de redondeo. Conservamos las coordenadas originales del primero.
    primeros = np.arange(len(planos))
    np.minimum.at(primeros, indices, vecinos)
    if np.any(primeros[indices] != primeros[vecinos]):
        raise ValueError("Hay un grupo ambiguo de vértices dentro de la tolerancia.")
    representantes, inverso = np.unique(primeros, return_inverse=True)
    return planos[representantes], inverso.reshape(vertices.shape[:2])


def preparar_teselas(ruta, radio=200.0):
    """Lee el .shp y verifica las condiciones geométricas del modelo.

    Lee Sum_POB1 sin imputar población. Comprueba que los anillos sean
    copias trasladadas de un hexágono regular de apotema 250 m y valida,
    mediante distancias espaciales en la capa, que todos los sitios con
    alcance sobre cada tesela sean su centro y sus seis vértices.

    Si otro archivo o radio modifica estas propiedades, avisa mediante una
    excepción para evitar aplicar las siete posiciones locales por error.
    Requiere NumPy, GeoPandas, Pyogrio y Shapely 2 con GEOS >= 3.10.
    """
    if not np.isfinite(radio) or radio <= 0:
        raise ValueError("El radio debe ser positivo y finito, expresado en metros.")

    capa = gpd.read_file(Path(ruta), engine="pyogrio", fid_as_index=True)
    if capa.crs is None or capa.crs.to_epsg() != 32614:
        raise ValueError("Se requiere WGS 84 / UTM zona 14N (EPSG:32614), en metros.")
    if capa.empty or capa.geometry.isna().any() or not capa.geometry.is_valid.all():
        raise ValueError("La capa está vacía o contiene geometrías ausentes o inválidas.")
    if "Sum_POB1" not in capa:
        raise ValueError("La capa carece del campo de población Sum_POB1.")
    poblacion = capa["Sum_POB1"].to_numpy(dtype=float)
    if not np.all(np.isfinite(poblacion) & (poblacion >= 0)):
        raise ValueError("Sum_POB1 contiene población ausente, negativa o no finita.")

    vertices = np.stack([_anillo(g) for g in capa.geometry])
    centros = shapely.get_coordinates(capa.geometry.centroid)
    areas = capa.geometry.area.to_numpy()
    locales = vertices - centros[:, None, :]
    lado = 500 / np.sqrt(3)
    longitudes = np.linalg.norm(vertices - np.roll(vertices, 1, axis=1), axis=2)
    tolerancia = 1e-6  # un micrómetro en coordenadas proyectadas
    if not (np.allclose(locales, locales[0], atol=tolerancia, rtol=0)
            and np.allclose(longitudes, lado, atol=tolerancia, rtol=0)
            and np.allclose(np.linalg.norm(locales, axis=2), lado, atol=tolerancia, rtol=0)):
        raise ValueError("La capa no es la malla de hexágonos regulares de apotema 250 m.")

    unicos, ids_vertices = _vertices_compartidos(vertices, tolerancia)
    n = len(capa)
    xy = np.vstack((centros, unicos))
    sitios = np.column_stack((np.arange(n), n + ids_vertices))

    # Verificación independiente de las incidencias. La distancia mínima del
    # punto al polígono incluye su interior y sus bordes. dwithin también
    # incluye tangencias: a 200 m no hay ninguna en esta malla.
    indice = shapely.STRtree(shapely.points(xy))
    filas, columnas = indice.query(capa.geometry.array, predicate="dwithin", distance=radio)
    esperadas = np.sort(sitios, axis=1).ravel()
    por_tesela = np.lexsort((columnas, filas))
    if (not np.array_equal(np.bincount(filas, minlength=n), np.full(n, 7))
            or not np.array_equal(columnas[por_tesela], esperadas)):
        raise ValueError("El radio o la malla dan incidencias distintas del centro y sus seis vértices.")

    vecindades = [[] for _ in range(len(xy))]
    for h, candidatos in enumerate(sitios):
        for j in candidatos:
            vecindades[j].append(h)
    return Malla(vertices, poblacion, xy, sitios, tuple(map(tuple, vecindades)),
                 areas, capa.crs.to_string(), capa.index.to_numpy(), float(radio))
