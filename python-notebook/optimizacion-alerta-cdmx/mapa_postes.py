"""Dashboard comparativo de las selecciones de postes. La cartografía se descarga al navegar."""
from math import pi
from pathlib import Path

import numpy as np
from bokeh.embed import components
from bokeh.models import ColumnDataSource, CustomJS, HoverTool, Range1d, TapTool, WMTSTileSource
from bokeh.plotting import figure
from bokeh.resources import INLINE
from jinja2 import Environment, FileSystemLoader, select_autoescape
from matplotlib import colors
from pyproj import Transformer


def generar_mapa(malla, seleccion, fracciones, destino, *, corridas_sa=None):
    """Representa en Web Mercator los resultados calculados en UTM zona 14N."""
    datos = seleccion.reset_index(drop=True)
    ids = datos.id_sitio.to_numpy(dtype=int)
    orden = datos.orden.to_numpy(dtype=int)
    if not np.array_equal(orden, np.arange(1, len(ids) + 1)):
        raise ValueError("Se requiere una selección ordenada por instalación.")

    proyectar = Transformer.from_crs(malla.crs, 3857, always_xy=True).transform
    geograficas = Transformer.from_crs(malla.crs, 4326, always_xy=True).transform
    def datos_postes(sitios):
        # Un vértice cubre un sector de 120 grados en cada hexágono incidente.
        areas = np.where(sitios < len(malla.poblacion), 1., 1 / 3) * pi * malla.radio**2
        bruta = [area * sum(malla.poblacion[h] / malla.areas[h]
                            for h in malla.teselas_por_candidato[j])
                 for j, area in zip(sitios, areas)]
        este, norte = malla.xy[sitios].T
        x, y = proyectar(este, norte)
        lon, lat = geograficas(este, norte)
        r = np.hypot(*(np.array(proyectar(este+malla.radio, norte)) - [x,y]))
        return dict(x=x.tolist(), y=y.tolist(), orden=list(range(1,len(sitios)+1)),
                    sitio=sitios.tolist(), tipo=np.where(sitios<len(malla.poblacion),
                    "centro","vértice").tolist(), bruta=list(map(float,bruta)),
                    fid=["|".join(str(malla.id_fuente[h]) for h in malla.teselas_por_candidato[j])
                         for j in sitios], lat=lat.tolist(), lon=lon.tolist(), radio_mapa=r.tolist())
    fuente = ColumnDataSource(datos_postes(ids), name="postes")
    fuente.data["ganancia"] = datos.ganancia_habitantes.tolist()
    hx, hy = proyectar(malla.vertices[:,:,0], malla.vertices[:,:,1])
    def limites(v):
        return Range1d(float(v.min())-2200, float(v.max())+2200)
    p = figure(name="mapa", x_axis_type="mercator", y_axis_type="mercator",
               x_range=limites(hx), y_range=limites(hy), sizing_mode="stretch_both",
               tools="pan,wheel_zoom,reset", active_scroll="wheel_zoom",
               active_drag="pan", toolbar_location=None, min_border=0,
               background_fill_color="#e9eeeb", outline_line_color=None)
    p.axis.visible = False
    p.grid.visible = False
    p.add_tile(WMTSTileSource(
        url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{Z}/{Y}/{X}",
        attribution="Esri, HERE, Garmin, USGS, Intermap, INCREMENT P, OpenStreetMap contributors",
        max_zoom=19))
    paleta = colors.LinearSegmentedColormap.from_list("cobertura", ["#f7fbef","#72c4b7","#11746d"])
    p.patches(xs=hx.tolist(), ys=hy.tolist(), name="teselas",
              fill_color=[colors.to_hex(c) for c in paleta(np.asarray(fracciones))],
              fill_alpha=0.27, line_alpha=0.22, line_color="#236b68", line_width=0.5)
    puntos = p.scatter("x","y",source=fuente,name="marcas",size=2, color="#a8381c",
                       fill_alpha=0.76,line_color=None,nonselection_alpha=0.68)
    p.x_range.js_on_change("end", CustomJS(args=dict(p=p, marcas=puntos), code="""
        const mPorPixel=(p.x_range.end-p.x_range.start)/p.inner_width;
        marcas.glyph.size=Math.max(2,Math.min(8,100/mPorPixel));
    """))
    foco = ColumnDataSource(dict(x=[],y=[],r=[]),name="foco")
    p.circle("x","y",radius="r",source=foco,fill_color="#ffaf42",fill_alpha=0.26,
             line_color="#9f361b",line_width=2)
    p.scatter("x","y",source=foco,size=10,color="#94351e",line_color="white")
    tap = TapTool(renderers=[puntos])
    p.add_tools(tap, HoverTool(renderers=[puntos],tooltips=[("Poste","@orden · @tipo"),
               ("Habitantes en su radio","@bruta{0,0.0}")]))
    p.toolbar.active_tap = tap
    fuente.selected.js_on_change("indices", CustomJS(code="window.actualizarFicha();"))
    script, div = components(p)
    total = float(datos.habitantes_acumulados.iloc[-1])
    def escenario(sitios, cobertura, habitantes, postes=None):
        if not np.isclose(np.dot(malla.poblacion, cobertura), habitantes, atol=1e-5, rtol=0):
            raise ValueError("La cobertura por tesela no coincide con el total del método.")
        return dict(postes=postes, habitantes=f"{habitantes:,.0f}",
                    porcentaje=f"{habitantes/sum(malla.poblacion):.2%}",
                    cantidad=len(sitios), colores=[colors.to_hex(c) for c in paleta(np.asarray(cobertura))])
    escenarios = {"Greedy": escenario(ids, fracciones, total)}
    for nombre, corrida in (corridas_sa or {}).items():
        sitios = np.asarray(corrida.seleccion, dtype=int)
        escenarios[nombre] = escenario(sitios, corrida.fracciones, corrida.poblacion_alertada,
                                       datos_postes(sitios))
    entorno = Environment(loader=FileSystemLoader(Path(__file__).parent),
                          autoescape=select_autoescape(default=True))
    pagina = entorno.get_template("panel_postes.html.j2").render(
        escenarios=escenarios, recursos=INLINE.render(), script=script, mapa=div, k=len(ids),
        numero=f"{len(ids):,}", poblacion=f"{total:,.0f}",
        porcentaje=f"{total/sum(malla.poblacion):.2%}", teselas=f"{len(hx):,}",
        universo=f"{sum(malla.poblacion):,.0f}")
    destino = Path(destino)
    destino.write_text(pagina,encoding="utf-8")
    return destino


