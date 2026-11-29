# Nomoyra Grid Twin — Plan de nodo embebido e instrumentación

**Documento:** NG-ENG-EMB-001 · **Revisión:** 0.1 · **Corte:** 29-11-2026
**Estado:** plan de compra por etapas; no es una BOM eléctrica aprobada ni una autorización de instalación.

## 1. Decisión de arquitectura

No comprar una estación meteorológica local en esta etapa. La primera placa física se limita a ESP32-S3 + DS18B20 para temperatura posterior del módulo FV. La meteorología externa se obtiene digitalmente mediante Open-Meteo Forecast para covariables NWP. El producto Satellite Radiation/GHI queda opcional hasta contratar Professional/Enterprise. Las señales eléctricas locales PV Vdc/Idc/Pdc/Wh continúan siendo necesarias; la irradiancia satelital no las reemplaza.

El DS18B20 no es un sensor ambiental. Mide una proxy de temperatura de la lámina posterior del panel y sirve para investigar/calibrar la respuesta térmica del modelo FV. La temperatura 2 m, humedad, nubosidad y viento son variables meteorológicas externas, no mediciones del ESP32.

## 2. Cadena de datos

Sensor DS18B20 → ESP32-S3 → USB CDC JSONL → Edge Runtime → SQLite outbox → MQTT 5/QoS 1 → Platform API autenticada → PostgreSQL/RLS → Twin Core → Platform Web.

En paralelo: Open-Meteo Forecast y, si se licencia, Satellite GHI → snapshots externos → futuro benchmark de covariables. No enviar los datos externos meteorológicos al topic MQTT de MeasurementEvent eléctrico ni etiquetarlos como MEASURED.

## 3. ESP32-S3: qué debe construir

- Placa ESP32-S3-DevKitC-1 N16R8 con conector USB-C.
- Una sonda DS18B20 impermeable de tres hilos, alimentada desde 3.3 V.
- Resistencia pull-up de 4.7 kΩ entre DATA y 3V3.
- GPIO4 como OneWire DATA.
- Muestreo cada 10 segundos, resolución 12 bits.
- USB CDC a 115200 baud, una trama JSON por línea.
- La trama incluye versión, boot UUID, secuencia, uptime, ROM/address y estado del sensor. Sólo incluye temperatura cuando la lectura es válida.
- Si el sensor se desconecta, no se genera cero ni un valor GOOD ficticio.
- El PC/Edge asigna el timestamp de adquisición/recepción; el firmware no inventa un reloj.
- No incorpora Wi-Fi, MQTT, token, contraseña de DB, relés, PWM, contactores, protección ni control del inversor/BESS.

### Conexiones

| ESP32-S3 | Conexión |
|---|---|
| 3V3 | DS18B20 VDD |
| GND | DS18B20 GND |
| GPIO4 | DS18B20 DATA |
| 4.7 kΩ | Entre DATA y 3V3 |

Usar modo de tres hilos alimentado externamente; no parasite power. Mantener el cable corto en el primer ensayo de banco. Sujetar la sonda sobre el backsheet con contacto térmico adecuado y una pequeña cubierta aislante sobre la sonda para reducir influencia del viento. No perforar ni dañar el panel. La lectura no representa temperatura de unión de célula.

## 4. Compra inmediata — Etapa 1

Precios observados en tiendas peruanas el 29-11-2026. Confirmar existencias, variante exacta y envío antes de pagar.

| Cant. | Producto | Precio ref. (S/) | Decisión / enlace |
|---:|---|---:|---|
| 1 | ESP32-S3 DevKitC-1 N16R8 USB-C, antena en placa | 49.90 | Comprar. https://www.electromania.pe/producto/devkitc-1-esp32-s3-n16r8-usb-tipo-c-antena-en-placa/ |
| 1 | DS18B20 impermeable, tres hilos, cable 1 m | 8.50 | Comprar. https://www.electromania.pe/producto/sensor-de-temperatura-ds18b20/ |
| 1 | Resistencia 4.7 kΩ, 1/4 W, ±5% | 0.20 | Comprar. https://www.teslaelectronic.com.pe/producto/resistencia-4-7k-ohm-1-4-watt-5/ |
| 1 | Protoboard blanco de 400 puntos | 5.00 | Comprar si no tienes uno. https://www.electromania.pe/producto/protoboard-blanco-de-400-puntos/ |
| 1 pack | Jumper Dupont macho-hembra, 40 cables, 20 cm | 4.50 | Comprar si no tienes. https://www.electromania.pe/producto/cable-dupont-macho-hembra-20cm/ |

