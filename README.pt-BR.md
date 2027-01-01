# Golden Breeze

<p align="center">
  <a href="README.md">English</a> · <a href="README.uk.md">Українська</a> · <a href="README.ru.md">Русский</a> · <a href="README.es.md">Español</a> · <strong>Português (Brasil)</strong> · <a href="README.zh-CN.md">简体中文</a>
</p>

![Golden Breeze — Plataforma de trading multiagente](assets/brand/golden-breeze-banner-en.svg)

**Plataforma de trading multiagente para Windows e macOS.**

Configure agentes e estratégias para contas do MetaTrader 5. No Painel de controle, você pode iniciar e encerrar sessões de trading e acompanhar as decisões dos agentes, as posições e o estado da conta.

[Vitrine Web (EN)](https://golden-breeze.cognitorops.com/en/) · [Vitrine Web (UA)](https://golden-breeze.cognitorops.com/uk/) · [Vitrine Web (RU)](https://golden-breeze.cognitorops.com/) · [Arquivo do GitHub Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases) · [Histórico de mudanças (EN)](CHANGELOG.md) · [Primeiro início (em inglês)](docs/en/first-start.md) · [Status e Roadmap (em inglês)](docs/en/roadmap.md) · [Feedback e parcerias](#feedback-e-parcerias)

## Download

[Downloads oficiais de instalação (EN)](https://golden-breeze.cognitorops.com/en/#download)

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
Um único clique em **«Parar»** no Painel de Controle interrompe todos os agentes do programa, não apenas o selecionado:
<!-- /showcase:stop-intro -->

<!-- showcase:stop -->
- Novas entradas são recusadas imediatamente, as ordens de entrada pendentes dos agentes são canceladas na corretora e os ciclos de negociação terminam. Se a corretora não confirmar o cancelamento, o Painel de Controle exibe um aviso.
- **O gerenciamento de posições também termina, incluindo o `trailing-stop`.** As posições abertas permanecem na corretora com o stop no último nível e o último take-profit. Para fechar uma posição, use o MetaTrader 5.
- Se o núcleo não responder em 30 segundos, o aplicativo encerra seus processos à força. Ordens manuais e de outros programas não são afetadas.
- Funciona assim a partir da versão 0.30.0. Na 0.29.0 e na 0.29.1, **«Parar»** interrompe apenas o agente selecionado e mantém o gerenciamento das posições abertas; o núcleo tem uma parada de emergência separada.
<!-- /showcase:stop -->

## O que ele faz

<!-- showcase:features -->
- **Painel de Controle gráfico:** gráfico de velas ao vivo do MT5 com linhas da estratégia, marcas de sinais, decisões da IA e negócios da corretora, análise «Estratégia → Núcleo → Corretora», saldo, equity e feed de eventos.
- **Agentes de trading em paralelo:** vários agentes rodam simultaneamente, cada conta usa seu próprio terminal MT5 em segundo plano e agentes na mesma conta compartilham o controle de risco.
- **Agent Studio e catálogo de estratégias:** estratégias integradas e autorais com versões, arquivamento, limites de risco, regras de prop firms (FTMO) e checagem de sinais **Replay** em histórico salvo.
- **Chat com agente e Biblioteca de Conhecimento:** funciona com qualquer núcleo conectado, aceita anexos (imagens, `PDF`, `DOCX`, tabelas, vídeos curtos), biblioteca com citações, busca na web ao vivo e geração de estratégias em Python com cadastro em um clique.
- **Interface e manutenção:** interface trilíngue (`RU` · `UA` · `EN`), temas claro e escuro, atualização em segundo plano por **«Atualizar»** com reversão em caso de falha e envio de relatório de diagnóstico anonimizado (`#GB-XXXXXX`) pela janela «Sobre».
- **Revisar um rascunho com o ATLAS.** No chat do agente de negociação, peça ao ATLAS que edite o rascunho no Studio e confira os sinais com dados históricos salvos. A estratégia ativa permanece inalterada.
<!-- /showcase:features -->

O histórico completo desde `v0.16.0-alpha` está em [CHANGELOG.md (EN)](CHANGELOG.md). O [GitHub Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases) inclui as versões até `v0.31.0-alpha`.

## Limitações

<!-- showcase:requirements -->
- **Status Alpha:** o produto está em desenvolvimento ativo; formatos de dados, interface e recursos podem mudar.
- **Requisitos do macOS:** um Mac com Apple Silicon (M1 ou posterior) e macOS 14.0 ou posterior. Para operar, também são necessários o MetaTrader 5 desktop da MetaQuotes e o Rosetta. Macs com processador Intel não são mais compatíveis.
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
- **Verificação da conexão com o TradeLocker (Planejado).** Para o TradeLocker, planejamos verificar a conexão, a disponibilidade dos dados da conta e das cotações de mercado e quais operações são permitidas.
<!-- /showcase:roadmap -->

[Status detalhado e Roadmap (em inglês) →](docs/en/roadmap.md)

## Feedback e parcerias

Encontrou um erro, tem uma dúvida ou sugestão? Abra um chamado no [GitHub Issues](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues). Informe a versão exata, a plataforma, o comportamento esperado e o real; remova senhas, chaves de API e números de conta das capturas de tela.

Estamos abertos a parcerias em entregas concretas da plataforma:
- **Integrações e dados:** conectores para plataformas de trading, corretoras, prop firms e feeds de cotações.
- **Casos de uso:** compartilhe exemplos de como trabalha com vários agentes, sessões de trading e regras de risco da conta.
- **Patrocínio de módulos e guias:** apoio a itens do roadmap e guias práticos sobre configuração de agentes e risco.

[Discutir parceria ou tirar dúvidas no GitHub Issues →](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues)
