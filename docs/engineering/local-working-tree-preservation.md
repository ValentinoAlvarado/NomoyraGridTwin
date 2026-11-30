# Preservación del working tree local — NomoyraGridTwin

## Situación reportada

Después de git pull --ff-only origin feature/architecture-baseline-v0.2, PowerShell mostró seis grupos no rastreados. No son parte del commit remoto y todavía no han sido inspeccionados:

- apps/omniverse-streaming/public/
- apps/platform-web/package-lock.json
- database/sql/
- diagrams/architecture/NG_Data_And_Command_Planes.svg
- diagrams/architecture/NG_System_Context.svg
- diagrams/uml/

## No ejecutar

No usar git clean, git reset --hard, git checkout -- ., git restore indiscriminado, git stash -u sin copia, ni git add . / git add -A para “resolver” el estado. No borrar o sobrescribir los archivos.

## Inventario de sólo lectura

Desde C:\Projects\NomoyraGridTwin:
    git status --short
    git ls-files --others --exclude-standard

    $targets = @(
      "apps/omniverse-streaming/public",
      "apps/platform-web/package-lock.json",
      "database/sql",
      "diagrams/architecture/NG_Data_And_Command_Planes.svg",
      "diagrams/architecture/NG_System_Context.svg",
      "diagrams/uml"
    )
    foreach ($rel in $targets) {
      if (Test-Path -LiteralPath $rel) {
        Get-ChildItem -LiteralPath $rel -Force -Recurse -ErrorAction SilentlyContinue |
          Select-Object FullName, Length, LastWriteTime
      } else {
        Write-Host "NOT FOUND: $rel"
      }
    }

## Respaldo seguro fuera del repositorio

El script versionado scripts/LOCAL_UNTRACKED_BACKUP.ps1:
- Confirma que se ejecuta dentro del repo esperado.
- Copia sólo los seis paths reportados a una carpeta hermana con timestamp.
- Crea inventario SHA-256 de origen y copia.
- No modifica el working tree ni ejecuta comandos Git.
- Se niega a sobrescribir una carpeta de backup existente.

Ejecutar desde el root:
    powershell -ExecutionPolicy Bypass -File .\scripts\LOCAL_UNTRACKED_BACKUP.ps1

Después revisar que las sumas SHA-256 de origen/copia coincidan. Sólo entonces inspeccionar los archivos y clasificarlos como fuente, generado reproducible o artefacto que debe versionarse. Revisar package-lock.json, SQL, SVG, UML y public/ individualmente.

## Incorporación selectiva

1. Mostrar árbol y tamaños de cada carpeta.
2. Abrir y validar SQL; revisar si coincide con migraciones Alembic y si tiene riesgo de duplicar source of truth.
3. Revisar package-lock contra package.json; ejecutar npm ci sólo después de verificar que las versiones y lock son coherentes.
4. Comprobar SVG/UML si se derivan de PlantUML y documentar comando fuente de generación.
5. Inspeccionar apps/omniverse-streaming/public/ para saber si son assets originales, build output o cache.
6. Comparar con CI y rutas ya versionadas.
7. Añadir paths concretos, nunca todos indiscriminadamente:
       git add -- <path-específico>
       git diff --cached --stat
       git diff --cached
       git commit -m "..."
8. Después de integrar, git status --short y push sólo a feature/architecture-baseline-v0.2.
