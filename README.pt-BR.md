# Golden Breeze

<p align="center">
  <a href="README.md">English</a> · <a href="README.uk.md">Українська</a> · <a href="README.ru.md">Русский</a> · <a href="README.es.md">Español</a> · <strong>Português (Brasil)</strong> · <a href="README.zh-CN.md">简体中文</a>
</p>

![Golden Breeze — Plataforma de trading multiagente](assets/brand/golden-breeze-banner-en.svg)

**Plataforma de trading multiagente para Windows e macOS.**

Configure agentes e estratégias para contas do MetaTrader 5. No Painel de controle, você pode iniciar e encerrar sessões de trading e acompanhar as decisões dos agentes, as posições e o estado da conta.

[Vitrine Web (EN)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/en/) · [Vitrine Web (UA)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/uk/) · [Vitrine Web (RU)](https://nikolaykazakovvs-ux.github.io/golden-breeze-releases/) · [Versão v0.22.6-alpha (Windows)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.22.6-alpha) · [Versão v0.22.8-alpha (macOS)](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.22.8-alpha) · [Histórico de mudanças (EN)](CHANGELOG.md) · [Primeiro início (em inglês)](docs/en/first-start.md) · [Status e Roadmap (em inglês)](docs/en/roadmap.md) · [Feedback e parcerias](#feedback-e-parcerias)

## Download

Pré-lançamentos atuais (canal `stable`): **[v0.22.8-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.22.8-alpha)** para macOS, publicado em 3 de dezembro de 2026, e **[v0.22.6-alpha](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/tag/v0.22.6-alpha)** para Windows x64, publicado em 2 de dezembro de 2026. O Windows x64 continua, por ora, na v0.22.6-alpha. Ambos os pacotes do macOS exigem **macOS 14.0 (Sonoma) ou posterior**.

| Plataforma | Instalador | Tamanho | SHA-256 |
|---|---|---|---|
| Windows x64 (10 / 11) | [`GoldenBreeze-FirstInstall-0.22.6-alpha.exe`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.22.6-alpha/GoldenBreeze-FirstInstall-0.22.6-alpha.exe) | 389,7 MiB (408.608.136 bytes) | `09fea71eab709ccc2e84228764084d190037135d2707dc46d1d630d1a905d29f` |
| macOS — Apple Silicon (M1+), macOS 14.0 (Sonoma) ou posterior | [`GoldenBreeze-FirstInstall-0.22.8-alpha-mac-arm64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.22.8-alpha/GoldenBreeze-FirstInstall-0.22.8-alpha-mac-arm64.dmg) | 586,1 MiB (614.609.355 bytes) | `92816e9c70c9c7cecbd13e82dfd94eb066c6ab74c66ff456e8d59c115f33ed9c` |
| macOS — Intel, macOS 14.0 (Sonoma) ou posterior | [`GoldenBreeze-FirstInstall-0.22.8-alpha-mac-x64.dmg`](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/releases/download/v0.22.8-alpha/GoldenBreeze-FirstInstall-0.22.8-alpha-mac-x64.dmg) | 624,3 MiB (654.662.756 bytes) | `ffe7e4aafeeb76d3d9c40f3fbb9ce94932aea5db1f96c9c03e3ca80d67857c85` |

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
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.22.8-alpha-mac-arm64.dmg
shasum -a 256 ~/Downloads/GoldenBreeze-FirstInstall-0.22.8-alpha-mac-x64.dmg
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

**v0.22.8-alpha (3 de dezembro de 2026, macOS):**

- **A página de reversão fica visível:** a página «Voltando à versão anterior» agora permanece na tela por pelo menos um segundo e meio. Numa reversão rápida o app podia fechar poucas dezenas de milissegundos depois de carregar a página, antes que desse tempo de vê-la.
- **Texto correto na janela de recuperação:** após uma atualização, a janela não diz mais «Três inicializações seguidas falharam» quando falhou apenas uma tentativa; essa linha foi mantida para três inicializações falhas seguidas. Quando a inicialização para antes do servidor, a janela recomenda voltar à versão anterior; se a reversão não foi concluída, diz «Repita a reversão»; se não há versão anterior no computador, informa isso e não sugere reverter.
- **As mudanças da v0.22.7-alpha chegam com esta versão:** a v0.22.7-alpha não foi publicada, então quem atualiza no macOS a partir da v0.22.6-alpha também recebe as mudanças dela: a reversão roda na própria janela «Voltando à versão anterior» e a versão anterior reabre sozinha, em vez de o app desaparecer; o comentário da ordem não cita mais o tipo de conta. Limitação conhecida: se o auxiliar falhar depois que o app fechar, o app não reabre sozinho; ao abrir o Golden Breeze aparece a janela de recuperação, que oferece repetir a reversão.

**v0.22.6-alpha (2 de dezembro de 2026, Windows x64 e macOS; o Windows x64 continua nesta versão):**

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

Encontrou um erro, tem uma dúvida ou sugestão? Abra um chamado no [GitHub Issues](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues). Informe a versão exata (`0.22.8-alpha` no macOS, `0.22.6-alpha` no Windows), a plataforma, o comportamento esperado e o real; remova senhas, chaves de API e números de conta das capturas de tela.

Estamos abertos a parcerias em entregas concretas da plataforma:
- **Integrações e dados:** conectores para plataformas de trading, corretoras, prop firms e feeds de cotações.
- **Casos de uso:** compartilhe exemplos de como trabalha com vários agentes, sessões de trading e regras de risco da conta.
- **Patrocínio de módulos e guias:** apoio a itens do roadmap e guias práticos sobre configuração de agentes e risco.

[Discutir parceria ou tirar dúvidas no GitHub Issues →](https://github.com/nikolaykazakovvs-ux/golden-breeze-releases/issues)
