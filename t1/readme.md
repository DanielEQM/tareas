# Tarea 1: Microservicios con FastAPI y PostgreSQL

Son dos servicios, un servicio tiene una lista de animes (`nano1: puerto 5000`) y el otro administra casas de animación (`nano2: puerto 5001`).

`nano2` consulta a `nano1` para mostrar los animes que ha hecho dicha casa animadora.

## Levantar tarea

Los servicios comparten una red externa de Docker, por lo que hay que crearla primero.

```bash
docker network create tarea1
```

Luego puede levantar cada servicio por separado o todo junto, según preferencia.
En ambos casos se usa `-d` para levantar en segundo plano.

### Levantar por separado
Levanta nano1 (servicio con lista de animes)
```bash
cd nano1 && docker compose up --build -d
```
Levanta nano2 (servicio con lista de casas de animación)
```bash
cd nano2 && docker compose up --build -d
```
Levanta el sistema de logs que usa `promtail - loki - grafana`
```bash
cd logs && docker compose up --build -d
```

### Levantar junto
O pueden levantar todo junto usando:
```bash
docker compose up --build -d
```

La documentación de cada microservicio queda en `localhost:5000/docs` y `localhost:5001/docs`

## Poblar base de datos

Con ambos servicios levantados, pueden usar el `seed.sh` dentro de la carpeta `seeds` para poblar unos 15 datos de animes y 4 casas de animación.

Para el bash se uso `jq` que permite leer y obtener información de archivos `.json` que se usan. Si es que no se tiene instalado, pueden usar el siguiente comando:

```bash
sudo apt install jq
```

Ahora si se puede poblar la base de datos usando:

```bash
cd seeds && bash seed.sh
```

## Sistema de logs

Ahora podemos entrar entrar a grafana a través de `localhost:3000`. Una vez dentro pedira usuario y contraseña, en ambos casos sera `admin`. Luego pedira cambiar la contraseña, pero basta con repetir `admin` otra vez.

Ahora se puede ir a la sección `explore` y usar Loki para ver los logs.

Podemos agregar una query del siguiente estilo:

```
{container="nano1"} |= ``
```

En este caso para ver los logs del servicio nano1.

## 🚨 Declaración de uso de IA

* Para la poblacion de datos, asi como los datos de animes y casa de animación fue buscado con IA.
* Para la configuración de los logs también se uso IA para explicar como configurarlo y emplearlo.
* Se usaron templates de ejemplos para crear el servicio nano1.