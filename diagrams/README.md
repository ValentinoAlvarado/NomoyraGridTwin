# Diagrams

Los diagramas editables vigentes de arquitectura se encuentran en `diagrams/architecture/`.

- `nomoyra-system-context.puml`: vista de contexto y responsabilidades.
- `nomoyra-data-and-command-planes.puml`: secuencia de telemetría y control supervisado.

El diagrama heredado en `diagrams/uml/Nomoyra_Grid_UML_Componentes_Arquitectura.puml` no debe tratarse como arquitectura vigente: contiene NMY-PA-001, referencias a pvlib, política read-only y un único perfil off-grid no versionado. El SVG asociado representa esa misma vista histórica.

No sobrescribir los archivos históricos sin preservar su procedencia. Antes de archivarlos en Git, rotularlos explícitamente como legacy/obsolete y evitar enlaces desde la documentación vigente.

Para renderizar en Windows con la instalación existente:

```powershell
java -jar "C:\Tools\PlantUML\plantuml-1.2026.9.jar" -tsvg "diagrams/architecture/nomoyra-system-context.puml"
java -jar "C:\Tools\PlantUML\plantuml-1.2026.9.jar" -tsvg "diagrams/architecture/nomoyra-data-and-command-planes.puml"
```

El archivo PlantUML es la fuente editable; el SVG es un artefacto generado que debe regenerarse tras modificar la fuente.
