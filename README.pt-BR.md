# Golden Breeze

<p align="center">
  <a href="README.md">English</a> · <a href="README.uk.md">Українська</a> · <a href="README.ru.md">Русский</a> · <a href="README.es.md">Español</a> · <strong>Português (Brasil)</strong> · <a href="README.zh-CN.md">简体中文</a>
</p>

![Golden Breeze — Plataforma de trading multiagente](assets/brand/golden-breeze-banner-en.svg)

**Plataforma de trading multiagente para Windows e macOS.**

Configure agentes e estratégias para contas do MetaTrader 5. No Painel de controle, você pode iniciar e encerrar sessões de trading e acompanhar as decisões dos agentes, as posições e o estado da conta.

[Vitrine Web (EN)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/en/) · [Vitrine Web (UA)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/uk/) · [Vitrine Web (RU)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/) · [GitHub Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases) · [Histórico de mudanças (EN)](CHANGELOG.md) · [Primeiro início (em inglês)](docs/en/first-start.md) · [Status e Roadmap (em inglês)](docs/en/roadmap.md) · [Feedback e parcerias](#feedback-e-parcerias)

## Download

<!-- showcase:installers -->
Pacotes FirstInstall no canal `stable` — [v0.27.0-alpha · Windows x64, macOS (Apple Silicon), macOS (Intel)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.27.0-alpha)

| Plataforma | Instalador | Tamanho | Data de lançamento |
|---|---|---|---|
| Windows x64 (10 / 11) | [`GoldenBreeze-FirstInstall-0.27.0-alpha.exe`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.27.0-alpha/GoldenBreeze-FirstInstall-0.27.0-alpha.exe) | 390,4 MiB (409.386.264 bytes) | 11.12.2026 |
| macOS — Apple Silicon (M1+), macOS 14.0 (Sonoma) ou posterior | [`GoldenBreeze-FirstInstall-0.27.0-alpha-mac-arm64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.27.0-alpha/GoldenBreeze-FirstInstall-0.27.0-alpha-mac-arm64.dmg) | 587,1 MiB (615.609.561 bytes) | 11.12.2026 |
| macOS — Intel, macOS 14.0 (Sonoma) ou posterior | [`GoldenBreeze-FirstInstall-0.27.0-alpha-mac-x64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.27.0-alpha/GoldenBreeze-FirstInstall-0.27.0-alpha-mac-x64.dmg) | 625,3 MiB (655.646.701 bytes) | 11.12.2026 |

```text
GoldenBreeze-FirstInstall-0.27.0-alpha.exe
6e8d59728fbf554e0239055218db417576aa10dbc59c05506486277af8865cf0

GoldenBreeze-FirstInstall-0.27.0-alpha-mac-arm64.dmg
e9bfa2a1d7343e3ae744817b3f81a0778e15ab3cc9c0dbaa4f1df3f12109843a

GoldenBreeze-FirstInstall-0.27.0-alpha-mac-x64.dmg
a3da159a1a50f60d0da4b56ba15c5a6a0c7f945fbba1d09bff9c8231ccc9ea70
```
<!-- /showcase:installers -->

Não sabe qual é o seu Mac? Abra o menu Apple → «Sobre Este Mac»: chip Apple (M1 ou mais recente) usa Apple Silicon; processador Intel usa Intel. Os arquivos **Source code** criados automaticamente pelo GitHub não são instaladores do programa.

Após a instalação inicial, o aplicativo encontra novas versões sozinho e instala pelo botão **«Atualizar»** com verificação criptográfica. Se o app no macOS não oferecer a atualização, baixe o `.dmg` mais recente na tabela acima.

## Verificar autenticidade

Antes de executar o instalador, confira o `SHA-256` do arquivo baixado no bloco de somas de verificação abaixo da tabela de download acima para confirmar correspondência byte a byte com o pacote publicado.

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

**Windows:** o instalador `.exe` não tem certificado pago Authenticode, então o Windows SmartScreen pode exibir um alerta. Com o `SHA-256` conferido, clique em *«Mais informações» → «Executar assim mesmo»*. No Windows 11 com *Smart App Control* ativo, arquivos sem assinatura são bloqueados pelo sistema.

**macOS:** a imagem `.dmg` não tem assinatura de código e o app usa certificado próprio do projeto, sem Apple Developer ID nem notarização da Apple. Na primeira abertura, feche o aviso, abra Ajustes do Sistema → Privacidade e Segurança e clique em **«Abrir Mesmo Assim»**.

## Início rápido

<!-- showcase:start -->
1. **Instale o aplicativo.** No Windows, execute o `.exe` (não exige Python separado). No macOS, abra o `.dmg`, copie `Golden Breeze.app` para Aplicativos e confirme a primeira abertura.
2. **Prepare o MetaTrader 5 (para operar).** No Windows, o instalador já inclui tudo o que o app precisa para rodar; conecte sua conta MT5 (Demo ou Real) em Configurações. No macOS, instale o MetaTrader 5 desktop do site da MetaQuotes ou da sua corretora (a versão da App Store não serve), faça login uma vez e instale o Rosetta em Apple Silicon (`softwareupdate --install-rosetta`).
3. **Conecte um núcleo de IA.** Em **Configurações → Núcleos**, conecte o provedor de sua escolha (Claude CLI, Codex CLI, Antigravity CLI, Kimi CLI, APIs OpenAI/Claude/Gemini/OpenRouter ou Ollama local).
4. **Conecte uma conta e configure um agente.** Adicione uma conta MT5 (Demo ou Real), escolha ativo, estratégia e limites de risco no **Agent Studio** e aplique a configuração.
5. **Inicie a operação.** No **Painel de Controle**, opcionalmente execute uma análise pontual do mercado sem ordens, confira a prontidão e clique em **«Iniciar»**. Instalar ou abrir o app nunca abre ordens automaticamente.
<!-- /showcase:start -->

[Guia detalhado de instalação e primeiro início (em inglês) →](docs/en/first-start.md)

## Como parar

<!-- showcase:stop-intro -->
O Painel de Controle separa a parada normal, a gestão de posições e o desligamento de emergência:
<!-- /showcase:stop-intro -->

<!-- showcase:stop -->
- **«Parar»** interrompe novas entradas, mas mantém a proteção e o `trailing-stop` nas posições abertas até a corretora confirmar zero posições abertas.
- **Revogar permissão de ordens** e **fechar posições** são ações separadas e explícitas.
- **Parada de emergência do núcleo** exige duas confirmações. Quando o Painel de Controle confirma a parada, o núcleo encerra o acompanhamento ativo das posições, incluindo o `trailing-stop`. As posições abertas e as ordens de stop-loss e take-profit já registradas na corretora permanecem.
<!-- /showcase:stop -->

## O que ele faz

<!-- showcase:features -->
- **Painel de Controle gráfico:** gráfico de velas ao vivo do MT5 com linhas da estratégia, marcas de sinais, decisões da IA e negócios da corretora, análise «Estratégia → Núcleo → Corretora», saldo, equity e feed de eventos.
- **Agentes de trading em paralelo:** vários agentes rodam simultaneamente, cada conta usa seu próprio terminal MT5 em segundo plano e agentes na mesma conta compartilham o controle de risco.
- **Agent Studio e catálogo de estratégias:** estratégias integradas e autorais com versões, arquivamento, limites de risco, regras de prop firms (FTMO) e checagem de sinais **Replay** em histórico salvo.
- **Chat com agente e Biblioteca de Conhecimento:** funciona com qualquer núcleo conectado, aceita anexos (imagens, `PDF`, `DOCX`, tabelas, vídeos curtos), biblioteca com citações, busca na web ao vivo e geração de estratégias em Python com cadastro em um clique.
- **Interface e manutenção:** interface trilíngue (`RU` · `UA` · `EN`), temas claro e escuro, atualização em segundo plano por **«Atualizar»** com reversão em caso de falha e envio de relatório de diagnóstico anonimizado (`#GB-XXXXXX`) pela janela «Sobre».
<!-- /showcase:features -->

## Novidades desta versão

<!-- showcase:release-notes -->
**[v0.27.0-alpha · Windows x64, macOS (Apple Silicon), macOS (Intel)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.27.0-alpha)**

> **Antes de iniciar um agente após a atualização.** Ao clicar em **Start** (Iniciar), o agente opera pela conta vinculada, mesmo que tenha sido salvo em modo de monitoramento e análise ou com a execução desativada. Ele pode enviar ordens para essa conta. Após a atualização, o agente permanece parado até receber um comando manual de início. As verificações da conta e os limites de risco continuam valendo.

- Os modos de tela larga e somente gráfico do Painel de Controle dão mais espaço ao gráfico. O cartão **Criar uma estratégia** do Agent Studio abre a conversa do agente selecionado com o instrumento e o período gráfico correspondentes. O Replay mantém a conta vinculada. Selecione **Read available broker range** (Consultar o intervalo disponível na corretora) para escolher um período com base no histórico da corretora. Contas comuns de corretora podem usar o perfil **Conta padrão (5% ao dia / 10% no total)**. O Painel de Controle e as Configurações mostram separadamente a conexão do MT5 e a permissão para operar. Quando um agente para por conta própria, o Painel de Controle mostra o horário e o motivo.
- O Painel de Controle atualiza a lista de agentes automaticamente. O histórico mostra as decisões do agente selecionado na conta correspondente, inclusive as tomadas em configurações anteriores. O resumo mostra a última decisão da configuração ativa. O cartão de risco e os detalhes exibem os mesmos valores e horário, com um aviso quando os dados estão desatualizados. Ao clicar em **Stop** (Parar), o agente consulta novamente suas posições na corretora. A proteção termina quando essa consulta confirma que nenhuma posição permanece aberta.
<!-- /showcase:release-notes -->

O histórico completo desde `v0.16.0-alpha` está em [CHANGELOG.md (EN)](CHANGELOG.md) e no [GitHub Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases).

## Limitações

<!-- showcase:requirements -->
- **Status Alpha:** o produto está em desenvolvimento ativo; formatos de dados, interface e recursos podem mudar.
- **Requisitos do macOS para operar:** exige MetaTrader 5 desktop da MetaQuotes e Rosetta no Apple Silicon.
- **Replay não é backtest:** o Replay conta apenas sinais da estratégia no histórico e não simula execução de ordens, lucro ou retorno.
- **Modo de negociação em papel:** ainda não está disponível na interface do aplicativo.
- **Compatibilidade de dados:** após atualizar para `v0.18` ou superior, voltar para `v0.17.3` ou anterior exige restaurar o backup feito antes da atualização.
<!-- /showcase:requirements -->

*Resultados de análises históricas ou em conta demo não garantem resultados semelhantes em conta real. O Golden Breeze não garante lucratividade.*

## Roadmap

<!-- showcase:roadmap -->
- **Gestão multiagente de portfólio:** coordenação de vários agentes em diferentes ativos e sessões, alocação de capital e controle global de drawdown.
- **Mais plataformas de negociação:** ampliação de adaptadores de corretoras e prop firms, incluindo integração dedicada do **TradeLocker** (atualmente MetaTrader 5 e FTMO estão ativos).
- **Fluxos de trabalho salvos:** rotinas reutilizáveis em etapas para prontidão, análise de mercado e revisão periódica de risco.
- **Níveis de acesso e licenciamento:** desenho de chaves de acesso para futuros níveis (`Free` / `Pro` / `Tester`); preços e termos ainda não definidos.
- **Adiado para etapa futura:** editor de código integrado no Studio, motor de backtesting histórico profundo e certificados comerciais de assinatura.
<!-- /showcase:roadmap -->

[Status detalhado e Roadmap (em inglês) →](docs/en/roadmap.md)

## Feedback e parcerias

Encontrou um erro, tem uma dúvida ou sugestão? Abra um chamado no [GitHub Issues](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues). Informe a versão exata, a plataforma, o comportamento esperado e o real; remova senhas, chaves de API e números de conta das capturas de tela.

Estamos abertos a parcerias em entregas concretas da plataforma:
- **Integrações e dados:** conectores para plataformas de trading, corretoras, prop firms e feeds de cotações.
- **Casos de uso:** compartilhe exemplos de como trabalha com vários agentes, sessões de trading e regras de risco da conta.
- **Patrocínio de módulos e guias:** apoio a itens do roadmap e guias práticos sobre configuração de agentes e risco.

[Discutir parceria ou tirar dúvidas no GitHub Issues →](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues)
