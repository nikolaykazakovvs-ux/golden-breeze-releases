# Golden Breeze

<p align="center">
  <a href="README.md">English</a> · <a href="README.uk.md">Українська</a> · <a href="README.ru.md">Русский</a> · <a href="README.es.md">Español</a> · <strong>Português (Brasil)</strong> · <a href="README.zh-CN.md">简体中文</a>
</p>

![Golden Breeze — Plataforma de trading multiagente](assets/brand/golden-breeze-banner-en.svg)

**Plataforma de trading multiagente para Windows e macOS.**

Configure agentes e estratégias para contas do MetaTrader 5. No Painel de controle, você pode iniciar e encerrar sessões de trading e acompanhar as decisões dos agentes, as posições e o estado da conta.

[Vitrine Web (EN)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/en/) · [Vitrine Web (UA)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/uk/) · [Vitrine Web (RU)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/) · [Versão v0.25.2-alpha · Windows x64](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.25.2-alpha) · [Versão v0.26.1-alpha · macOS](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.26.1-alpha) · [Histórico de mudanças (EN)](CHANGELOG.md) · [Primeiro início (em inglês)](docs/en/first-start.md) · [Status e Roadmap (em inglês)](docs/en/roadmap.md) · [Feedback e parcerias](#feedback-e-parcerias)

## Download

As versões preliminares estão disponíveis no canal `stable`: **[v0.25.2-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.25.2-alpha)** para Windows x64 e **[v0.26.1-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.26.1-alpha)** para macOS (Apple Silicon e Intel).

| Plataforma | Instalador | Tamanho |
|---|---|---|
| Windows x64 (10 / 11) | [`GoldenBreeze-FirstInstall-0.25.2-alpha.exe`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.25.2-alpha/GoldenBreeze-FirstInstall-0.25.2-alpha.exe) | 389,9 MiB (408.837.340 bytes) |
| macOS — Apple Silicon (M1+), macOS 14.0 (Sonoma) ou posterior | [`GoldenBreeze-FirstInstall-0.26.1-alpha-mac-arm64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.26.1-alpha/GoldenBreeze-FirstInstall-0.26.1-alpha-mac-arm64.dmg) | 586,4 MiB (614.835.011 bytes) |
| macOS — Intel, macOS 14.0 (Sonoma) ou posterior | [`GoldenBreeze-FirstInstall-0.26.1-alpha-mac-x64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.26.1-alpha/GoldenBreeze-FirstInstall-0.26.1-alpha-mac-x64.dmg) | 624,7 MiB (655.006.125 bytes) |

```text
GoldenBreeze-FirstInstall-0.25.2-alpha.exe
48cfcb8abc20377abb9ced7a6e78992f6a023ca95e8b60d8ed081d729970fd48

GoldenBreeze-FirstInstall-0.26.1-alpha-mac-arm64.dmg
115b7ef8949d05e93fb4fc07289bf22df7cf9b775ad81a01c8681be2fd4c7b94

GoldenBreeze-FirstInstall-0.26.1-alpha-mac-x64.dmg
6d40e6a79b46431979d6fd583437ed33cfd763347e869c1fa2752c24657a8f09
```

Não sabe qual é o seu Mac? Abra o menu Apple → «Sobre Este Mac»: chip Apple (M1 ou mais recente) usa Apple Silicon; processador Intel usa Intel. Os arquivos **Source code** criados automaticamente pelo GitHub não são instaladores do programa.

Após a instalação inicial, o aplicativo encontra novas versões sozinho e instala pelo botão **«Atualizar»** com verificação criptográfica. Se o app no macOS não oferecer a atualização, baixe o `.dmg` mais recente na tabela acima.

## Verificar autenticidade

Antes de executar o instalador, confira o `SHA-256` do arquivo baixado no bloco de somas de verificação abaixo da tabela de download acima para confirmar correspondência byte a byte com o pacote publicado.

Windows (PowerShell):

```powershell
Get-FileHash .\GoldenBreeze-FirstInstall-0.25.2-alpha.exe -Algorithm SHA256
```

macOS (Terminal):

```bash
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.26.1-alpha-mac-arm64.dmg
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.26.1-alpha-mac-x64.dmg
```

**Windows:** o instalador `.exe` não tem certificado pago Authenticode, então o Windows SmartScreen pode exibir um alerta. Com o `SHA-256` conferido, clique em *«Mais informações» → «Executar assim mesmo»*. No Windows 11 com *Smart App Control* ativo, arquivos sem assinatura são bloqueados pelo sistema.

**macOS:** a imagem `.dmg` não tem assinatura de código e o app usa certificado próprio do projeto, sem Apple Developer ID nem notarização da Apple. Na primeira abertura, feche o aviso, abra Ajustes do Sistema → Privacidade e Segurança e clique em **«Abrir Mesmo Assim»**.

## Início rápido

1. **Instale o aplicativo.** No Windows, execute o `.exe` (não exige Python separado). No macOS, abra o `.dmg`, copie `Golden Breeze.app` para Aplicativos e confirme a primeira abertura.
2. **Prepare o MetaTrader 5 (para operar).** No Windows, o instalador já inclui tudo o que o app precisa para rodar; conecte sua conta MT5 (Demo ou Real) em Configurações. No macOS, instale o MetaTrader 5 desktop do site da MetaQuotes ou da sua corretora (a versão da App Store não serve), faça login uma vez e instale o Rosetta em Apple Silicon (`softwareupdate --install-rosetta`).
3. **Conecte um núcleo de IA.** Em **Configurações → Núcleos**, conecte o provedor de sua escolha (Claude CLI, Codex CLI, Antigravity CLI, Kimi CLI, APIs OpenAI/Claude/Gemini/OpenRouter ou Ollama local).
4. **Conecte uma conta e configure um agente.** Adicione uma conta MT5 (Demo ou Real), escolha ativo, estratégia e limites de risco no **Agent Studio** e aplique a configuração.
5. **Inicie a operação.** No **Painel de Controle**, opcionalmente execute uma análise pontual do mercado sem ordens, confira a prontidão e clique em **«Iniciar»**. Instalar ou abrir o app nunca abre ordens automaticamente.

[Guia detalhado de instalação e primeiro início (em inglês) →](docs/en/first-start.md)

## Como parar

O Painel de Controle separa a parada normal, a gestão de posições e o desligamento de emergência:

- **«Parar»** interrompe novas entradas, mas mantém a proteção e o `trailing-stop` nas posições abertas até a corretora confirmar zero posições abertas.
- **Revogar permissão de ordens** e **fechar posições** são ações separadas e explícitas.
- **Parada de emergência do núcleo** (com confirmação em duas etapas) encerra o núcleo imediatamente, incluindo o acompanhamento do `trailing-stop`. As posições não são fechadas, e o stop-loss e o take-profit já registrados na corretora permanecem ativos.

## O que ele faz

- **Painel de Controle gráfico:** gráfico de velas ao vivo do MT5 com linhas da estratégia, marcas de sinais, decisões da IA e negócios da corretora, análise «Estratégia → Núcleo → Corretora», saldo, equity e feed de eventos.
- **Agentes de trading em paralelo:** vários agentes rodam simultaneamente, cada conta usa seu próprio terminal MT5 em segundo plano e agentes na mesma conta compartilham o controle de risco.
- **Agent Studio e catálogo de estratégias:** estratégias integradas e autorais com versões, arquivamento, limites de risco, regras de prop firms (FTMO) e checagem de sinais **Replay** em histórico salvo.
- **Chat com agente e Biblioteca de Conhecimento:** funciona com qualquer núcleo conectado, aceita anexos (imagens, `PDF`, `DOCX`, tabelas, vídeos curtos), biblioteca com citações, busca na web ao vivo e geração de estratégias em Python com cadastro em um clique.
- **Interface e manutenção:** interface trilíngue (`RU` · `UA` · `EN`), temas claro e escuro, atualização em segundo plano por **«Atualizar»** com reversão em caso de falha e envio de relatório de diagnóstico anonimizado (`#GB-XXXXXX`) pela janela «Sobre».

## Novidades desta versão

**v0.26.1-alpha · macOS (Apple Silicon e Intel)**

- macOS: uma cópia do terminal MetaTrader 5 iniciada pelo programa não abre mais como uma janela preta com um canto branco. O terminal agora é iniciado com uma janela normal que não se ativa, e uma cópia cujo estado de janela salvo é minimizado recebe uma posição normal na área de trabalho principal antes do início. A posição de janela definida pelo usuário não é alterada.

**v0.26.0-alpha · macOS (Apple Silicon e Intel)**

- O Painel de controle foi reorganizado em duas colunas de cartões arrastáveis (conta e controle, cotação ao vivo, contexto de mercado e sessão, posições e ordens, trabalho e decisões do agente, registro de eventos); os agentes de trading ficam em um segundo nível do menu à esquerda.
- A memória é exibida por agente selecionado (memória do agente, visão geral, arquivo sem vínculo) com data, fuso horário, número da operação e motivo de cada decisão; o chat com o agente lê apenas as decisões dele até que outro seja nomeado.
- O cartão do gráfico informa o motivo exato quando não há dados e sugere uma ação; os cartões de provedores de LLM mostram conectado (verde) ou não conectado com o motivo (vermelho).
- Correções: «Iniciar» não zera mais a prontidão confirmada, um agente com status desconhecido mostra «sem dados» em vez de «pronto», a revinculação do terminal MT5 após sua atualização é verificada com mais rigor e os textos de erro da corretora na memória ocultam números de conta e caminhos.
- No macOS também são reconhecidos um terminal MetaTrader 5 em execução sob o Wine 11.7 e o pacote oficial atualizado do MetaTrader 5.

**v0.25.2-alpha · Windows x64**

- Em Configurações e Studio → Núcleo aparecem recomendações de modelos CLI baseadas em medições reais (qualidade, ajuste ao orçamento do timeframe, estado da cota) com um botão explícito «Medir»; o modelo escolhido por você não é substituído automaticamente.
- O início da observação contínua usa o agente selecionado mesmo que o agente escolhido antes tenha sido excluído; sem agente selecionado, a solicitação é recusada e a observação não autoriza negociar.

**v0.24.0-alpha · Windows x64 · macOS (Apple Silicon e Intel)**

- Em Configurações → Núcleos → OpenRouter API foi adicionada a opção `openrouter/free` para início gratuito (requer chave de API, sem troca para modelo pago).
- Em contas FTMO MT5, as barras fechadas são preservadas durante intervalos confirmados de sessão e janelas de manutenção, rejeitando lacunas inesperadas na sessão aberta.
- A parada segura verifica as posições gerenciadas em todas as contas conectadas antes de iniciar uma atualização.
- No Windows, a janela de atualização e reversão usa o cartão no estilo do aplicativo, e as verificações de reversão foram reforçadas no macOS e Windows.

**v0.23.0-alpha · Windows x64 e macOS**

- O gráfico em tempo real do painel de controle oferece períodos de M1 a D1, oito tipos de gráfico, indicadores e modo de tela cheia. As preferências de cada agente ficam salvas neste computador. Ao alterar o período do gráfico, a estratégia continua no próprio período.
- Novas estratégias escritas no chat desenham no gráfico com base nas próprias regras. O controle de camadas da estratégia mostra ou oculta o desenho. As marcações das operações continuam visíveis.

- A atualização do Windows a partir da versão 0.22.6 também traz melhorias de versões anteriores. É possível adicionar outra conta enquanto um agente está ativo. Ao voltar à versão anterior, a janela continua indicando qual programa mantém a pasta de instalação aberta.

**v0.22.9-alpha (4 de dezembro de 2026, macOS):**

- **Um agente em execução não bloqueia mais outras contas e agentes:** enquanto um agente opera, você pode adicionar e conectar outras contas de trading, editar contas em que nenhum agente está rodando, criar novos agentes nas Configurações e abrir uma nova campanha de aceitação para o agente selecionado. O funcionamento, as senhas e as permissões dos agentes em execução não são afetados. A conta do agente em execução continua protegida, e adicionar outra linha da mesma conta de corretora continua sendo recusado. As configurações gerais do provedor de modelos continuam bloqueadas enquanto qualquer agente estiver em execução.
- **O limite de tempo do chat depende do nível de raciocínio:** um turno de chat no núcleo Antigravity CLI passa a receber um limite conforme o nível de raciocínio no nome do modelo; para os modelos `…-xhigh` são 420 segundos por chamada em vez de 180. Antes, uma chamada em que o agente escreve uma estratégia podia ser interrompida por tempo.
- **A janela de reversão não fica mais em branco:** a janela «Voltando à versão anterior» não esvazia mais antes de o app fechar; o aviso sobre dados ilegíveis aparece na página já exibida, sem recarregá-la.

**v0.22.8-alpha (3 de dezembro de 2026, macOS):**

- **A página de reversão fica visível:** a página «Voltando à versão anterior» agora permanece na tela por pelo menos 1,5 segundo e não desaparece mais antes de poder ser vista numa reversão rápida.
- **Texto correto na janela de recuperação:** após uma atualização, a janela não mostra mais três falhas seguidas quando apenas uma tentativa falhou. Se a inicialização falhar no início, recomenda voltar à versão anterior; se a reversão não concluir, diz «Repita a reversão»; se não houver versão anterior instalada, informa isso sem sugerir reversão.
- **Mudanças da v0.22.7-alpha incluídas:** a v0.22.7-alpha não foi publicada; ao atualizar no macOS desde a v0.22.6-alpha, a reversão ocorre na janela «Voltando à versão anterior» com reabertura automática e o comentário da ordem não cita mais o tipo de conta. Se a reversão falhar após o app fechar, abra o Golden Breeze para repeti-la.

**v0.22.6-alpha (2 de dezembro de 2026, Windows x64 e macOS):**

- **Execução via MT5:** use **«Iniciar»** para começar a sessão do agente. Quando a estratégia gera uma ordem, ela segue para a conta Demo ou Real vinculada. O tipo de conta aparece ao lado do agente. Os agentes salvos no modo «MT5 Demo» continuam funcionando.
- **Recusas claras da corretora:** se a corretora rejeitar uma ordem, o registro do Painel exibe o motivo e o código da recusa.
- **Recuperação rápida da sessão do terminal:** se o terminal parar de responder, o app interrompe a negociação nessa conta em poucos segundos e restabelece a sessão automaticamente sem retomar a negociação sozinho; ao fechar um terminal ocioso, exibe imediatamente «Terminal fechado».
- **Correções de atualização e reversão no macOS:** melhor detecção do app em execução por links simbólicos e reversão repetível com restauração de dados.
- **Para usuários do Windows:** como `v0.22.4-alpha` e `v0.22.5-alpha` saíram apenas para macOS, suas melhorias (monitoramento da sessão do terminal, motivos de recusa de login MT5, Codex CLI da Microsoft Store, aba «Risco» no Studio e status de espera de atualização) chegam ao Windows com a `v0.22.6-alpha`.

O histórico completo desde `v0.16.0-alpha` está em [CHANGELOG.md (EN)](CHANGELOG.md) e no [GitHub Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases).

## Limitações

- **Status Alpha:** o produto está em desenvolvimento ativo; formatos de dados, interface e recursos podem mudar.
- **Requisitos do macOS para operar:** exige MetaTrader 5 desktop da MetaQuotes e Rosetta no Apple Silicon.
- **Replay não é backtest:** o Replay conta apenas sinais da estratégia no histórico e não simula execução de ordens, lucro ou retorno.
- **Modo de negociação em papel:** ainda não está disponível na interface do aplicativo.
- **Compatibilidade de dados:** após atualizar para `v0.18` ou superior, voltar para `v0.17.3` ou anterior exige restaurar o backup feito antes da atualização.

*Resultados de análises históricas ou em conta demo não garantem resultados semelhantes em conta real. O Golden Breeze não garante lucratividade.*

## Roadmap

- **Gestão multiagente de portfólio:** coordenação de vários agentes em diferentes ativos e sessões, alocação de capital e controle global de drawdown.
- **Mais plataformas de negociação:** ampliação de adaptadores de corretoras e prop firms, incluindo integração dedicada do **TradeLocker** (atualmente MetaTrader 5 e FTMO estão ativos).
- **Fluxos de trabalho salvos:** rotinas reutilizáveis em etapas para prontidão, análise de mercado e revisão periódica de risco.
- **Níveis de acesso e licenciamento:** desenho de chaves de acesso para futuros níveis (`Free` / `Pro` / `Tester`); preços e termos ainda não definidos.
- **Adiado para etapa futura:** editor de código integrado no Studio, motor de backtesting histórico profundo e certificados comerciais de assinatura.

[Status detalhado e Roadmap (em inglês) →](docs/en/roadmap.md)

## Feedback e parcerias

Encontrou um erro, tem uma dúvida ou sugestão? Abra um chamado no [GitHub Issues](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues). Informe a versão exata (`0.25.2-alpha` no Windows ou `0.26.1-alpha` no macOS), a plataforma, o comportamento esperado e o real; remova senhas, chaves de API e números de conta das capturas de tela.

Estamos abertos a parcerias em entregas concretas da plataforma:
- **Integrações e dados:** conectores para plataformas de trading, corretoras, prop firms e feeds de cotações.
- **Casos de uso:** compartilhe exemplos de como trabalha com vários agentes, sessões de trading e regras de risco da conta.
- **Patrocínio de módulos e guias:** apoio a itens do roadmap e guias práticos sobre configuração de agentes e risco.

[Discutir parceria ou tirar dúvidas no GitHub Issues →](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues)
