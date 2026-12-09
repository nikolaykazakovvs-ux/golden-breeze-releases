# Golden Breeze

<p align="center">
  <a href="README.md">English</a> · <a href="README.uk.md">Українська</a> · <a href="README.ru.md">Русский</a> · <strong>Español</strong> · <a href="README.pt-BR.md">Português (Brasil)</a> · <a href="README.zh-CN.md">简体中文</a>
</p>

![Golden Breeze — Plataforma de trading multiagente](assets/brand/golden-breeze-banner-en.svg)

**Plataforma de trading multiagente para Windows y macOS.**

Configure agentes y estrategias para cuentas de MetaTrader 5. En el Panel de control puede iniciar y detener sesiones de trading y consultar las decisiones, las posiciones y el estado de la cuenta.

[Escaparate web (EN)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/en/) · [Escaparate web (UA)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/uk/) · [Escaparate web (RU)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/) · [Lanzamiento v0.25.2-alpha · Windows x64](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.25.2-alpha) · [Lanzamiento v0.26.1-alpha · macOS](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.26.1-alpha) · [Historial de cambios (EN)](CHANGELOG.md) · [Primer inicio (en inglés)](docs/en/first-start.md) · [Estado y hoja de ruta (en inglés)](docs/en/roadmap.md) · [Contacto y colaboración](#contacto-y-colaboración)

## Descargar

Las versiones preliminares están disponibles en el canal `stable`: **[v0.25.2-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.25.2-alpha)** para Windows x64 y **[v0.26.1-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.26.1-alpha)** para macOS (Apple Silicon e Intel).

| Plataforma | Instalador | Tamaño |
|---|---|---|
| Windows x64 (10 / 11) | [`GoldenBreeze-FirstInstall-0.25.2-alpha.exe`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.25.2-alpha/GoldenBreeze-FirstInstall-0.25.2-alpha.exe) | 389,9 MiB (408 837 340 bytes) |
| macOS — Apple Silicon (M1+), macOS 14.0 (Sonoma) o posterior | [`GoldenBreeze-FirstInstall-0.26.1-alpha-mac-arm64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.26.1-alpha/GoldenBreeze-FirstInstall-0.26.1-alpha-mac-arm64.dmg) | 586,4 MiB (614 835 011 bytes) |
| macOS — Intel, macOS 14.0 (Sonoma) o posterior | [`GoldenBreeze-FirstInstall-0.26.1-alpha-mac-x64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.26.1-alpha/GoldenBreeze-FirstInstall-0.26.1-alpha-mac-x64.dmg) | 624,7 MiB (655 006 125 bytes) |

```text
GoldenBreeze-FirstInstall-0.25.2-alpha.exe
48cfcb8abc20377abb9ced7a6e78992f6a023ca95e8b60d8ed081d729970fd48

GoldenBreeze-FirstInstall-0.26.1-alpha-mac-arm64.dmg
115b7ef8949d05e93fb4fc07289bf22df7cf9b775ad81a01c8681be2fd4c7b94

GoldenBreeze-FirstInstall-0.26.1-alpha-mac-x64.dmg
6d40e6a79b46431979d6fd583437ed33cfd763347e869c1fa2752c24657a8f09
```

¿No sabe qué Mac tiene? Abra el menú Apple → «Acerca de este Mac»: un chip Apple (M1 o superior) usa Apple Silicon; un procesador Intel usa Intel. Los archivos **Source code** que crea GitHub automáticamente no son instaladores de la aplicación.

Tras la instalación inicial, la aplicación detecta nuevas versiones y se actualiza con el botón **«Actualizar»** verificando la firma criptográfica. Si la app en macOS no ofrece la actualización, descargue el `.dmg` más reciente de la tabla anterior.

## Verificar autenticidad

Antes de ejecutar el instalador, compruebe su suma `SHA-256` con el bloque de sumas de verificación debajo de la tabla de descarga anterior para confirmar que el archivo coincide byte a byte con el paquete publicado.

Windows (PowerShell):

```powershell
Get-FileHash .\GoldenBreeze-FirstInstall-0.25.2-alpha.exe -Algorithm SHA256
```

macOS (Terminal):

```bash
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.26.1-alpha-mac-arm64.dmg
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.26.1-alpha-mac-x64.dmg
```

**Windows:** el instalador `.exe` no tiene certificado comercial Authenticode, por lo que Windows SmartScreen puede mostrar un aviso. Si el `SHA-256` coincide, pulse *«Más información» → «Ejecutar de todas formas»*. En Windows 11 con *Smart App Control* activo, el sistema bloquea archivos sin firmar.

**macOS:** la imagen `.dmg` no lleva firma de código y la app utiliza un certificado propio del proyecto sin Apple Developer ID ni notarización de Apple. Al abrirla por primera vez, cierre el aviso, abra Ajustes del Sistema → Privacidad y seguridad y pulse **«Abrir igualmente»**.

## Inicio rápido

1. **Instale la aplicación.** En Windows, ejecute el `.exe` (no requiere Python aparte). En macOS, abra el `.dmg`, copie `Golden Breeze.app` a Aplicaciones y confirme el primer inicio.
2. **Prepare MetaTrader 5 (para operar).** En Windows, el instalador incluye todo lo necesario para ejecutar la app: conecte su cuenta MT5 (Demo o Real) en Ajustes. En macOS, instale MetaTrader 5 de escritorio desde MetaQuotes o su bróker (la versión de App Store no sirve), inicie sesión una vez e instale Rosetta en Apple Silicon (`softwareupdate --install-rosetta`).
3. **Conecte un núcleo de IA.** En **Ajustes → Núcleos**, conecte su proveedor preferido (Claude CLI, Codex CLI, Antigravity CLI, Kimi CLI, APIs de OpenAI/Claude/Gemini/OpenRouter o Ollama local).
4. **Conecte una cuenta y configure un agente.** Añada una cuenta MT5 (Demo o Real), elija instrumento, estrategia y límites de riesgo en **Agent Studio** y aplique la configuración.
5. **Inicie la sesión.** En el **Panel de Control**, opcionalmente ejecute un análisis puntual del mercado sin operaciones, compruebe la preparación y pulse **«Iniciar»**. Instalar o abrir la app nunca abre operaciones por sí sola.

[Guía detallada de instalación y primer inicio (en inglés) →](docs/en/first-start.md)

## Cómo detener

El Panel de Control separa la parada normal, la gestión de posiciones y el apagado de emergencia:

- **«Detener»** detiene nuevas entradas, pero mantiene la protección y el `trailing-stop` en las posiciones abiertas hasta que el bróker confirme cero posiciones abiertas.
- **Revocar el permiso de órdenes** y **cerrar posiciones** son acciones separadas y explícitas.
- **Parada de emergencia del núcleo** (con confirmación en dos pasos) detiene el núcleo de inmediato, incluido el seguimiento del `trailing-stop`. No cierra las posiciones abiertas y conserva el stop-loss y take-profit ya colocados en el bróker.

## Qué puede hacer

- **Panel de Control gráfico:** gráfico de velas en vivo desde MT5 con líneas de estrategia, marcas de señales, decisiones de IA y operaciones del bróker, desglose «Estrategia → Núcleo → Bróker», saldo, equity y registro de eventos.
- **Agentes de trading en paralelo:** varios agentes operan a la vez, cada cuenta usa su propio terminal MT5 en segundo plano y los agentes de una misma cuenta comparten el control de riesgo.
- **Agent Studio y catálogo de estrategias:** estrategias integradas y personalizadas con versiones, archivo, límites de riesgo, reglas de empresas de fondeo (FTMO) y comprobación de señales **Replay** sobre historial guardado.
- **Chat con agente y Biblioteca de conocimientos:** funciona con cualquier núcleo conectado, admite adjuntos (imágenes, `PDF`, `DOCX`, tablas, vídeos cortos), biblioteca con citas, búsqueda web en vivo y generación de estrategias en Python con registro en un clic.
- **Interfaz y mantenimiento:** interfaz trilingüe (`RU` · `UA` · `EN`), temas claro y oscuro, actualización en segundo plano mediante **«Actualizar»** con reversión ante fallos e informes de diagnóstico anonimizados (`#GB-XXXXXX`) desde «Acerca de».

## Novedades de esta versión

**v0.26.1-alpha · macOS (Apple Silicon e Intel)**

- macOS: una copia del terminal MetaTrader 5 iniciada por el programa ya no se abre como una ventana negra con una esquina blanca. El terminal se inicia ahora con una ventana normal que no se activa, y a una copia cuyo estado de ventana guardado es minimizado se le asigna una posición normal en el área de trabajo principal antes del inicio. La posición de ventana fijada por el usuario no se modifica.

**v0.26.0-alpha · macOS (Apple Silicon e Intel)**

- El Panel de control se reorganiza en dos columnas de tarjetas arrastrables (cuenta y control, cotización en vivo, contexto de mercado y sesión, posiciones y órdenes, trabajo y decisiones del agente, registro de eventos); los agentes de trading pasan a un segundo nivel del menú izquierdo.
- La memoria se muestra por agente seleccionado (memoria del agente, resumen general, archivo sin vincular) con fecha, zona horaria, número de operación y motivo de cada decisión; el chat con el agente lee solo sus decisiones hasta que se nombre otro.
- La tarjeta del gráfico indica el motivo exacto cuando no hay datos y propone una acción; las tarjetas de proveedores LLM muestran conectado (verde) o no conectado con su motivo (rojo).
- Correcciones: «Iniciar» ya no borra la disponibilidad confirmada, un agente con estado desconocido muestra «sin datos» en lugar de «listo», se verifica con más rigor el reenlace del terminal MT5 tras su actualización y los textos de error del bróker en la memoria ocultan números de cuenta y rutas.
- En macOS también se reconocen un terminal MetaTrader 5 en ejecución bajo Wine 11.7 y el paquete oficial actualizado de MetaTrader 5.

**v0.25.2-alpha · Windows x64**

- Ajustes y Studio → Núcleo muestran recomendaciones de modelos CLI basadas en mediciones reales (calidad, ajuste al presupuesto del marco temporal, estado de la cuota) con un botón explícito «Medir»; el modelo que usted elija no se sustituye automáticamente.
- El inicio de la observación continua usa el agente seleccionado aunque se haya eliminado el agente elegido antes; si no hay agente seleccionado, la solicitud se rechaza y la observación no autoriza operar.

**v0.24.0-alpha · Windows x64 · macOS (Apple Silicon e Intel)**

- En Ajustes → Núcleos → OpenRouter API se añade `openrouter/free` para empezar sin coste (requiere clave API, sin sustitución por modelos de pago).
- Las cuentas FTMO MT5 conservan las barras cerradas durante descansos confirmados de sesión y ventanas de mantenimiento, rechazando huecos inesperados en sesión abierta.
- La detención segura comprueba las posiciones gestionadas de todas las cuentas conectadas antes de actualizar.
- En Windows la ventana de actualización y reversión adopta el diseño en tarjeta de la aplicación, y las comprobaciones de reversión se refuerzan en macOS y Windows.

**v0.23.0-alpha · Windows x64 y macOS**

- El gráfico en tiempo real del panel de control permite elegir intervalos de M1 a D1, ocho tipos de gráfico, indicadores y un modo de pantalla completa. La vista de cada agente se guarda en este equipo. Cambiar el intervalo del gráfico mantiene el intervalo propio de la estrategia.
- Las nuevas estrategias escritas en el chat dibujan en el gráfico según sus propias reglas. El control de capas de la estrategia permite mostrar u ocultar el dibujo. Las marcas de las operaciones siguen visibles.

- Al actualizar Windows desde la versión 0.22.6 también se incorporan mejoras de versiones anteriores. Se puede añadir otra cuenta mientras un agente está activo. Al volver a la versión anterior, la ventana sigue indicando qué programa mantiene abierta la carpeta de instalación.

**v0.22.9-alpha (4 de diciembre de 2026, macOS):**

- **Un agente en marcha ya no bloquea otras cuentas ni agentes:** mientras un agente opera, puede añadir y conectar otras cuentas de trading, editar cuentas en las que no trabaja ningún agente, crear agentes nuevos en Ajustes y abrir una nueva campaña de aceptación para el agente seleccionado. El funcionamiento, las contraseñas y los permisos de los agentes en marcha no se ven afectados. La cuenta del agente en marcha sigue protegida, y añadir otra fila de la misma cuenta de bróker se sigue rechazando. Los ajustes generales del proveedor de modelos siguen bloqueados mientras funcione cualquier agente.
- **El límite de tiempo del chat depende del nivel de razonamiento:** un turno de chat en el núcleo Antigravity CLI recibe ahora un límite según el nivel de razonamiento del nombre del modelo; para los modelos `…-xhigh` son 420 segundos por llamada en lugar de 180. Antes, una llamada en la que el agente escribe una estrategia podía cortarse por tiempo.
- **La ventana de reversión ya no se queda en blanco:** la ventana «Volvemos a la versión anterior» ya no se vacía antes de que se cierre la aplicación; el aviso sobre datos ilegibles aparece en la página ya mostrada, sin recargarla.

**v0.22.8-alpha (3 de diciembre de 2026, macOS):**

- **La página de reversión se ve:** la página «Volvemos a la versión anterior» ahora permanece en pantalla al menos 1,5 segundos, de modo que ya no desaparece antes de poder leerla en una reversión rápida.
- **Texto exacto en la ventana de recuperación:** tras una actualización, ya no indica tres inicios fallidos seguidos cuando solo falló uno. Si el inicio falla al principio, recomienda volver a la versión anterior; si la reversión no terminó, dice «Repita la reversión»; si no hay versión anterior instalada, lo indica y no sugiere revertir.
- **Cambios de v0.22.7-alpha incluidos:** v0.22.7-alpha no se publicó; al actualizar en macOS desde v0.22.6-alpha, la reversión ocurre en la ventana «Volvemos a la versión anterior» con reapertura automática y el comentario de la orden ya no indica el tipo de cuenta. Si la reversión falla tras cerrar la app, abra Golden Breeze para repetirla.

**v0.22.6-alpha (2 de diciembre de 2026, Windows x64 y macOS):**

- **Ejecución mediante MT5:** pulse **«Iniciar»** para iniciar la sesión del agente. Cuando la estrategia genera una orden, se envía a la cuenta Demo o Real vinculada. El tipo de cuenta aparece junto al agente. Los agentes guardados en modo «MT5 Demo» siguen funcionando.
- **Rechazos claros del bróker:** si el bróker rechaza una orden, el registro del Panel muestra el motivo y el código de rechazo.
- **Recuperación rápida de la sesión del terminal:** si el terminal deja de responder, la app detiene el trading en esa cuenta en pocos segundos y restablece la sesión automáticamente sin reanudar el trading por sí sola; al cerrar un terminal inactivo, muestra de inmediato «Terminal cerrado».
- **Correcciones de actualización y reversión en macOS:** mejor detección de la app en ejecución a través de enlaces simbólicos y reversión repetible con restauración de datos.
- **Para usuarios de Windows:** como `v0.22.4-alpha` y `v0.22.5-alpha` salieron solo para macOS, sus mejoras (seguimiento de sesión del terminal, motivos de rechazo de inicio de sesión MT5, Codex CLI de Microsoft Store, pestaña «Riesgo» en Studio y estado de espera de actualización) llegan a Windows con `v0.22.6-alpha`.

El historial completo desde `v0.16.0-alpha` está en [CHANGELOG.md (EN)](CHANGELOG.md) y en [GitHub Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases).

## Limitaciones

- **Estado Alpha:** el producto está en desarrollo activo; los formatos de datos, la interfaz y las funciones pueden cambiar.
- **Requisitos de macOS para operar:** requiere MetaTrader 5 de escritorio de MetaQuotes y Rosetta en Apple Silicon.
- **Replay no es un backtest:** Replay solo cuenta señales de estrategia sobre historial y no simula ejecución de órdenes, beneficio ni rentabilidad.
- **Modo de trading en papel:** todavía no está disponible en la interfaz del programa.
- **Compatibilidad de datos:** tras actualizar a `v0.18` o superior, volver a `v0.17.3` o anteriores requiere restaurar una copia de seguridad hecha antes de actualizar.

*Los resultados del análisis histórico o de una cuenta demo no garantizan resultados similares en una cuenta real. Golden Breeze no garantiza rentabilidad.*

## Hoja de ruta

- **Gestión multiagente de carteras:** coordinación de varios agentes por distintos instrumentos y sesiones, asignación de capital y control global de drawdown.
- **Más plataformas de trading:** ampliación de adaptadores de brókeres y empresas de fondeo, incluida la integración independiente de **TradeLocker** (actualmente están activos MetaTrader 5 y FTMO).
- **Flujos de trabajo guardados:** rutinas reutilizables de varios pasos para preparación, análisis de mercado y control periódico de riesgo.
- **Niveles de acceso y licencias:** diseño de claves de acceso para futuros niveles (`Free` / `Pro` / `Tester`); tarifas y condiciones aún no definidas.
- **Pospuesto para más adelante:** editor de código integrado en Studio, motor de backtesting histórico profundo y certificados comerciales de firma.

[Estado detallado y hoja de ruta (en inglés) →](docs/en/roadmap.md)

## Contacto y colaboración

¿Encontró un error, tiene una pregunta o una sugerencia? Abra un ticket en [GitHub Issues](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues). Indique la versión exacta (`0.25.2-alpha` en Windows o `0.26.1-alpha` en macOS), plataforma, comportamiento esperado y real; no incluya contraseñas, claves API ni números de cuenta en las capturas.

Estamos abiertos a colaborar en hitos concretos de la plataforma:
- **Integraciones y datos:** conectores para plataformas de trading, brókeres, empresas de fondeo y fuentes de cotizaciones.
- **Casos de uso:** comparta ejemplos de trabajo con varios agentes, sesiones de trading y reglas de riesgo de la cuenta.
- **Patrocinio de módulos y guías:** apoyo a módulos de la hoja de ruta y guías prácticas sobre configuración de agentes y riesgo.

[Debatir sobre colaboración o hacer una consulta en GitHub Issues →](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues)
