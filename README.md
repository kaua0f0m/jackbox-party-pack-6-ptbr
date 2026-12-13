# The Jackbox Party Pack 6 — Tradução PT-BR 🇧🇷

Tradução **não oficial**, feita por fã, do **The Jackbox Party Pack 6** (versão Steam/PC) para o português do Brasil, com instalador e desinstalador.

> Você precisa ter o jogo original. Este repositório tem só textos: as traduções deste projeto (em tabelas indexadas por hash, sem o texto original em inglês) e, para o Trivia Murder Party 2, os textos da tradução oficial pt-BR do Party Starter (`files/oficial_tmp2.json`). Nenhum áudio, vídeo, imagem ou executável da Jackbox Games. Projeto sem vínculo com a Jackbox Games.

## O que está traduzido

| Jogo | Situação |
|---|---|
| **Joke Boat** | Temas, bordões, piadas, diário do capitão e interface |
| **Dictionarium** | Palavras, gírias, definições e interface |
| **Push The Button** | Interface e textos do jogo |
| **Role Models** | Perguntas de cultura pop e de situação, análise de dados e interface |
| **Trivia Murder Party 2** | Perguntas, rodada final, minijogos e interface (veja a seção do Party Starter abaixo) |
| **Menu do pacote** | Menu principal, configurações e textos gerais |

**Conteúdo abrasileirado:** perguntas, trocadilhos e referências americanas demais foram trocados por equivalentes brasileiros, no mesmo tom de humor da Jackbox. Nas respostas que foram traduzidas, a resposta original em inglês continua sendo aceita.

**Limitações:**
- A **voz do narrador e as músicas continuam em inglês**, com **legendas em português**.
- Imagens com texto embutido **na tela do jogo** (logos, textos dentro de animações) continuam em inglês.
- **No controle do celular**, as poucas imagens com texto foram refeitas com IA, então algumas ficaram menos bonitas que as originais.

## Trivia Murder Party 2 e o The Jackbox Party Starter

O **The Jackbox Party Starter** (Steam) traz uma tradução **oficial** em pt-BR do Trivia Murder Party 2. Os **textos** dela (perguntas, respostas, rodada final, minijogos, interface e listas de palavras) estão incluídos neste projeto e são usados por id, então o TMP2 fica totalmente em português **mesmo sem o Party Starter**.

O que muda se você tiver o Party Starter instalado: o instalador lê a **sua cópia** e traz também

- a **dublagem em português das perguntas**;
- os **vídeos de abertura** em pt-BR.

Sem o Party Starter, as perguntas do TMP2 ficam **sem voz** (para não falarem em inglês um texto que está em português). As perguntas e categorias que existem no Party Pack 6 mas **não** existem no Party Starter (cerca de 140 perguntas e 26 categorias da rodada final) foram traduzidas por este projeto, no mesmo estilo, e ficam sempre sem voz.

Se você instalar o Party Starter depois, é só rodar o instalador de novo.

## Instalação

1. Feche o jogo.
2. Escolha **uma** das opções:
   - **Mais fácil:** baixe `Instalar-Traducao-PTBR.exe` na página de [**Releases**](../../releases) e dê dois cliques.
   - **Com Python:** baixe este repositório (**Code → Download ZIP**), extraia e dê dois cliques em `instalar.bat`. Requer [Python 3](https://www.python.org/downloads/).
3. Escolha **1) Instalar**.

O instalador acha o jogo (e o Party Starter, se houver) sozinho em todas as bibliotecas da Steam. Se não achar o jogo, ele pede o caminho da pasta `The Jackbox Party Pack 6`.

Antes de gravar a tradução, ele guarda os arquivos originais (em inglês) em `The Jackbox Party Pack 6\_backup_ptbr\`. Só são alterados arquivos de texto e, se você tiver o Party Starter, os áudios das perguntas e os vídeos de abertura do Trivia Murder Party 2, trocados pelos oficiais em pt-BR.

> Se aparecer erro de permissão, clique com o botão direito no instalador e escolha **Executar como administrador**.
> O Windows SmartScreen ou o antivírus pode reclamar do `.exe` por ele não ser assinado. Se preferir, use a opção com Python, que tem o código aberto em `instalar.py`.

## Desinstalação (voltar ao inglês)

Rode o instalador de novo e escolha **2) Desinstalar**. Os arquivos originais são restaurados a partir do `_backup_ptbr`, os arquivos que a tradução acrescentou são removidos e a pasta de backup é apagada.

Outra opção é usar, na Steam, **Propriedades → Arquivos instalados → Verificar integridade dos arquivos**.

> Atualizações do jogo ou a verificação de integridade da Steam podem desfazer a tradução. Nesse caso, é só instalar de novo.

## Celulares (controle) em português

A tela do jogo continua mostrando **jackbox.tv** de propósito. Para ver o **controle no celular em português**, os jogadores devem entrar em:

### 👉 **[kaua0f0m.github.io/jackbox-lol](https://kaua0f0m.github.io/jackbox-lol)**

e digitar o código da sala normalmente. Quem entrar pelo jackbox.tv também joga, mas vê o controle em inglês.

## Linha de comando

```
python instalar.py --instalar
python instalar.py --desinstalar
python instalar.py --pasta "C:\...\The Jackbox Party Pack 6" --instalar
python instalar.py --starter "D:\...\The Jackbox Party Starter" --instalar
python instalar.py --sem-starter --instalar     (não usa a cópia do Party Starter: TMP2 em português, sem dublagem)
```

## Créditos

Os textos (e a dublagem, para quem tem o Party Starter) do **Trivia Murder Party 2** em português vêm da localização oficial do *The Jackbox Party Starter*. Segundo os créditos do próprio jogo:

- **Redação e tradução:** André Rosa, Flávia Assis, Gabriel Rios Borges, Marília Babberg Catapano, Michel Teixeira e Yuri Riccaldone
- **Gerência de projeto de localização:** Michel Teixeira e André Rosa
- **Direção de voz:** Marco Nepomuceno; **gravação:** Rockets Audio; apresentador do TMP2: Pierre Bittencourt
- **Música dos créditos do TMP2:** letra de Gabriel Rios Borges, adaptação de Raphael Gazal, cantada por Sergio Vedder

Todo o resto (Joke Boat, Dictionarium, Push The Button, Role Models, o menu e as perguntas que o Party Starter não tem) foi traduzido por este projeto, com auxílio do Claude (Anthropic).

## Avisos

Projeto feito por fã, sem fins lucrativos e sem vínculo com a Jackbox Games. *The Jackbox Party Pack 6* e *The Jackbox Party Starter* são marcas e obras da Jackbox Games, Inc. Se você é da Jackbox Games e quer que algo seja removido, abra uma issue.

## Estrutura

- `files/`: tabelas de tradução (`tr_*.json`, indexadas por hash do texto original) e `oficial_tmp2.json` (textos oficiais pt-BR do TMP2)
- `instalar.py`: instalador/desinstalador
- `instalar.bat`: atalho que roda o `instalar.py`
