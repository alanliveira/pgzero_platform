# PGZero Platform

Pequeno jogo de plataforma feito com Pygame Zero.

## Descrição
- Plataforma 2D com jogador, inimigos, projéteis e plataformas.
- Background em tile repetido, música de fundo em loop e efeitos sonoros.

## Requisitos
- Linux
- Python (veja seção de instalação)
- Dependências listadas em `requirements.txt`

## Instalação do Python (usando mise)
> ## Mise
>
> como trabalhar com o mise segue o [Guia oficial](https://mise.jdx.dev/getting-started.html)

```bash
mise install
```

## Setup do projeto
- Torne os scripts executáveis e rode o setup:

```bash
chmod +x bin/setup
./bin/setup
```

## Executar o jogo
- Inicie o jogo com:

```bash
chmod +x bin/start
./bin/start
```

ou simplesmente:

```bash
bin/start
```

## Controles
- Movimentação: setas esquerda/direita ou `A`/`D`
- Pular: `Espaço`, `W` ou `Seta para cima`
- Atirar: clicar com o mouse (projéteis são criados na posição do jogador em direção ao clique)

## Áudio
- Música de fundo: arquivo `background` (rodando em loop). Ao dar `GAME OVER` a música para; ao respawn ela reinicia.
- Efeitos: `gun` (ao disparar) e `explosion` (ao atingir inimigo).

## Estrutura do repositório
- `game.py` - código do jogo
- `images/` - sprites e background tile (`background.png`, `player.png`, `enemy.png`, etc.)
- `sounds/` - efeitos sonoros (`gun`, `explosion`)
- `music/` - arquivos de música (`background`)
- `bin/` - scripts utilitários (`setup`, `start`)

## Observações
- Se algum som ou imagem não carregar, verifique os nomes dos arquivos em `images/`, `sounds/` e `music/`.
- Se desejar, posso rodar uma checagem de sintaxe (`python -m py_compile game.py`) ou iniciar o jogo para você testar os sons agora.

## Criando um ambiente virtual (recomendado)

Use um ambiente virtual para isolar dependências. Exemplo com o módulo `venv` do Python:

```bash
# criar o ambiente
python3 -m venv .venv

# ativar (Linux/macOS)
source .venv/bin/activate

# instalar dependências
pip install -r requirements.txt
```

Alternativas:
- `pipenv install` para usar Pipenv
- `conda create -n myenv python=3.x` para usar Conda

Se você usa `mise`, instale o Python antes e então crie o ambiente virtual normalmente.
