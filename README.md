# EXAMEN III PARCIAL – GRUPO 2

**Asignatura:** Arquitectura de Computadoras  
**Catedrático:** Ing. Ricardo Lagos  
**Modalidad:** Desarrollo grupal con entrega individual

---

## Integrantes del grupo

| N.º | Integrante | Número de cuenta |
|---:|---|---|
| 1 | Jeancarlo Murillo Ortiz | 202210060019 |
| 2 | Olman Darío Peña Espinal | 202510010127 |
| 3 | Brayan Adonay Cedillo Mayorga | 202310010645 |
| 4 | Edwin Daniel Díaz Orellana | 202130030079 |
| 5 | Carlos Josué López | 202430060683 |
| 6 | David Alonso Padilla Bizuela | 202430010027 |
| 7 | Alexis Joel Márquez Vásquez | 202230060291 |

---

## 1. Objetivo del proyecto

Construir una aplicación distribuida utilizando Docker Compose, aplicando los temas estudiados en el tercer parcial: paralelismo, límites de recursos, arquitectura cliente-servidor, escalamiento horizontal, alta disponibilidad, segmentación de red, seguridad y monitoreo.

El proyecto utiliza Nginx como proxy inverso y balanceador de carga, tres réplicas de una API desarrollada con Python y Flask, Redis para almacenar el contador de visitas, Uptime Kuma para monitorear el proxy y Netshoot para realizar pruebas de conectividad.

## 2. Arquitectura del sistema

El usuario accede a la aplicación mediante el puerto `802`. Nginx recibe las solicitudes y las distribuye entre las tres réplicas de Flask. Cada réplica consulta Redis para incrementar y obtener el contador de visitas. Uptime Kuma comprueba la disponibilidad del proxy y Netshoot se utiliza para probar la conectividad y el aislamiento de las redes.

![Diagrama de arquitectura del Grupo 2](evidencias/Diagrama.png)

### 2.1 Servicios utilizados

| Servicio | Imagen o tecnología | Función | Red |
|---|---|---|---|
| proxy | `nginx:1.27-alpine` | Recibe solicitudes y las distribuye entre las API. | DMZ e interna |
| api | Python, Flask y Gunicorn | Procesa las solicitudes y devuelve JSON. Se ejecuta en tres réplicas. | Interna |
| redis | `redis:7-alpine` | Guarda el contador de visitas y utiliza autenticación por contraseña. | Interna |
| monitor | `louislam/uptime-kuma:1` | Comprueba la disponibilidad del proxy. | DMZ |
| client | `nicolaka/netshoot:latest` | Permite realizar pruebas de red. | DMZ |

### 2.2 Redes y puertos

| Elemento | Configuración |
|---|---|
| Red DMZ | `172.30.10.0/24` |
| Red interna | `172.30.20.0/24`, declarada con `internal: true` |
| Proxy Nginx | Puerto publicado `802`, dirigido al puerto interno `80` |
| API Flask | Puerto interno `5000`, sin publicación directa |
| Uptime Kuma | Puerto publicado `3021`, dirigido al puerto interno `3001` |
| Redis | Puerto interno `6379`, sin publicación al host |

La red DMZ permite el acceso al proxy y al monitor. La red interna conecta Nginx, las tres réplicas de la API y Redis. El cliente Netshoot está conectado a la DMZ y se utiliza para comprobar que no puede acceder directamente a Redis.

## 3. Requisitos previos

- Docker Desktop instalado y en ejecución.
- Docker Compose disponible desde PowerShell.
- El proyecto descargado en el equipo.
- El archivo `.env` creado a partir de `.env.example`.

## 4. Instrucciones para ejecutar el proyecto

Desde PowerShell, abrir la carpeta del proyecto y ejecutar:

```powershell
Copy-Item .env.example .env
```

Revisar el archivo `.env` y comprobar que exista la variable `REDIS_PASSWORD`.

Construir y levantar los servicios con tres réplicas de la API:

```powershell
docker compose up -d --build --scale api=3
```

Comprobar el estado de los contenedores:

```powershell
docker compose ps
```

Para probar la aplicación desde el navegador, ingresar a:

- API mediante Nginx: http://localhost:802
- Panel de Uptime Kuma: http://localhost:3021

La API devuelve una respuesta JSON con el hostname de la réplica que atendió la solicitud y el número de visitas almacenado en Redis.

Para detener los servicios:

```powershell
docker compose down
```

## 5. Evidencias de las pruebas realizadas

A continuación se presentan las capturas de las pruebas solicitadas. Cada una muestra el comando utilizado y el resultado observado durante la ejecución del proyecto.

### Evidencia 1. Servicios en ejecución

Se ejecutó `docker compose ps` para revisar los contenedores. En la captura se observan las tres réplicas de la API en estado `healthy`, Redis saludable, Nginx, Uptime Kuma y el cliente Netshoot en ejecución. También se observan los puertos publicados del proxy y del monitor.

![Evidencia 1 - Servicios en ejecución](evidencias/evidencia 01 servicios en ejecución.png)

### Evidencia 2. Balanceo de carga

Se enviaron seis solicitudes consecutivas al proxy utilizando `curl`. Las respuestas fueron HTTP 200 OK. El hostname cambia entre las tres réplicas de Flask y el contador de visitas aumenta de forma consecutiva, lo que demuestra el balanceo y el uso de Redis como contador compartido.

![Evidencia 2 - Balanceo de carga](evidencias/evidencia 02 balanceo de carga.png)

### Evidencia 3. Alta disponibilidad

