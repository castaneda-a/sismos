# Sismos
Modelaje matemático para optimizar el colocamiento de bocinas de alerta sísmica en la Ciudad de México (CDMX).

## Estructura del proyecto
```text
sismos/
├── datos/          Capas geográficas de la CDMX y resultados en CSV
├── src/            Código fuente de los modelos en Python
├── notebooks/      Cuaderno principal con análisis, gráficas y pruebas
├── dashboard/      Mapa web interactivo para presentar los resultados
└── docs/           Reporte técnico en LaTeX y diagrama del algoritmo
```

- Para ver los resultados directo en el navegador, abre [`dashboard/dist/index.html`](dashboard/dist/index.html).
- Para instalar el entorno y ejecutar el cuaderno:
  ```bash
  uv sync
  uv run jupyter lab notebooks/optimizacion_altoparlantes.ipynb
  ```

## Modelos matemáticos
Vamos a comparar dos modelos matemáticos para optimizar el posicionamiento de alertas sísmicas en la CDMX. Ambos evalúan cuántos habitantes cubre un conjunto de bocinas de radio `200 m` sin contar doble las áreas donde se traslapan dos o más señales.
1. El modelo greedy
2. Recocido simulado
    - partiendo desde solución aleatoria
    - partiendo desde solución greedy

### Modelo greedy
Selecciona, en cada iteración, la ubicación que genera el mayor incremento inmediato en la población cubierta (`ganancia`). Una vez instalado un altoparlante, no lo retira.

Para ser rápido, guarda las ganancias en una cola ordenada y, al instalar un poste, solo vuelve a calcular los hexágonos alcanzados por ese punto.

### Modelo Recocido
Comienza con la solución de Greedy o solución aleatoria (manteniendo fija la cantidad `k` de postes) y posteriormente permite intercambiar ubicaciones (`sale` por `entra`). Incluso puede aceptar temporalmente intercambios que reducen la cobertura, con el objetivo de explorar otras configuraciones y evitar quedarse limitado a la solución inicial.

Acepta siempre las mejoras y acepta pérdidas temporales con probabilidad `exp(delta / t)`. La temperatura `t` baja gradualmente durante la corrida mientras se guarda la mejor solución encontrada.


## Fuente de datos
- ### Densidad de población y población total de la CDMX separado en teselas de 500 metros (2010)
    - teselas de 500 m: 500 m es tanto la altura como la distancia exacta entre los centros de dos hexágonos vecinos. Son hexágonos de las siguientes propiedades
        
        - altura: 500 m

        - ancho total (vertice a vertice): 577.35 m

        - lado: 288.68 m

        - apotema: 250 m

        - area: 216,506.35 m² = 21.65 ha

    - estan en sistema de coordenadas UTM

    - atributos:
        | Atributo | Tipo en DBF | Significado | Rango / valores observados |
        |---|---|---|---|
        | `Count_` | Entero (N 10,0) | ID de la tesela | [ 1, 3,623 ] |
        | `Sum_POB1` | Entero (N 10,0) | Población dentro del hexágono | [ 1, 14,471 ] |
        | `sup_ha` | Decimal (N 11,3) | Superficie de la tesela en hectáreas, constante | 21.651 |
        | `den_ha` | Decimal (N 11,3) | Densidad (poblacion / superficie) | [ 0.046, 668.376 ] |

    - poblacion total: 8,810,428 (suma de poblaciones individuales)
    
    - area total: 784,402,506.05 m2 = 78,437.95 ha = 784.4025 km2


## supuestos
- suponemos un presupuesto fijo y limitado, por ende una cantidad fija de bocinas.

- cada poste tiene mismo radio de cobertura. Ignoramos ruido.

- la poblacion se distribuye uniformemente en la tesela

- ignoramos la elevacion del terreno y lo suponemos plano (2D)

- Posible instalar postes en vertices y centros de las teselas hexagonales sin importar limitaciones reales. Solo pondremos los postes en esos puntos y no libremente.

- las teselas vacías de población no pueden tener una bocina. La superficie de estas teselas no se cuenta.

- datos desactualizados del 2010

- suponemos poblacion fija, ignoramos el movimiento de poblaciones (poblacion flotante) a traves del dia.

- Se considera numero de bocinas menor que numero de casillas



## variables

