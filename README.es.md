# Golden Breeze

<p align="center">
  <a href="README.md">English</a> · <a href="README.uk.md">Українська</a> · <a href="README.ru.md">Русский</a> · <strong>Español</strong> · <a href="README.pt-BR.md">Português (Brasil)</a> · <a href="README.zh-CN.md">简体中文</a>
</p>

![Golden Breeze — Plataforma de trading multiagente](assets/brand/golden-breeze-banner-en.svg)

**Plataforma de trading multiagente para Windows y macOS.**

Configure agentes y estrategias para cuentas de MetaTrader 5. En el Panel de control puede iniciar y detener sesiones de trading y consultar las decisiones, las posiciones y el estado de la cuenta.

[Escaparate web (EN)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/en/) · [Escaparate web (UA)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/uk/) · [Escaparate web (RU)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/) · [GitHub Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases) · [Historial de cambios (EN)](CHANGELOG.md) · [Primer inicio (en inglés)](docs/en/first-start.md) · [Estado y hoja de ruta (en inglés)](docs/en/roadmap.md) · [Contacto y colaboración](#contacto-y-colaboración)

## Descargar

<!-- showcase:installers -->
Paquetes FirstInstall del canal `stable` — [v0.28.0-alpha · Windows x64, macOS (Apple Silicon), macOS (Intel)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.28.0-alpha)

| Plataforma | Instalador | Tamaño | Fecha de publicación |
|---|---|---|---|
| Windows x64 (10 / 11) | [`GoldenBreeze-FirstInstall-0.28.0-alpha.exe`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.28.0-alpha/GoldenBreeze-FirstInstall-0.28.0-alpha.exe) | 390.5 MiB (409,443,581 bytes) | 13.12.2026 |
| macOS — Apple Silicon (M1+), macOS 14.0 (Sonoma) o posterior | [`GoldenBreeze-FirstInstall-0.28.0-alpha-mac-arm64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.28.0-alpha/GoldenBreeze-FirstInstall-0.28.0-alpha-mac-arm64.dmg) | 587.3 MiB (615,843,912 bytes) | 13.12.2026 |
| macOS — Intel, macOS 14.0 (Sonoma) o posterior | [`GoldenBreeze-FirstInstall-0.28.0-alpha-mac-x64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.28.0-alpha/GoldenBreeze-FirstInstall-0.28.0-alpha-mac-x64.dmg) | 625.3 MiB (655,720,570 bytes) | 13.12.2026 |

```text
GoldenBreeze-FirstInstall-0.28.0-alpha.exe
ec89a743c51e1673142056c2aa236badb90ce9541ccd646a42757bcd332d63a9

GoldenBreeze-FirstInstall-0.28.0-alpha-mac-arm64.dmg
36c570c646668bd13282856446a60cf1b4c57f5c5dd19a428894444bb5f458c8

GoldenBreeze-FirstInstall-0.28.0-alpha-mac-x64.dmg
e123e2b19255288106098fd855c040c01aced1aa7658ef0216eb8404bc3a1a84
```
<!-- /showcase:installers -->

¿No sabe qué Mac tiene? Abra el menú Apple → «Acerca de este Mac»: un chip Apple (M1 o superior) usa Apple Silicon; un procesador Intel usa Intel. Los archivos **Source code** que crea GitHub automáticamente no son instaladores de la aplicación.

Tras la instalación inicial, la aplicación detecta nuevas versiones y se actualiza con el botón **«Actualizar»** verificando la firma criptográfica. Si la app en macOS no ofrece la actualización, descargue el `.dmg` más reciente de la tabla anterior.

## Verificar autenticidad

Antes de ejecutar el instalador, compruebe su suma `SHA-256` con el bloque de sumas de verificación debajo de la tabla de descarga anterior para confirmar que el archivo coincide byte a byte con el paquete publicado.

Windows (PowerShell):

<!-- showcase:verification-commands -->
```powershell
Get-FileHash .\GoldenBreeze-FirstInstall-0.28.0-alpha.exe -Algorithm SHA256
```

macOS (Terminal):

```bash
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.28.0-alpha-mac-arm64.dmg
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.28.0-alpha-mac-x64.dmg
```
<!-- /showcase:verification-commands -->

**Windows:** el instalador `.exe` no tiene certificado comercial Authenticode, por lo que Windows SmartScreen puede mostrar un aviso. Si el `SHA-256` coincide, pulse *«Más información» → «Ejecutar de todas formas»*. En Windows 11 con *Smart App Control* activo, el sistema bloquea archivos sin firmar.

**macOS:** la imagen `.dmg` no lleva firma de código y la app utiliza un certificado propio del proyecto sin Apple Developer ID ni notarización de Apple. Al abrirla por primera vez, cierre el aviso, abra Ajustes del Sistema → Privacidad y seguridad y pulse **«Abrir igualmente»**.

## Inicio rápido

<!-- showcase:start -->
1. **Instale la aplicación.** En Windows, ejecute el `.exe` (no requiere Python aparte). En macOS, abra el `.dmg`, copie `Golden Breeze.app` a Aplicaciones y confirme el primer inicio.
2. **Prepare MetaTrader 5 (para operar).** En Windows, el instalador incluye todo lo necesario para ejecutar la app: conecte su cuenta MT5 (Demo o Real) en Ajustes. En macOS, instale MetaTrader 5 de escritorio desde MetaQuotes o su bróker (la versión de App Store no sirve), inicie sesión una vez e instale Rosetta en Apple Silicon (`softwareupdate --install-rosetta`).
3. **Conecte un núcleo de IA.** En **Ajustes → Núcleos**, conecte su proveedor preferido (Claude CLI, Codex CLI, Antigravity CLI, Kimi CLI, APIs de OpenAI/Claude/Gemini/OpenRouter o Ollama local).
4. **Conecte una cuenta y configure un agente.** Añada una cuenta MT5 (Demo o Real), elija instrumento, estrategia y límites de riesgo en **Agent Studio** y aplique la configuración.
5. **Inicie la sesión.** En el **Panel de Control**, opcionalmente ejecute un análisis puntual del mercado sin operaciones, compruebe la preparación y pulse **«Iniciar»**. Instalar o abrir la app nunca abre operaciones por sí sola.
<!-- /showcase:start -->

[Guía detallada de instalación y primer inicio (en inglés) →](docs/en/first-start.md)

## Cómo detener

<!-- showcase:stop-intro -->
El Panel de Control separa la parada normal, la gestión de posiciones y el apagado de emergencia:
<!-- /showcase:stop-intro -->

<!-- showcase:stop -->
- **«Detener»** detiene nuevas entradas, pero mantiene la protección y el `trailing-stop` en las posiciones abiertas hasta que el bróker confirme cero posiciones abiertas.
- **Revocar el permiso de órdenes** y **cerrar posiciones** son acciones separadas y explícitas.
- **Parada de emergencia del núcleo** requiere dos confirmaciones. Cuando el Panel de Control confirma la parada, el núcleo deja de gestionar las posiciones, incluido el seguimiento del `trailing-stop`. Las posiciones abiertas y las órdenes stop-loss y take-profit ya colocadas en el bróker se mantienen.
<!-- /showcase:stop -->

## Qué puede hacer

<!-- showcase:features -->
- **Panel de Control gráfico:** gráfico de velas en vivo desde MT5 con líneas de estrategia, marcas de señales, decisiones de IA y operaciones del bróker, desglose «Estrategia → Núcleo → Bróker», saldo, equity y registro de eventos.
- **Agentes de trading en paralelo:** varios agentes operan a la vez, cada cuenta usa su propio terminal MT5 en segundo plano y los agentes de una misma cuenta comparten el control de riesgo.
- **Agent Studio y catálogo de estrategias:** estrategias integradas y personalizadas con versiones, archivo, límites de riesgo, reglas de empresas de fondeo (FTMO) y comprobación de señales **Replay** sobre historial guardado.
- **Chat con agente y Biblioteca de conocimientos:** funciona con cualquier núcleo conectado, admite adjuntos (imágenes, `PDF`, `DOCX`, tablas, vídeos cortos), biblioteca con citas, búsqueda web en vivo y generación de estrategias en Python con registro en un clic.
- **Interfaz y mantenimiento:** interfaz trilingüe (`RU` · `UA` · `EN`), temas claro y oscuro, actualización en segundo plano mediante **«Actualizar»** con reversión ante fallos e informes de diagnóstico anonimizados (`#GB-XXXXXX`) desde «Acerca de».
- **Revisar un borrador con ATLAS.** En el chat del agente de trading, pide a ATLAS que edite el borrador en Studio y compruebe las señales con datos históricos guardados. La estrategia activa se mantiene sin cambios.
<!-- /showcase:features -->

## Novedades de esta versión

<!-- showcase:release-notes -->
**[v0.28.0-alpha · Windows x64, macOS (Apple Silicon), macOS (Intel)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.28.0-alpha)**

- En una conversación sobre un agente de trading concreto, el agente principal ATLAS ahora puede leer su configuración y diagnósticos, editar su borrador en Studio y probarlo con datos históricos. Comprobar el borrador no modifica la estrategia activa.
- En Windows ya es posible instalar Claude Code, Codex, Antigravity y Kimi Code desde la configuración y confirmar el inicio de sesión con el proveedor. Al iniciarse, Golden Breeze obtiene en segundo plano los modelos de Antigravity, conserva la selección guardada del usuario y propone actualizar la lista si queda desactualizada.
- Al analizar el mercado, el agente envía al modelo hasta tres fragmentos relevantes procedentes de importaciones verificadas de la biblioteca de trading. El registro local guarda los identificadores de los fragmentos enviados y señala por separado las referencias a ellos en la explicación del modelo.
- Cada conversación conserva su propio texto sin enviar, reutiliza el identificador de la solicitud original al reintentar tras una caída de conexión y muestra en el chat el progreso de la respuesta, la espera y la cancelación. ATLAS distingue entre el recorte de contexto y la detención al alcanzar el límite del proveedor, y registra cuando parte del contexto no cupo en la solicitud.
- En el Panel de Control, al actualizar una cuenta conectada ya no desaparecen el saldo ni la equidad ni cambia el botón Preparar por Conectar cuenta, y al desconectar se mantienen el tamaño de la tarjeta Mercado y las Comprobaciones abiertas. La ventana puede reducirse hasta 640 píxeles lógicos para ocupar la mitad de un área de trabajo de 1280 píxeles, con ajuste de línea en títulos y enlaces largos de la biblioteca y con la búsqueda y los botones accesibles incluso con el menú abierto.
- Las copias de seguridad de la base de datos incluyen ahora el identificador de instalación para que la biblioteca y las conversaciones sigan disponibles tras migrar a un perfil vacío. La restauración sobre el perfil de otro propietario queda bloqueada.
- Si el servidor local falla al arrancar, la aplicación intenta iniciarlo de nuevo una vez y, si vuelve a fallar, mantiene disponibles el inicio manual y un informe con el código de salida. Un registro vacío ya no reemplaza al registro anterior del servidor, el registro de solicitudes oculta el parámetro de verificación de sesión y los informes ocultan nombres de equipos y usuarios de Windows, incluidas las rutas abreviadas.
- En Windows, el proceso de trabajo de MT5 comprueba el cierre grupal antes de iniciar su propio terminal y limpia los registros antiguos de terminales cerrados al desconectar y en el siguiente inicio sin tocar los terminales del usuario. En la configuración, la preparación de MT5 y el estado de las cuentas se actualizan en una sola solicitud, la verificación de sesión de Claude se realiza una sola vez para el estado y los datos de la cuenta, y el sondeo en segundo plano se pausa cuando la ventana está oculta.
<!-- /showcase:release-notes -->

El historial completo desde `v0.16.0-alpha` está en [CHANGELOG.md (EN)](CHANGELOG.md) y en [GitHub Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases).

## Limitaciones

<!-- showcase:requirements -->
- **Estado Alpha:** el producto está en desarrollo activo; los formatos de datos, la interfaz y las funciones pueden cambiar.
- **Requisitos de macOS para operar:** requiere MetaTrader 5 de escritorio de MetaQuotes y Rosetta en Apple Silicon.
- **Replay no es un backtest:** Replay solo cuenta señales de estrategia sobre historial y no simula ejecución de órdenes, beneficio ni rentabilidad.
- **Modo de trading en papel:** todavía no está disponible en la interfaz del programa.
- **Compatibilidad de datos:** tras actualizar a `v0.18` o superior, volver a `v0.17.3` o anteriores requiere restaurar una copia de seguridad hecha antes de actualizar.
<!-- /showcase:requirements -->

*Los resultados del análisis histórico o de una cuenta demo no garantizan resultados similares en una cuenta real. Golden Breeze no garantiza rentabilidad.*

## Hoja de ruta

<!-- showcase:roadmap -->
- **Gestión multiagente de carteras:** coordinación de varios agentes por distintos instrumentos y sesiones, asignación de capital y control global de drawdown.
- **Más plataformas de trading:** ampliación de adaptadores de brókeres y empresas de fondeo, incluida la integración independiente de **TradeLocker** (actualmente están activos MetaTrader 5 y FTMO).
- **Flujos de trabajo guardados:** rutinas reutilizables de varios pasos para preparación, análisis de mercado y control periódico de riesgo.
- **Niveles de acceso y licencias:** diseño de claves de acceso para futuros niveles (`Free` / `Pro` / `Tester`); tarifas y condiciones aún no definidas.
- **Pospuesto para más adelante:** editor de código integrado en Studio, motor de backtesting histórico profundo y certificados comerciales de firma.
- **Comprobaciones de conexión de TradeLocker (Previsto).** Para TradeLocker prevemos comprobar la conexión, la disponibilidad de los datos de la cuenta y las cotizaciones del mercado, y qué operaciones se permiten.
<!-- /showcase:roadmap -->

[Estado detallado y hoja de ruta (en inglés) →](docs/en/roadmap.md)

## Contacto y colaboración

¿Encontró un error, tiene una pregunta o una sugerencia? Abra un ticket en [GitHub Issues](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues). Indique la versión exacta, plataforma, comportamiento esperado y real; no incluya contraseñas, claves API ni números de cuenta en las capturas.

Estamos abiertos a colaborar en hitos concretos de la plataforma:
- **Integraciones y datos:** conectores para plataformas de trading, brókeres, empresas de fondeo y fuentes de cotizaciones.
- **Casos de uso:** comparta ejemplos de trabajo con varios agentes, sesiones de trading y reglas de riesgo de la cuenta.
- **Patrocinio de módulos y guías:** apoyo a módulos de la hoja de ruta y guías prácticas sobre configuración de agentes y riesgo.

[Debatir sobre colaboración o hacer una consulta en GitHub Issues →](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues)
