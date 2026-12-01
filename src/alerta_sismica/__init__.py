"""Módulos de modelado geométrico y optimización de cobertura sísmica en la CDMX."""

from .geometria_cobertura import area_cubierta, proporcion_cubierta
from .recocido_simulado import ResultadoRecocido, recocido_simulado
from .seleccion_postes import ResultadoSeleccion, seleccionar_postes
from .teselas_candidatos import Malla, preparar_teselas

__all__ = [
    "Malla",
    "ResultadoRecocido",
    "ResultadoSeleccion",
    "area_cubierta",
    "preparar_teselas",
    "proporcion_cubierta",
    "recocido_simulado",
    "seleccionar_postes",
]
