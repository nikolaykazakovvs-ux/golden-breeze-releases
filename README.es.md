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
Paquetes FirstInstall del canal `stable` — [v0.27.0-alpha · Windows x64, macOS (Apple Silicon), macOS (Intel)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.27.0-alpha)

| Plataforma | Instalador | Tamaño | Fecha de publicación |
|---|---|---|---|
| Windows x64 (10 / 11) | [`GoldenBreeze-FirstInstall-0.27.0-alpha.exe`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.27.0-alpha/GoldenBreeze-FirstInstall-0.27.0-alpha.exe) | 390.4 MiB (409,386,264 bytes) | 11.12.2026 |
| macOS — Apple Silicon (M1+), macOS 14.0 (Sonoma) o posterior | [`GoldenBreeze-FirstInstall-0.27.0-alpha-mac-arm64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.27.0-alpha/GoldenBreeze-FirstInstall-0.27.0-alpha-mac-arm64.dmg) | 587.1 MiB (615,609,561 bytes) | 11.12.2026 |
| macOS — Intel, macOS 14.0 (Sonoma) o posterior | [`GoldenBreeze-FirstInstall-0.27.0-alpha-mac-x64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.27.0-alpha/GoldenBreeze-FirstInstall-0.27.0-alpha-mac-x64.dmg) | 625.3 MiB (655,646,701 bytes) | 11.12.2026 |

```text
GoldenBreeze-FirstInstall-0.27.0-alpha.exe
6e8d59728fbf554e0239055218db417576aa10dbc59c05506486277af8865cf0

GoldenBreeze-FirstInstall-0.27.0-alpha-mac-arm64.dmg
e9bfa2a1d7343e3ae744817b3f81a0778e15ab3cc9c0dbaa4f1df3f12109843a

GoldenBreeze-FirstInstall-0.27.0-alpha-mac-x64.dmg
a3da159a1a50f60d0da4b56ba15c5a6a0c7f945fbba1d09bff9c8231ccc9ea70
```
<!-- /showcase:installers -->

¿No sabe qué Mac tiene? Abra el menú Apple → «Acerca de este Mac»: un chip Apple (M1 o superior) usa Apple Silicon; un procesador Intel usa Intel. Los archivos **Source code** que crea GitHub automáticamente no son instaladores de la aplicación.

Tras la instalación inicial, la aplicación detecta nuevas versiones y se actualiza con el botón **«Actualizar»** verificando la firma criptográfica. Si la app en macOS no ofrece la actualización, descargue el `.dmg` más reciente de la tabla anterior.

## Verificar autenticidad

Antes de ejecutar el instalador, compruebe su suma `SHA-256` con el bloque de sumas de verificación debajo de la tabla de descarga anterior para confirmar que el archivo coincide byte a byte con el paquete publicado.

Windows (PowerShell):

<!-- showcase:verification-commands -->
```powershell
Get-FileHash .\GoldenBreeze-FirstInstall-0.27.0-alpha.exe -Algorithm SHA256
```

macOS (Terminal):

```bash
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.27.0-alpha-mac-arm64.dmg
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.27.0-alpha-mac-x64.dmg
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
<!-- /showcase:features -->

## Novedades de esta versión

<!-- showcase:release-notes -->
**[v0.27.0-alpha · Windows x64, macOS (Apple Silicon), macOS (Intel)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.27.0-alpha)**

> **Antes de iniciar un agente después de actualizar.** Al pulsar **Start** (Iniciar), el agente opera mediante la cuenta vinculada, aunque se hubiera guardado en modo de seguimiento y análisis o con la ejecución desactivada. Puede enviar órdenes a esa cuenta. Tras actualizar, el agente permanece detenido hasta que lo inicie manualmente. Las comprobaciones de la cuenta y los límites de riesgo siguen aplicándose.

- Los modos de pantalla ancha y solo gráfico del Panel de Control dan más espacio al gráfico. La tarjeta **Crear una estrategia** de Agent Studio abre la conversación del agente seleccionado con su instrumento e intervalo de tiempo. Replay mantiene la cuenta vinculada. Seleccione **Read available broker range** (Consultar el intervalo disponible del bróker) para elegir un período basado en el historial del bróker. Las cuentas de bróker convencionales pueden usar el perfil **Cuenta estándar (5 % diario / 10 % total)**. El Panel de Control y Ajustes muestran por separado la conexión de MT5 y el permiso para operar. Si un agente se detiene por sí solo, el Panel de Control muestra cuándo y por qué.
- El Panel de Control actualiza la lista de agentes automáticamente. El historial muestra las decisiones del agente seleccionado en su cuenta, incluidas las de configuraciones anteriores. El resumen muestra la última decisión de la configuración activa. La tarjeta de riesgo y sus detalles muestran los mismos importes y la misma hora, con un aviso cuando los datos están desactualizados. Al pulsar **Stop** (Detener), el agente vuelve a consultar sus posiciones con el bróker. La protección termina cuando esa consulta confirma que no quedan posiciones.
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
<!-- /showcase:roadmap -->

[Estado detallado y hoja de ruta (en inglés) →](docs/en/roadmap.md)

## Contacto y colaboración

¿Encontró un error, tiene una pregunta o una sugerencia? Abra un ticket en [GitHub Issues](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues). Indique la versión exacta, plataforma, comportamiento esperado y real; no incluya contraseñas, claves API ni números de cuenta en las capturas.

Estamos abiertos a colaborar en hitos concretos de la plataforma:
- **Integraciones y datos:** conectores para plataformas de trading, brókeres, empresas de fondeo y fuentes de cotizaciones.
- **Casos de uso:** comparta ejemplos de trabajo con varios agentes, sesiones de trading y reglas de riesgo de la cuenta.
- **Patrocinio de módulos y guías:** apoyo a módulos de la hoja de ruta y guías prácticas sobre configuración de agentes y riesgo.

[Debatir sobre colaboración o hacer una consulta en GitHub Issues →](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues)