Se detuvo una réplica de la API y se realizaron nuevas solicitudes al proxy. Nginx continuó respondiendo con HTTP 200 OK mediante las réplicas que permanecieron activas. Esto demuestra que la aplicación puede seguir atendiendo solicitudes cuando una réplica deja de funcionar.

![Evidencia 3 - Alta disponibilidad](evidencias/evidencia 3 Alta disponibilidad.png)

También se incluye la captura de las estadísticas de los contenedores utilizadas durante esta comprobación.

![Evidencia 3 - Estado de contenedores](evidencias/evidencia 3 Alta disponibilidad stats.png)

### Evidencia 4. Caída total de la API

Se detuvieron las tres réplicas de la API y se envió una solicitud al proxy. Nginx respondió con `502 Bad Gateway`, porque no había ninguna réplica disponible para atender la petición. Este resultado es el esperado cuando el servicio API se encuentra completamente detenido.

![Evidencia 4 - Caída total de la API](evidencias/Evidencia 4 Caída total de la API.png)

### Evidencia 5. Aislamiento de red

Desde el contenedor cliente Netshoot se intentó realizar un ping hacia Redis. El nombre `redis` no pudo resolverse desde esa red. Después se ejecutó una solicitud HTTP hacia `http://proxy`, que respondió con HTTP 200 OK. Esto permite comprobar que el cliente puede comunicarse con el proxy, pero no acceder directamente a Redis.

![Evidencia 5 - Aislamiento de red](evidencias/evidencia 5 Aislamiento de red..png)

### Evidencia 6. Usuario sin privilegios

Se ejecutó `docker compose exec api id` para consultar el usuario con el que se ejecuta la aplicación. El resultado muestra `uid=10001(appuser)`, por lo que la API no se está ejecutando como root (UID 0).

![Evidencia 6 - Usuario sin privilegios](evidencias/evidencia 6 Usuario sin privilegios.png)

### Evidencia 7. Límites de CPU, memoria y monitoreo

Se utilizó Uptime Kuma para supervisar el proxy Nginx. En la captura se observa el monitor `Proxy Nginx - Grupo 2` en estado funcional, junto con el historial de disponibilidad y las respuestas registradas.

![Evidencia 7 - Uptime Kuma](evidencias/evidencia 7 Límites de CPU, memoria y monitoreo.png)

También se ejecutó `docker stats --no-stream` para observar el consumo de recursos. Las tres réplicas muestran un límite de memoria de 256 MiB. Además, se verificó la configuración de CPU y memoria mediante `docker inspect`, con los valores `NanoCpus=500000000` y `Memory=268435456` para la réplica consultada.

![Evidencia 7 - Estadísticas de Docker](evidencias/evidencia 7 stats.png)

### Evidencia 8. Configuración de secretos y variables de entorno

Se revisó la configuración de Redis mediante Docker Compose. La contraseña se obtiene desde la variable `REDIS_PASSWORD` del archivo `.env` y se utiliza para iniciar Redis con autenticación. De esta manera, la contraseña no necesita escribirse directamente en el archivo `compose.yaml`.

![Evidencia 8 - Secretos y variables de entorno](evidencias/EVIDENCIA 08 – CONFIGURACIÓN DE SECRETOS Y VARIABLES DE ENTORNO (REDIS).png)

## 6. Relación con los temas del tercer parcial

- **Paralelismo:** las tres réplicas de Flask pueden atender solicitudes mediante instancias independientes.
- **Escalamiento horizontal:** la cantidad de réplicas de la API se configura con Docker Compose.
- **Alta disponibilidad:** al detener una réplica, las restantes pueden continuar atendiendo solicitudes.
- **Arquitectura cliente-servidor:** el usuario envía solicitudes HTTP al proxy, que las dirige a la API.
- **Segmentación de red:** los servicios se distribuyen entre una red DMZ y una red interna aislada.
- **Seguridad:** Redis utiliza contraseña y la API se ejecuta con un usuario sin privilegios.
- **Límites de recursos:** cada réplica de la API tiene configurados 0.5 CPU y 256 MiB de memoria.
- **Monitoreo:** Uptime Kuma supervisa la disponibilidad del proxy y permite consultar su historial.

## 7. Clasificación del servicio: IaaS, PaaS o SaaS

Si este despliegue se instalara en una máquina virtual de un proveedor de nube, la clasificación más adecuada para la infraestructura contratada sería **IaaS (Infrastructure as a Service)**, porque se estaría utilizando una máquina virtual con recursos de cómputo, almacenamiento y red administrados a nivel de infraestructura.

Docker Compose y los contenedores serían herramientas instaladas y administradas por el equipo dentro de esa máquina virtual. No sería SaaS, porque no se está consumiendo una aplicación terminada como servicio para el usuario final.

## 8. Conclusión

Con esta práctica se logró construir y ejecutar una aplicación distribuida utilizando Docker Compose. Se configuró Nginx para distribuir las solicitudes entre tres réplicas de Flask, Redis para mantener un contador compartido, dos redes separadas para controlar la comunicación y Uptime Kuma para monitorear el proxy.

Las pruebas permitieron observar el balanceo de carga, la continuidad del servicio cuando se detiene una réplica, la respuesta 502 cuando todas las API están detenidas, el aislamiento de Redis, el uso de un usuario sin privilegios y los límites de recursos configurados.

La práctica permitió aplicar los conceptos de arquitectura de computadoras y comprender cómo se relacionan los servicios dentro de una aplicación segmentada y escalable.
