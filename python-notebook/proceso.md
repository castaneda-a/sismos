# proceso de codigo
El código se va a dividir en las siguientes etapas:

1. Modelo de juguete

2. Modelo M0

3. Modelo M1


## Modelo de juguete
En esta etapa se hacen simplificaciones del problema y se trabaja con una cuadricula pequeña y datos pequeños, simplemente con fin ilustrativo y didáctico. El modelo de juguete no está en esta sección de python, se incluye en la sección de presentación y está en js basado en el código de Nicky Case.

### supuestos 
    - No se considera el ruido

    - Se considera numero de bocinas menor que numero de casillas


## Modelo M0
En esta etapa del modelo ya se construye la red que se va a usar para el conjunto de datos real

### supuestos
    - se considera un sistema de grafos para establecer las relaciones no cuadriculares (hexagonales) entre las casillas

    - no se considera el ruido


## Modelo M1
En esta etapa del modelo ya se consideran variables más avanzadas, en este caso el ruido que afecta con el alcance del volumen de las bocinas sobre las casillas cercanas.

### supuestos
    - se considera un sistema de grafos para establecer las relaciones no cuadriculares (hexagonales) entre las casillas

    - Se considera el ruido