# Golden Breeze

<p align="center">
  <a href="README.md">English</a> · <a href="README.uk.md">Українська</a> · <a href="README.ru.md">Русский</a> · <a href="README.es.md">Español</a> · <strong>Português (Brasil)</strong> · <a href="README.zh-CN.md">简体中文</a>
</p>

![Golden Breeze — Plataforma de trading multiagente](assets/brand/golden-breeze-banner-en.svg)

**Plataforma de trading multiagente para Windows e macOS.**

Configure agentes e estratégias para contas do MetaTrader 5. No Painel de controle, você pode iniciar e encerrar sessões de trading e acompanhar as decisões dos agentes, as posições e o estado da conta.

[Vitrine Web (EN)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/en/) · [Vitrine Web (UA)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/uk/) · [Vitrine Web (RU)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/) · [Versão v0.22.6-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.22.6-alpha) · [Histórico de mudanças (EN)](CHANGELOG.md) · [Primeiro início (em inglês)](docs/en/first-start.md) · [Status e Roadmap (em inglês)](docs/en/roadmap.md) · [Feedback e parcerias](#feedback-e-parcerias)

## Download

Pré-lançamento atual: **[v0.22.6-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.22.6-alpha)**, publicado em 2 de dezembro de 2026 (canal `stable`). Ambos os pacotes do macOS exigem **macOS 14.0 (Sonoma) ou posterior**.

| Plataforma | Instalador | Tamanho | SHA-256 |
|---|---|---|---|
| Windows x64 (10 / 11) | [`GoldenBreeze-FirstInstall-0.22.6-alpha.exe`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.22.6-alpha/GoldenBreeze-FirstInstall-0.22.6-alpha.exe) | 389,7 MiB (408.608.136 bytes) | `09fea71eab709ccc2e84228764084d190037135d2707dc46d1d630d1a905d29f` |
| macOS — Apple Silicon (M1+), macOS 14.0 (Sonoma) ou posterior | [`GoldenBreeze-FirstInstall-0.22.6-alpha-mac-arm64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.22.6-alpha/GoldenBreeze-FirstInstall-0.22.6-alpha-mac-arm64.dmg) | 586,2 MiB (614.645.053 bytes) | `dff83870a6e736cb4f5aa34c4e5c4ee8e692ddc2982ba72e97f525b422f9b307` |
| macOS — Intel, macOS 14.0 (Sonoma) ou posterior | [`GoldenBreeze-FirstInstall-0.22.6-alpha-mac-x64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.22.6-alpha/GoldenBreeze-FirstInstall-0.22.6-alpha-mac-x64.dmg) | 624,5 MiB (654.809.234 bytes) | `d5eb121b10b5691ba121cb01af281838b86ca0b6608afa01a11f2cc2a1921184` |

Não sabe qual é o seu Mac? Abra o menu Apple → «Sobre Este Mac»: chip Apple (M1 ou mais recente) usa Apple Silicon; processador Intel usa Intel. Os arquivos **Source code** criados automaticamente pelo GitHub não são instaladores do programa.

Após a instalação inicial, o aplicativo encontra novas versões sozinho e instala pelo botão **«Atualizar»** com verificação criptográfica. Se o app no macOS não oferecer a atualização, baixe o `.dmg` mais recente na tabela acima.

## Verificar autenticidade

Antes de executar o instalador, confira o `SHA-256` do arquivo baixado na tabela acima para confirmar correspondência byte a byte com o pacote publicado.

Windows (PowerShell):

```powershell
Get-FileHash .\GoldenBreeze-FirstInstall-0.22.6-alpha.exe -Algorithm SHA256
```

macOS (Terminal):

```bash
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.22.6-alpha-mac-arm64.dmg
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.22.6-alpha-mac-x64.dmg
```

**Windows:** o instalador `.exe` não tem certificado pago Authenticode, então o Windows SmartScreen pode exibir um alerta. Com o `SHA-256` conferido, clique em *«Mais informações» → «Executar assim mesmo»*. No Windows 11 com *Smart App Control* ativo, arquivos sem assinatura são bloqueados pelo sistema.

**macOS:** a imagem `.dmg` não tem assinatura de código e o app usa certificado próprio do projeto, sem Apple Developer ID nem notarização da Apple. Na primeira abertura, feche o aviso, abra Ajustes do Sistema → Privacidade e Segurança e clique em **«Abrir Mesmo Assim»**.

## Início rápido

1. **Instale o aplicativo.** No Windows, execute o `.exe` (não exige Python separado). No macOS, abra o `.dmg`, copie `Golden Breeze.app` para Aplicativos e confirme a primeira abertura.
2. **Prepare o MetaTrader 5 (para operar).** No macOS, instale o MetaTrader 5 desktop do site da MetaQuotes ou da sua corretora (a versão da App Store não serve), faça login uma vez e instale o Rosetta em Apple Silicon (`softwareupdate --install-rosetta`).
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

**v0.22.6-alpha (2 de dezembro de 2026, Windows x64 e macOS):**

- **Execução via MT5:** use **«Iniciar»** para começar a sessão do agente. Quando a estratégia gera uma ordem, ela segue para a conta Demo ou Real vinculada. O tipo de conta aparece ao lado do agente. Os agentes salvos no modo «MT5 Demo» continuam funcionando.
- **Recusas claras da corretora:** se a corretora rejeitar uma ordem, o registro do Painel exibe o motivo e o código da recusa.
- **Recuperação rápida da sessão do terminal:** se o terminal parar de responder, o app interrompe a negociação nessa conta em poucos segundos e restabelece a sessão automaticamente sem retomar a negociação sozinho; ao fechar um terminal ocioso, exibe imediatamente «Terminal fechado».
- **Correções de atualização e reversão no macOS:** melhor detecção do app em execução por links simbólicos e reversão repetível com restauração de dados.
- **Para usuários do Windows:** como `v0.22.4-alpha` e `v0.22.5-alpha` saíram apenas para macOS, suas melhorias (monitoramento da sessão do terminal, motivos de recusa de login MT5, Codex CLI da Microsoft Store, aba «Risco» no Studio e status de espera de atualização) chegam ao Windows com a `v0.22.6-alpha`.

O histórico completo desde `v0.16.0-alpha` está em [CHANGELOG.md (EN)](CHANGELOG.md) e no [GitHub Releases](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases).

## Limitações

- **Status Alpha:** o produto está em desenvolvimento ativo; formatos de dados, interface e recursos podem mudar.
- **Assinatura e primeira abertura:** sem certificados comerciais Authenticode e Apple Developer ID, Windows e macOS exibem alertas padrão na primeira instalação.
- **Requisitos do macOS:** exige **macOS 14.0 (Sonoma) ou posterior**, MetaTrader 5 desktop da MetaQuotes e Rosetta no Apple Silicon.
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

Encontrou um erro, tem uma dúvida ou sugestão? Abra um chamado no [GitHub Issues](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues). Informe a versão exata (`0.22.6-alpha`), a plataforma, o comportamento esperado e o real; remova senhas, chaves de API e números de conta das capturas de tela.

Estamos abertos a parcerias em entregas concretas da plataforma:
- **Integrações e dados:** conectores para plataformas de trading, corretoras, prop firms e feeds de cotações.
- **Casos de uso:** compartilhe exemplos de como trabalha com vários agentes, sessões de trading e regras de risco da conta.
- **Patrocínio de módulos e guias:** apoio a itens do roadmap e guias práticos sobre configuração de agentes e risco.

[Discutir parceria ou tirar dúvidas no GitHub Issues →](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues)
