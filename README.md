<p align="center"><img src="assets/icon.png" width="88" height="88" alt="Ícone do AQW2"></p>

# AQW2

Launcher não oficial de AdventureQuest Worlds para **Windows x64**, baseado no Mugetsu e no Ruffle. Reúne o jogo, a AQW Wiki Enhanced, páginas de personagens e tradução local na mesma janela.

## Instalação

1. Na seção **Releases** do [repositório](https://github.com/SultraKiller2/Mugetsu), escolha `AQW2-windows-x64.zip`. O arquivo **Source code** contém os fontes para desenvolvimento.
2. Extraia o ZIP inteiro para uma pasta com permissão de escrita.
3. Execute **AQW2.exe**. Mantenha a pasta `Core` ao lado dele, inclusive ao criar um atalho.

O jogo abre em tela cheia fixa. **Esc** remove o alvo. Para fechar o jogo, use **Alt + F4**. F11 e o botão de tela cheia não alternam para janela nesta edição.

### Requisitos

- Windows 10 ou 11 de 64 bits
- [.NET Desktop Runtime 10 x64](https://dotnet.microsoft.com/download/dotnet/10.0) e [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/)
- Internet para jogar, consultar páginas e baixar os modelos de idioma no primeiro uso

## Controles

| Recurso | Como usar |
| --- | --- |
| Wiki | Clique no **W** junto ao retrato após entrar no jogo ou abra a pesquisa de um item ou missão. |
| Char Page | Abra o perfil completo a partir da prévia. Use o **X** para fechar a página integrada. |
| Chat | Clique no botão de tradução para ligar ou desligar. Clique com o botão direito nele para escolher os idiomas e a confirmação de envio. |
| Descrições | Abra a missão, selecione o consumível ou passe o mouse sobre a habilidade. A tradução é feita sob demanda. |
| Vídeo | Clique com o botão direito no jogo para acessar API gráfica, VSync, limite de FPS e memória. A troca de API pode exigir reinício. |

Para definir a GPU nas preferências do Windows, selecione `Core\AQW2Core.exe`. Inicie o jogo sempre pelo `AQW2.exe`.

## Dados e downloads

A tradução é processada no computador. Cada par de idiomas é baixado quando necessário e verificado por SHA-256 antes da instalação. Os pacotes têm aproximadamente 64 a 206 MiB cada. Se a primeira mensagem exceder o tempo de espera, tente novamente após o download. A tradução automática pode errar termos do jogo.

Os modelos ficam em `%LOCALAPPDATA%\Mugetsu\Models`. A Wiki e as páginas integradas usam `%LOCALAPPDATA%\MugetsuWiki`. Esses nomes mantêm a compatibilidade com instalações anteriores. O jogo, os sites visitados e os downloads usam a rede. Evite compartilhar perfis, conversas ou arquivos de sessão em relatos de problemas.

## Desenvolvimento

Veja o [guia de compilação](docs/BUILD.md) e o [histórico de alterações](CHANGELOG.md). O núcleo usa a distribuição Windows x64 do Mugetsu 2.0.3 como base e aplica alterações verificadas nessa versão específica. Os scripts e os patches da base estão em `src/Core`.

## Créditos e licença

Baseado em [Mugetsu](https://github.com/mugetsu-aqw/mugetsu), [Ruffle](https://github.com/ruffle-rs/ruffle) e [AQW Wiki Enhanced](https://github.com/60GHz/aqw-wiki-enhanced). Agradecimentos aos autores e colaboradores desses projetos.

As modificações de código desta distribuição são disponibilizadas sob a [GNU GPL v3](LICENSE). Dependências, dados e recursos de terceiros mantêm suas respectivas licenças e titularidade. Consulte [os avisos de terceiros](LICENSES/THIRD-PARTY-NOTICES.txt) e [a origem dos componentes](docs/COMPONENTS.md).

AdventureQuest Worlds e a arte do ícone pertencem aos respectivos titulares. Projeto independente, sem afiliação ou endosso da Artix Entertainment.
