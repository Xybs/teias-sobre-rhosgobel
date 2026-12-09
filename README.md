# Teias sobre Rhosgobel

App companion para uma aventura única, feita por fã, do jogo de tabuleiro **O Senhor dos Anéis: Jornadas na Terra-média**. Ele conduz a partida no estilo do app oficial: mostra o mapa, lê os eventos, pede o resultado dos testes, ativa os inimigos e controla a Fase da Sombra e a ameaça.

> **Spoiler:** o `index.html` traz o roteiro inteiro da aventura. Se você vai jogar, não leia o código.

## O que precisa na mesa

- Caixa básica de *Jornadas na Terra-média*
- Expansão *Caminhos Obscuros* (peças de mapa e inimigos)
- De 2 a 5 heróis de qualquer caixa (básica, *Caminhos Obscuros* ou *Propagação da Guerra*)

## Como abrir

O app é um único arquivo: `index.html`, sem build e sem dependências além das fontes do Google Fonts.

- **Como artifact do Claude** (o jeito principal): a partida é salva na conta Claude e pode continuar em outro aparelho. A voz que lê os textos também funciona.
- **Direto no navegador**: abra o `index.html`. O jogo funciona igual, mas a partida fica salva só naquele navegador e a leitura em voz alta não aparece.

## O que o app faz

- Mapa de hexágonos com as peças pelo número oficial (`203A`, `207A`…), fichas de busca, pessoa, ameaça e exploração, escuridão, inimigos e heróis
- Fichas, inimigos e heróis com ilustrações próprias em SVG, no estilo de ficha de papelão
- Arrastar e dar zoom no mapa; tocar num herói ou inimigo e depois num espaço para movê-lo
- Fichas com a ação do herói antes do evento (Buscar, Conversar, Soltar, Destruir), testes com Passar/Falhar e testes cumulativos
- Ativação dos inimigos no formato oficial (`Mover 3: Ataque Aragorn (ou o herói mais próximo)`), com ataques que variam o atributo que nega
- Fase da Sombra completa: ativações, Etapa da Escuridão, aumento de ameaça e Reagrupamento
- Resistência final que fica mais difícil a cada vez, seleção de heróis, desfazer, crônica da partida e lembretes de regra
- Salvamento automático, "Salvar e sair" e "Continuar partida"

## Estrutura do código

Tudo fica em `index.html`, num único `<script>`, dividido em seções comentadas:

| Seção | O que tem |
|---|---|
| `ROTEIRO` | peças, inimigos, objetivos, textos de abertura e eventos de ameaça |
| `ESTADO` | estado da partida, salvamento local e na conta |
| `EVENTOS` / `OBJETIVOS` | o que cada ficha e cada exploração fazem |
| `INIMIGOS` / `FASE DA SOMBRA` / `ATAQUE DOS HERÓIS` | ativações, ataques e combate |
| `MAPA` | formato das peças, desenho do terreno, fichas e figuras, zoom e toques |
| `RENDER` | tela da partida, faixa de inimigos e retratos |
| `ABERTURA` | tela inicial e seleção de heróis |

## Testes

Os testes jogam a aventura no navegador com Playwright: uma vitória completa, derrota por ameaça, derrota por herói caído, e o salvamento entre dois aparelhos (com um banco simulado).

```bash
pip install playwright
python -m playwright install chromium
python tests/play.py
python tests/cloud.py
```

Para usar um Chrome já instalado, defina `CHROME` com o caminho dele.

## Créditos

Aventura de fã, sem fins comerciais. *Jornadas na Terra-média* é da Fantasy Flight Games; a edição brasileira é da Galápagos. Os nomes de termos e inimigos seguem a tradução oficial em português. Nenhuma arte ou texto do app oficial está incluído aqui: as ilustrações das fichas foram desenhadas para este projeto.
