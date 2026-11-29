# Database

PostgreSQL es la persistencia relacional canónica de Nomoyra Grid Twin.

El esquema productivo, migraciones y roles todavía requieren definición y revisión. No se debe interpretar la presencia de un archivo SQL local como una migración aprobada.

## Reglas

- Separar roles de propietario/migración, aplicación, ingesta y lectura de observabilidad.
- Aplicar mínimo privilegio; Grafana no debe usar la cuenta superusuario ni recibir permisos de escritura.
- Los privilegios por defecto deben configurarse para el rol real que crea los objetos.
- Evitar conceder SELECT indiscriminado sobre esquemas/tablas que no corresponden al datasource de observabilidad.
- Versionar migraciones y probarlas contra un esquema limpio y una copia de actualización.
- No almacenar passwords, tokens ni secretos en SQL o archivos versionados.

El antiguo `database/sql/01_grafana_reader_permissions.sql` que se encuentra en la carpeta local no está aprobado: asume `postgres` como owner predeterminado y concede SELECT sobre todas las tablas de `public`. Mantenerlo fuera de producción y fuera del staging hasta que se defina el owner real, los esquemas y las tablas de observabilidad.
