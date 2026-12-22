# Montagem para Windows x64

## Ferramentas

Use um caminho curto, por exemplo `C:\dev\AQW2`. O ambiente de referência usa Python 3.12 x64, [Haxe 4.3.7](https://haxe.org/download/version/4.3.7/) e [.NET SDK 10](https://dotnet.microsoft.com/download/dotnet/10.0) (10.0.404 no teste). Disponibilize `haxe` e `dotnet` no PATH. Basta o Desktop Runtime para jogar.

Na raiz dos fontes, execute no PowerShell:

```powershell
py -3.12 -B -X utf8 scripts/build.py
Get-FileHash dist/AQW2-windows-x64.zip -Algorithm SHA256
```

Compare o resultado com `dist/SHA256SUMS.txt`. O ZIP e o arquivo de verificação são gerados em `dist`. Use `--cache CAMINHO` para reutilizar os downloads e `--dist CAMINHO` para mudar a saída. O SDK restaura o WebView2 pelo NuGet. O cache local do NuGet é independente da pasta `.cache`.

## Como a versão é montada

1. O script baixa as entradas de `scripts/dependencies.json` e confere todos os hashes. Ele extrai o Python embutido e os arquivos necessários das bibliotecas indicados em `scripts/runtime-files.txt`. Os modelos não são empacotados.
2. O Haxe compila `src/Core/ChatUI.hx`. Os módulos de `src/Core/avm` leem o ABC do playerglobal original e montam as alterações de áudio, navegação, descrições, retrato e chat.
3. `src/Core/native.json` registra os deslocamentos, bytes esperados e substituições da interface nativa, tela cheia e renderização. `branding.py` aplica os recursos de identidade visual. O montador rejeita um executável de outra versão ou Python com otimização de asserts.
4. O SDK compila `src/Launcher` com o índice inicial `quests.gz`. O empacotador inclui a extensão e os tradutores, testa a importação das bibliotecas e verifica o ZIP.

### Limites da reprodução

O núcleo é uma adaptação do **binário oficial Windows x64**, não um fork Rust que possa ser recompilado livremente com outros offsets. Os fontes, patches e instruções da base estão em `src/Core/upstream`, incluindo o commit do Ruffle e a versão do Rust. Compilar essa base com uma toolchain diferente pode alterar o layout. Não desative as verificações. O build normal usa o ZIP oficial com hash fixo.

O SDK pode emitir MSB3277 para a referência WPF transitiva do WebView2. O launcher usa WinForms. Na montagem de referência, os executáveis coincidiram com os arquivos testados. Os horários de arquivos no ZIP podem mudar entre montagens.

| Arquivo de referência | SHA-256 |
| --- | --- |
| Mugetsu.exe de entrada | `328ca682f73a75af40b0ad3e005ff98880f5b022749357f94e065668350ab61a` |
| AQW2.exe | `7eb4847f5e724d8a596d0d39cfb247b2343834522e81d3f159806653b7e143e8` |
| Core/AQW2Core.exe | `c68ac8f63a84b30aa650af0cdcbe6468e09815c3ff61622c8b464d5bb4140cc8` |

## Distribuição

Teste a montagem em uma extração limpa. Verifique o início em tela cheia, fechamento, menus, Wiki e traduções. Publique o ZIP para Windows e o arquivo de hashes na mesma release da tag dos fontes correspondentes. Inclua uma indicação clara de onde baixar esses fontes. Preserve os avisos de terceiros e identifique as mudanças em cada versão.
