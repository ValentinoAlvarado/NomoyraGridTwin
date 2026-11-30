# Diagrams

Los diagramas de arquitectura vigentes se mantienen como fuentes PlantUML editables en `diagrams/architecture/`:

- `nomoyra-system-context.puml`: contexto del sistema, límites y responsabilidades.
- `nomoyra-data-and-command-planes.puml`: separación de planos, flujo de telemetría y ciclo de control supervisado.

Los SVG con el mismo nombre son representaciones renderizadas para consulta y distribución; no son fuentes editables. Al cambiar un archivo PUML, regenerar su SVG correspondiente con PlantUML.

## Renderizado en Windows

Con Java y PlantUML instalados:

```powershell
java -jar "C:\Tools\PlantUML\plantuml-1.2026.9.jar" -tsvg "diagrams/architecture/nomoyra-system-context.puml"
java -jar "C:\Tools\PlantUML\plantuml-1.2026.9.jar" -tsvg "diagrams/architecture/nomoyra-data-and-command-planes.puml"
```

Los diagramas UML históricos no vigentes se retiraron de la estructura activa. No crear una segunda carpeta de diagramas de arquitectura: ampliar las fuentes actuales o añadir nuevas vistas dentro de `diagrams/architecture/` cuando representen una responsabilidad distinta y aprobada.
