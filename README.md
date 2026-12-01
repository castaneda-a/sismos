# Sismos
Modelaje matemático para optimizar el colocamiento de bocinas de alerta sísmica en la Ciudad de México (CDMX).

## Modelos matemáticos
Vamos a comparar dos modelos matemáticos para optimizar el posicionamiento de alertas sísmicas en la CDMX. 
1. El modelo greedy
2. Recocido simulado
    - partiendo desde solución aleatoria
    - partiendo desde desde solución greedy

### Modelo greedy
    Selecciona, en cada iteración, la ubicación que genera el mayor incremento inmediato en la población cubierta. Una vez instalado un altoparlante, no lo retira.

### Modelo Recocido
    Comienza con la solución de Greedy o solución aleatoria y posteriormente permite intercambiar ubicaciones. Incluso puede aceptar temporalmente intercambios que reducen la cobertura, con el objetivo de explorar otras configuraciones y evitar quedarse limitado a la solución inicial.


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
p = poblacion por tesela (de los datos del gobierno)

P = poblacion total

n = numero de postes

r = Ruido por tesela (simulado con Noisemodelling)

S = ( r - v >= s ) , umbral de sonido suficiente o no suficiente. Variable binaria (TRUE o FALSE)

a = poblacion alertada

A = poblacion alertada total

F = A / P 100% = porcentaje total de personas alertadas





## bibliografía y créditos
### datos poblacionales de CDMX
Datos oficiales proporcionados por el gobierno de México, de parte del Instituto de Planeación Democrática y Prospectiva (IPDP).

[página oficial](https://datos.cdmx.gob.mx/dataset/teselas-de-500-m-para-la-ciudad-de-mexico)


### NoiseModelling
Se puede utilizar a futuro para hacer un analisis considerando ruido. Esta libreria de Java, NoiseModelling, genera datos de ruido.

[repo](https://github.com/Universite-Gustave-Eiffel/NoiseModelling/pkgs/container/noisemodelling)

[página oficial](https://noise-planet.org/noisemodelling.html)

