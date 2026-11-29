# sismos
Modelaje matemático para optimizar el colocamiento de bocinas de alerta sísmica en la Ciudad de México (CDMX).

## modelo matemático
Adaptamos el modelo de segregación de Schelling a este problema.


## fuentes de datos
- ### Densidad de población y población total de la CDMX separado en teselas de 500 metros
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


- ### Datos de ruido generados con NoiseModelling en Java


## supuestos
- suponemos un presupuesto fijo y limitado, por ende una cantidad fija de bocinas.

- suponemos que por tesela hay un valor fijo promedio de sonido y de volumen de bocinas. El ruido se calcula con un promedio de los datos simulados con NoiseModelling, y el volumen
de bocinas depende de la cantidad de bocinas por tesela.

- las teselas vacías de población no pueden tener una bocina. La superficie de estas teselas no se cuenta.




## variables
p = poblacion por tesela (de los datos del gobierno)

P = poblacion total

n = numero de postes

r = Ruido por tesela (simulado con Noisemodelling)

v = nivel de volumen de bocina

s = umbral de sonido aceptado

S = ( r - v >= s ) , umbral de sonido suficiente o no suficiente. Variable binaria (TRUE o FALSE)

a = poblacion alertada

A = poblacion alertada total

F = A / P 100% = porcentaje total de personas alertadas




## logica
si S (la area esta alertada), entonces
A = A + p
si no, no se suma

buscamos maximizar A con determinado numero de n. Vamos a hacer el movimiento aleatorio de schelling y vamos a ver donde se estanca la curva de proporción final F.




### preguntas
- cuantas bocinas por tesela suponer? hacer analisis dependiendo de la poblacion total, y ver si hacemos un nivel de satisfaccion. Tambien puede ser que sea dividiendo las teselas en fracciones proporcionales a la tesela grande (una de 500m la dividimos en 10 de 50m, y cada una tiene 1/10 de la poblacion de la original de 500m que si tenemos)

- idea posiblemente descartada:

    Vamos a hacer el movimiento aleatorio de schelling hasta que se cumpla nuestro D, pero con un limite de iteraciones I. si no se cumplio D en I iteraciones, entonces bajamos D y volvemos a intentar.

    A = poblacion alertada deseada (supuesta por nosotros, por ejemplo 95%, para esto ver PT = poblacion total, y sacarlo) 

    I = numero limite de iteraciones














## créditos
### Parable of The Polygons
Nos basamos en el juego de Vi Hart y de Nicky Case para representar el módelo de Schelling de manera visualmente atractiva, simple, divertida y muy digerible.

[repo](https://github.com/ncase/polygons)

[página oficial para jugar](https://ncase.me/polygons/)


### NoiseModelling
Utilizamos la libreria de Java, NoiseModelling, para simular datos de ruido en la CDMX.

[repo](https://github.com/Universite-Gustave-Eiffel/NoiseModelling/pkgs/container/noisemodelling)

[página oficial](https://noise-planet.org/noisemodelling.html)


### datos poblacionales de CDMX
Datos oficiales proporcionados por el gobierno de México, de parte del Instituto de Planeación Democrática y Prospectiva (IPDP).

[página oficial](https://datos.cdmx.gob.mx/dataset/teselas-de-500-m-para-la-ciudad-de-mexico)

### Bibliografía adicional
Bibliografía adicional de investigación y documentación está anexada en `documentacion`
