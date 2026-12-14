# Práctica de autenticación

Aplicación web pequeña en español que demuestra inicio y cierre de sesión, una sección privada para usuarios autenticados y una página protegida por el rol `admin`. Keycloak administra las cuentas y roles mediante OpenID Connect; Flask mantiene la sesión y aplica las restricciones en el servidor.

## Herramientas investigadas

| Herramienta | Ventajas | Consideraciones |
| --- | --- | --- |
| Firebase Authentication | SDK sencillo, rápida integración de correo/contraseña y proveedores comunes. | Los roles personalizados suelen requerir lógica adicional con Firebase Admin y reglas de seguridad. |
| Amazon Cognito | Se integra con AWS y ofrece grupos y tokens para autorización. | La configuración inicial de User Pools, clientes y callbacks tiene varios pasos. |
| Keycloak (**seleccionada**) | Código abierto, incluye inicio/cierre OIDC, usuarios y roles; se ejecuta junto con la app en Docker. | El primer arranque tarda un poco mientras inicializa el servidor. |

Para esta práctica elegí **Keycloak** porque el mismo `docker compose up` levanta el proveedor de identidad y la aplicación con un realm de demostración ya configurado. No hace falta crear una cuenta externa ni copiar claves para probar el flujo.

## Tecnologías

- Python 3.12, Flask, Authlib y Gunicorn.
- Keycloak 26.1.4 con OpenID Connect.
- Docker y Docker Compose.
- HTML y CSS responsivo.

## Requisitos previos

- Docker Desktop (o Docker Engine) con Docker Compose v2.
- Puertos locales `5000` y `8080` disponibles.

## Configurar y ejecutar

1. Clona el repositorio y entra en su carpeta:

   ```bash
   git clone https://github.com/USUARIO/practica-autenticacion.git
   cd practica-autenticacion
   ```

2. Construye la aplicación e inicia los dos servicios:

   ```bash
   docker compose up --build
   ```

   Keycloak importa automáticamente `keycloak/practica-realm.json` en el primer arranque. La aplicación espera a que Keycloak esté listo.

3. Abre [http://localhost:5000](http://localhost:5000) y selecciona **Iniciar sesión**. Al terminar, vuelve automáticamente a la aplicación.

4. Para detener los servicios, presiona `Ctrl+C` y ejecuta:

   ```bash
   docker compose down
   ```

   Para borrar también los contenedores detenidos: `docker compose down --remove-orphans`.

## Cuentas de demostración

| Usuario | Contraseña | Roles | Acceso |
| --- | --- | --- | --- |
| `estudiante` | `Estudiante123!` | `usuario` | Panel privado |
| `administrador` | `Admin123!` | `usuario`, `admin` | Panel privado y administración |

Son credenciales locales de práctica. No las reutilices en otros servicios.

## Funcionalidades de autenticación y autorización

- **Inicio de sesión:** el botón redirige al formulario de Keycloak con el flujo OpenID Connect Authorization Code.
- **Cierre de sesión:** limpia la sesión de Flask y cierra la sesión de Keycloak.
- **Acceso autenticado:** `/panel` requiere una sesión iniciada; sin ella redirige a iniciar sesión.
- **Acceso por rol:** `/admin` requiere además el rol `admin`; una cuenta normal recibe una página 403. La comprobación se realiza en el servidor.

## Capturas de pantalla

Agrega aquí capturas tomadas con los servicios en ejecución. Guarda los archivos en `docs/screenshots/` y mantén estos nombres para que aparezcan en GitHub:

### Inicio de la aplicación

![Página de inicio](docs/screenshots/inicio.png)

### Panel de usuario autenticado

![Panel privado](docs/screenshots/panel-usuario.png)

### Panel administrativo con rol admin

![Panel administrativo](docs/screenshots/panel-admin.png)

## Publicar en GitHub

Crea un repositorio público vacío llamado `practica-autenticacion` en GitHub y publica el código:

```bash
git add .
git commit -m "Implementa autenticación con Keycloak y Docker"
git branch -M main
git remote add origin https://github.com/USUARIO/practica-autenticacion.git
git push -u origin main
```

Reemplaza `USUARIO` por tu nombre de usuario de GitHub. Incluye `README.md` y las capturas para que la entrega documente la ejecución.