### Datos y malla (`teselas_candidatos.py`)
| Variable | Qué representa |
|---|---|
| `radio` | Alcance circular de cada poste (`200 m`). |
| `poblacion` | Habitantes dentro de cada hexágono (`Sum_POB1`). |
| `areas` | Superficie de cada hexágono en $\text{m}^2$. |
| `vertices` | Coordenadas de las 6 esquinas de cada hexágono. |
| `xy` | Coordenadas de los `11,864` puntos candidatos (`3,623` centros y `8,241` vértices). |
| `candidatos_por_tesela` | Los 7 sitios (centro y vértices) que alcanzan a cada hexágono. |
| `teselas_por_candidato` | Qué hexágonos alcanza cada sitio candidato. |
| `id_fuente` | Identificador original (`FID`) del hexágono en el archivo de datos. |

### Cálculo de cobertura (`geometria_cobertura.py`)
| Variable | Qué representa |
|---|---|
| `area_cubierta` | Área en $\text{m}^2$ cubierta dentro de un hexágono sin contar traslapes doble. |
| `proporcion_cubierta` | Fracción del hexágono cubierta por los postes (`0` a `1`). |
| `mascara` | Número de 7 bits (`0` a `127`) que indica qué sitios del hexágono están activos. |
| `fraccion_local` | Guarda en memoria la fracción ya calculada para cada pareja `(hexágono, mascara)`. |

### Modelo greedy (`seleccion_postes.py`)
| Variable | Qué representa |
|---|---|
| `k` | Presupuesto máximo de postes (`7,000`). |
| `fracciones` | Fracción cubierta actual de cada hexágono. |
| `alternativas` | Nueva fracción que tendría un hexágono si se agrega un sitio vecino. |
| `ganancia` | Habitantes adicionales que aporta instalar un sitio en ese momento. |
| `cola` | Lista ordenada por mayor ganancia para elegir rápido el siguiente poste. |
| `seleccionados` | Sitios elegidos en el orden en que se fueron instalando. |
| `ganancias` | Aporte en habitantes de cada poste al momento de instalarlo. |
| `acumulados` | Total de habitantes alertados acumulado paso a paso. |
| `poblacion_total` | Población total de la capa (`8,810,428`). |
| `motivo` | Razón por la que terminó (`presupuesto_agotado` o `cobertura_total`). |

### Modelo recocido simulado (`recocido_simulado.py`)
| Variable | Qué representa |
|---|---|
| `k` | Cantidad fija de postes en la solución (`7,000`). |
| `inicial` | Selección de arranque (aleatoria o la solución de greedy). |
| `pasos` | Número máximo de intercambios probados (`250,000`). |
| `temperatura_inicial`, `temperatura_final` | Temperatura inicial (`30.0`) y final (`0.1`) medidas en habitantes. |
| `semilla` | Semilla aleatoria fija (`42`) para repetir el mismo experimento. |
| `activos`, `libres` | Sitios con poste instalado y sitios disponibles sin poste. |
| `sale`, `entra` | Poste que se retira y sitio libre que se prueba en su lugar. |
| `delta` | Cambio neto en habitantes alertados tras el intercambio. |
| `t` | Temperatura actual en ese paso. |
| `seleccion` | Mejor conjunto de sitios encontrado durante toda la corrida. |
| `poblacion_alertada` | Total de habitantes cubiertos por esa mejor selección. |
| `aceptados`, `historial` | Conteo de intercambios aceptados y registro de avance de la corrida. |

### Dashboard web (`mapa_postes.py`, `panel_postes.html.j2`, `optimizar_dashboard.js`)
| Variable | Qué representa |
|---|---|
| `seleccion`, `corridas_sa` | Resultados de greedy y recocido que se muestran al abrir el mapa. |
| `tabla` / `area` | Las `128` coberturas posibles de un hexágono para recalcular rápido en el navegador. |
| `catalogo` | Posición (`lat`, `lon`, `x`, `y`), tipo (`centro` o `vértice`) y población cercana (`bruta`) de cada sitio. |
| `escenarios` | Capas comparables en el selector (*Greedy*, *Recocido desde azar*, *Recocido desde greedy*). |

### A futuro (NoiseModelling, aún no implementado)
- `r`: ruido por tesela (simulado con NoiseModelling).
- `S = ( r - v >= s )`: umbral de sonido suficiente o no suficiente (variable binaria).





## bibliografía y créditos
### datos poblacionales de CDMX
Datos oficiales proporcionados por el gobierno de México, de parte del Instituto de Planeación Democrática y Prospectiva (IPDP).

[página oficial](https://datos.cdmx.gob.mx/dataset/teselas-de-500-m-para-la-ciudad-de-mexico)


### NoiseModelling
Se puede utilizar a futuro para hacer un analisis considerando ruido. Esta libreria de Java, NoiseModelling, genera datos de ruido.

[repo](https://github.com/Universite-Gustave-Eiffel/NoiseModelling/pkgs/container/noisemodelling)

[página oficial](https://noise-planet.org/noisemodelling.html)