**Total base:** S/68.10 antes de envío. Si no tienes cable USB-C de datos, una referencia local de 1 m aparece a S/10, llevando el subtotal a S/78.10. No compres un cable charge-only. Electromanía muestra envío desde S/10 en su página de producto; se confirma en checkout. El montaje térmico se puede resolver con material adecuado que ya tengas; no incluyo un adhesivo sin referencia y precio verificados.

**No duplicar material:** si ya tienes protoboard, jumpers o cable de datos, descuéntalos del presupuesto. Esta lista no incluye fuente AC/DC, carcasa industrial ni conexión al circuito FV.

## 5. Cómo funciona el nodo

El firmware transmite una trama física cruda. Edge valida versión, UUID de arranque, secuencia, sensor y rango; convierte el frame a MeasurementEvent canónico con protocolo ONEWIRE y procedencia MEASURED; crea un event_id determinista para que la retransmisión de la misma muestra sea idempotente; guarda en SQLite antes de publicar. El ESP32 nunca recibe un bearer token ni credenciales de PostgreSQL.

Antes de enviar eventos reales, registrar en Platform API el Site real, Asset PV_MODULE, Device DAQ/Serial y Signal pv.module.back_temperature (TEMPERATURE, Cel, ONEWIRE, MEASURED). Copiar los UUID que emita la API al perfil físico local. El perfil de ejemplo contiene UUID cero y el cargador los rechaza deliberadamente.

## 6. Etapa 2 — medición eléctrica PV (no comprar todavía)

Los siguientes canales de ground truth son Vdc, Idc, Pdc y Wh en el punto eléctrico apropiado. Para una primera preselección existe un PEACEFAIR PZEM-017 con RS485 y shunt de 100 A, listado localmente a S/110. Es sólo candidato, no componente aprobado ni referencia calibrada. https://www.programando-micropython-iot.com/SophiaStore/index.php?accion=detalle&controlador=productos&id=33

Para un único panel de 165 W, el shunt de 100 A puede estar sobredimensionado. Solicitar al vendedor la variante de 50 A y comprobar el rating de mV/A del shunt. Comparar el rango con los datos reales de placa y con la topología del MPPT/controlador antes de seleccionar.

El PZEM-017 requiere una alimentación auxiliar de 5 V para su interfaz RS485 pasiva; para entradas inferiores a 7 V puede necesitar alimentación independiente por micro-USB. No alimentar esa entrada desde el puerto USB del PC. Confirmar siempre la revisión del manual y el modelo exacto del shunt.

El enlace de comunicaciones debe tener aislamiento galvánico y protección adecuados a la instalación. Un módulo MAX485 barato o un USB-RS485 genérico sin ficha de aislamiento NO es una interfaz de campo aprobada. El catálogo general de Control Nautas muestra S/584 para el NOVUS USB-i485 aislado 1500 V RMS, pero su ficha individual indica “consultar precio / bajo pedido”. Tratar S/584 sólo como referencia de catálogo no confirmada y solicitar cotización formal antes de calcular el total Stage 2: https://www.controlnautas.com/pe/store/comunicacion-industrial y https://www.controlnautas.com/pe/products/novus-convertidor-usb-i485

Antes de comprar/conectar el medidor: verificar placa del panel, Voc en frío, Isc, punto de medición, sentido de corriente, cableado, fusible/seccionamiento, rating del shunt, caída de tensión/disipación, referencia eléctrica y aislamiento. La instalación y mediciones en circuitos energizados requieren personal competente y procedimientos apropiados. No conectar conductores FV, batería ni red a GPIO/ADC del ESP32.

