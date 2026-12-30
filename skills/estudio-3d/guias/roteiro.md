# Referência e roteiro

O caminho principal é refazer um vídeo que já funcionou: mantém o cenário e a cena, com personagem novo ou o do vídeo. Criar do zero é a segunda opção.

## Adaptar um vídeo
**Na hora de pedir o vídeo**, mandar as páginas de exemplo e 3 ideias de `guias/ideias.md`.

**Quer procurar fora delas?** Animação 3D curta, no nicho dela ou em outra língua, com muito mais visualização que a média daquele perfil. O que serve: história que se entende sem som, gancho nos 2 primeiros segundos, até uns 60 segundos e poucos personagens. Ela manda de 1 a 3 e você diz qual rende mais e por quê.

**Desmontar.** Link ou arquivo, os dois servem: `referencia.py LINK_OU_ARQUIVO episodios/NOME`. Com link, ele baixa sozinho em `original.mp4`. Se não baixar, pedir o arquivo (salvo, ou gravação de tela cortada só no vídeo).

Ele acha os cortes, tira a foto do começo e do fim de cada plano e escreve a fala. **Conferir os cortes sempre:** ele perde troca com clarão, com fusão ou com a câmera andando.
1. Abrir todas as folhas `referencia/tempo-N.jpg` (4 fotos por segundo, com o tempo em cada uma) e a `folha.jpg`. Olhar com mais atenção onde ele escreveu "LONGO, CONFERIR".
2. Faltou ou sobrou corte: rodar de novo no `original.mp4` com a lista completa de onde cada plano começa: `--cortes 1.9,3.83,4.83`.
3. Conferir a fala com a legenda do vídeo, se tiver. A transcrição erra uma palavra ou outra.

Passou de 30 segundos ou de 12 cenas no primeiro vídeo da pessoa: avisar que dá mais trabalho e custa mais, e deixar ela escolher.

**Personagens.** Listar os papéis do original ("o menino", "o pai") e perguntar quem entra em cada um. Seguir `guias/imagens.md`, item 0.

**Roteiro, plano por plano.** Mostrar numa tabela: **Plano · O que acontece (igual ao original) · Fala original · Nossa fala · Duração.**
- Cenário, ação, enquadramento, objeto importante, ordem e duração: iguais.
- **Vídeo gringo:** já entregar a fala traduzida pro português do Brasil, natural, no mesmo tamanho pra caber no tempo. Expressão que não faz sentido aqui vira a nossa equivalente. Depois perguntar só: **"Deixo assim ou quer puxar pro seu nicho?"**
- **Vídeo já em português:** já entregar a fala reescrita com outras palavras, com o mesmo sentido, a mesma emoção e o mesmo tamanho. Nunca copiar igual, nem trocar só uma palavra. Fazer a mesma pergunta no fim.
- **Uma voz por plano.** Duas pessoas falando no mesmo plano, ou frase que passa de um corte pro outro: reescrever com uma fala inteira em cada plano.
- **Voz de fora** (alguém narra e não aparece falando): marcar como narração.
- Nome, marca, logo e texto na tela do original: trocar pelos da pessoa.
- Fala com ganho ou número que ela não consegue provar: trocar e contar.
- Última cena: a chamada da pessoa. Sugerir uma pronta.

**Avisar uma vez, antes de aprovar:** o vídeo original tem dono. Quanto mais ela puser do nicho e das palavras dela, menor a chance de reclamação ou de o post cair, principalmente em anúncio.

Depois do ok, passar pro `roteiro.json` com um plano pra cada plano do original. `segundos` é a duração arredondada pra cima, com espaço pra fala. Pôr em `dura` o tempo exato da cena no original: é ele que mantém o ritmo na montagem.

## Criar do zero
Perguntar uma coisa por vez, com sugestão: o tema, pra quem é e o que quem assiste deve fazer no fim. Propor uma história pronta, não uma lista de opções.

## O que faz um roteiro bom
- **Gancho nos 2 primeiros segundos:** ação ou frase forte, sem apresentação.
- **Um conflito só**, que qualquer pessoa entende sem som.
- **Um plano = uma imagem = um clipe = uma ação.** Entre 2 e 5 segundos cada.
- 1 minuto tem de 18 a 28 planos. Nunca dois planos seguidos com o mesmo enquadramento.
- Fala curta, de gente de verdade. Até umas 2,5 palavras por segundo.
- Reação vale tanto quanto fala: colocar alguns planos mudos, de detalhe ou de cara.
- Chamada final curta, dita pelo personagem.
- Vários finais (seguir, comentar, link): repetir só o último plano.

Mostrar assim, plano por plano: **O que acontece · Fala · Duração.** Depois do ok, gravar no `roteiro.json`.

## roteiro.json
Criar com `estudio.py novo episodios/NOME` e trocar o exemplo. Conferir com `validar`. Descrições em inglês, falas em português.

| Campo | O que é |
|---|---|
| `personagens` | nome em MAIÚSCULA e descrição fixa: cabelo, rosto, roupa, acessórios. Mudou de roupa na história: criar outro nome (`ANA_FESTA`), com a mesma cara e a roupa nova |
| `planos[].id` | `01`, `02`... na ordem do vídeo. É o nome da imagem, da voz e do clipe |
| `segundos` | inteiro, de 2 a 15 |
| `dura` | refazendo um vídeo: a duração da cena no original, em segundos (`referencia/planos.json`). A montagem deixa a cena desse tamanho sem cortar a fala |
| `personagens`, `lugar`, `camera`, `acao`, `som` | o que entra no pedido do clipe |
| `nao_muda` | o que tem que ficar igual: objeto na mão, porta, comida |
| `fala` | `quem`, `jeito` e `texto`. Sem fala, tirar o campo |
| `narracao` | voz por cima da cena, sem ninguém mexer a boca: `quem`, `texto` e, se quiser, `em` (segundo em que entra, padrão 0.2). Usar no lugar de `fala`. Quem narra não precisa estar na cena |
| `zoom`, `foco`, `foco_fim` | aproximação na montagem. `foco` é [horizontal, vertical], de 0 a 1 |
| `trecho` | plano sem fala ou com narração: pedaço do clipe usado, em segundos |
| `folga` | plano com fala: sobra antes e depois da voz. Padrão [0.08, 0.12]. `folga` e `trecho` valem mais que `dura` |
| `voz_em` | só se a boca não encaixar: segundo do clipe em que a fala começa. Com pausa no meio, lista com um tempo por frase: `[0.5, 3.4]` |
| `legenda` | `false` tira a legenda só daquele plano |
| `finais` | `{"seguir": ["20"], "comentar": ["20b"]}`. Plano citado aqui só entra naquele final |
| `musica` | `arquivo`, `inicio` (segundo da faixa) e `volume_db` em relação à voz |
| `efeitos` | `arquivo`, `plano`, `em` (segundo dentro do plano), `volume_db`, `dura`. Som que atravessa cenas (chuva): pôr na primeira cena, com `dura` comprida. `em` negativo adianta o som pra o impacto cair na hora certa |
