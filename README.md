# The Jackbox Party Pack 6 — Tradução PT-BR 🇧🇷

Tradução **não oficial**, feita por fã, do **The Jackbox Party Pack 6** (versão Steam/PC) para o português do Brasil, com instalador e desinstalador.

> Você precisa ter o jogo original. Este repositório tem só os textos traduzidos (em tabelas indexadas por hash, sem o texto original em inglês): nenhum áudio, vídeo, imagem ou executável da Jackbox Games. Projeto sem vínculo com a Jackbox Games.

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

O **The Jackbox Party Starter** (Steam) traz uma tradução **oficial** em pt-BR do Trivia Murder Party 2, com dublagem das perguntas. Este projeto **não redistribui nada dele**: se você tiver o Party Starter instalado, o instalador lê a **sua cópia** e usa:

- a tradução oficial de perguntas, respostas e rodada final (as mesmas do Party Pack 6, por id);
- a **dublagem em português das perguntas**;
- os vídeos de abertura e as listas de palavras em pt-BR.

As perguntas e categorias que existem no Party Pack 6 mas **não** existem no Party Starter (cerca de 140 perguntas e 26 categorias da rodada final) foram traduzidas por este projeto, no mesmo estilo, e ficam **sem voz** (para não falarem em inglês um texto que está em português).

**Sem o Party Starter**, o Trivia Murder Party 2 **continua em inglês** (o resto do pacote é traduzido normalmente). Basta instalar o Party Starter e rodar o instalador de novo.

## Instalação

1. Feche o jogo.
2. Escolha **uma** das opções:
   - **Mais fácil:** baixe `Instalar-Traducao-PTBR.exe` na página de [**Releases**](../../releases) e dê dois cliques.
   - **Com Python:** baixe este repositório (**Code → Download ZIP**), extraia e dê dois cliques em `instalar.bat`. Requer [Python 3](https://www.python.org/downloads/).
3. Escolha **1) Instalar**.

O instalador acha o jogo (e o Party Starter, se houver) sozinho em todas as bibliotecas da Steam. Se não achar o jogo, ele pede o caminho da pasta `The Jackbox Party Pack 6`.

Antes de gravar a tradução, ele guarda os arquivos originais (em inglês) em `The Jackbox Party Pack 6\_backup_ptbr\`. Só são alterados arquivos de texto, e, no Trivia Murder Party 2, os áudios das perguntas e os vídeos de abertura trocados pelos oficiais em pt-BR.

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
python instalar.py --sem-starter --instalar
```

## Avisos

Projeto feito por fã, sem fins lucrativos e sem vínculo com a Jackbox Games. *The Jackbox Party Pack 6* e *The Jackbox Party Starter* são marcas e obras da Jackbox Games, Inc. Se você é da Jackbox Games e quer que algo seja removido, abra uma issue.

## Estrutura

- `files/`: tabelas de tradução (`tr_*.json`, indexadas por hash do texto original)
- `instalar.py`: instalador/desinstalador
- `instalar.bat`: atalho que roda o `instalar.py`
