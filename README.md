# sismos
Modelaje matemático para optimizar el colocamiento de bocinas de alerta sísmica en la Ciudad de México (CDMX).

## modelo matemático
Adaptamos el modelo de segregación de Schelling a este problema.


## fuentes de datos
- Datos de ruido generados con NoiseModelling en Java

- Densidad de población y población total de la CDMX separado en teselas de 500m


## supuestos
- suponemos un presupuesto fijo y limitado, por ende una cantidad fija de bocinas

- suponemos [ ] bocinas por tesela, y que estan espaciadas de la manera mas efectiva dentro de la misma tesela




## variables
p = poblacion por tesela (de los datos del gobierno)

P = poblacion total

n = numero de postes

r = Ruido por tesela (simulado con Noisemodelling)

v = nivel de volumen de bocina

s = umbral de sonido aceptado

S = ( r - v >= s ) , umbral de sonido suficiente o no suficiente. Variable binaria (TRUE o FALSE)

a = poblacion alertada





## logica
si S (la area esta alertada), entonces
A = A + p
si no, no se suma

buscamos maximizar A con determinado numero de n. Vamos a hacer el movimiento aleatorio de schelling y vamos a ver donde se estanca la curva de satisfaccion.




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
https://datos.cdmx.gob.mx/dataset/teselas-de-500-m-para-la-ciudad-de-mexico

### Bibliografía adicional
Bibliografía adicional de investigación y documentación está anexada en `documentacion`