## 7. Compras que quedan diferidas

- SHT31 u otro sensor de temperatura/humedad ambiente.
- Piranómetro, sensor de irradiancia local, anemómetro o estación meteorológica.
- Batería/BESS, BMS, PCS/inversor, MPPT o paneles adicionales.
- PLC, relés, contactores, drivers de potencia o actuadores.
- Carcasa IP65/DIN definitiva antes del levantamiento mecánico y eléctrico.

Los sensores meteorológicos locales sólo se justificarán si la comparación de covariables NWP/satelital con datos del sitio demuestra un sesgo microclimático relevante. Mantener DS18B20 como un canal diferente de temperatura posterior del módulo.

## 8. Open-Meteo: licencia y coste

- Forecast API: free/open-access para evaluación no comercial, límite publicado de 10,000 llamadas/día y 300,000/mes, sin garantía de uptime.
- Satellite Radiation API: Professional o Enterprise; Standard no la incluye. Professional anuncia 5 millones de llamadas/mes.
- La página pública no muestra el importe monetario de la suscripción. Pedir cotización antes de habilitar Satellite GHI o usar el servicio comercialmente.
- El CLI opera Forecast-only por defecto y no llama al producto satelital de pago. El flag explícito --include-satellite solicita GHI sólo después de autorizar plan, endpoint y clave. No sustituir GHI satelital por una variable NWP sin cambiar metadatos/procedencia.
- Atribución de datos: “Weather data by Open-Meteo.com” (CC BY 4.0). Guardar la licencia/atribución en el producto y metadatos.

## 9. Validación: qué está y qué no está probado

**Verificado en CI:** normalizador de frames DS18B20, contrato MeasurementEvent, deduplicación, SQLite outbox, Edge tests Windows/Ubuntu, compilación PlatformIO para ESP32-S3 y parser de Open-Meteo con datos simulados.

**No verificado físicamente:** placa comprada/flasheada, conexión real del DS18B20, puerto COM real, calibración contra referencia, medición Vdc/Idc/Pdc/Wh, cableado del shunt, aislamiento RS485, HIL/FAT/SAT y commissioning. Un build verde no prueba la seguridad ni precisión de la instalación.

## 10. Siguiente secuencia de trabajo

1. Actualizar rama de desarrollo y repetir las pruebas locales indicadas en la conversación.
2. Comprar y montar sólo Etapa 1.
3. Registrar Site/Asset/Device/Signal con IDs reales en Platform API.
4. Flashear firmware y validar la trama por monitor serial.
5. Arrancar Edge serial-ingest sin --publish y comprobar el SQLite outbox.
6. Luego habilitar MQTT local y el consumidor API con JWT real de gateway.
7. Completar la hoja de puntos de medida y el unifilar antes de elegir medidor DC/shunt e interfaz aislada.

## 11. Fuentes de precio y producto

- Placa ESP32-S3 N16R8 S/49.90: https://www.electromania.pe/producto/devkitc-1-esp32-s3-n16r8-usb-tipo-c-antena-en-placa/
- DS18B20 impermeable S/8.50: https://www.electromania.pe/producto/sensor-de-temperatura-ds18b20/
- Resistencia 4.7 kΩ 1/4 W S/0.20: https://www.teslaelectronic.com.pe/producto/resistencia-4-7k-ohm-1-4-watt-5/
- Protoboard 400 puntos S/5.00: https://www.electromania.pe/producto/protoboard-blanco-de-400-puntos/
- 40 jumpers macho-hembra 20 cm S/4.50: https://www.electromania.pe/producto/cable-dupont-macho-hembra-20cm/
- Cable USB-C de datos 1 m S/10 (si hace falta): https://nanoparuro.com/shop/category/conectores-cables-96
- PZEM-017 + shunt 100 A S/110 (candidato): https://www.programando-micropython-iot.com/SophiaStore/index.php?accion=detalle&controlador=productos&id=33
- Open-Meteo pricing / límites / planes: https://open-meteo.com/en/pricing
- Open-Meteo Satellite Radiation product and source resolution: https://open-meteo.com/en/docs/satellite-radiation-api