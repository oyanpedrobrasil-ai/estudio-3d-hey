# Animação

Modelo: Happy Wan, na fal.ai, 720p. O programa manda a imagem do plano e a voz no tempo certo. Os preços estão em `programas/base.py`; se passou muito tempo, conferir na página do modelo antes de dizer o valor. Até 14/01/2027 o programa já conta metade do preço (promoção da fal.ai): dizer sempre o valor que sai em `custo`, nunca de cabeça.

## Ordem
1. `estudio.py validar EP` e `estudio.py vozes EP`, sem erro.
2. **Teste:** escolher o plano mais difícil que tenha fala. `custo EP ID`, dizer o valor, esperar o ok.
3. `animar EP ID --aprovado VALOR`.
4. `folha EP clipes ID`, conferir, mostrar o clipe e esperar o ok.
5. `custo EP`, dizer quantos clipes, segundos e o total. Esperar o ok. `animar EP IDS --aprovado TOTAL`. Demora alguns minutos por clipe: rodar em segundo plano.
6. Conferir todos.

O `animar` recusa passar do valor aprovado e recusa pedir duas vezes o mesmo plano. Se a internet cair, usar `baixar`: o clipe já está pago.

## Pedido bom
- Uma ação por clipe, do quadro inicial até um fim claro.
- Câmera parada (`locked, same framing from start to end`) ou bem lenta (`moving in very slowly and smoothly`).
- Dizer o que **não** muda. É o que evita objeto sumindo.
- Se duas pessoas aparecem, dizer o que quem está calado faz, com a boca fechada.
- Mão perto do rosto, comida e objeto trocando de mão dão defeito. Simplificar antes de pagar.

## Conferir cada clipe
Mãos e braços, rosto igual, boca mexendo só em quem fala, objeto no lugar, ninguém surgindo, nenhuma letra. Defeito só no começo, no fim ou na borda se resolve na montagem com `trecho`, `zoom` e `foco`, sem gastar.

Pra refazer: renomear o `.mp4` e o `.json` do plano, corrigir o texto, dizer o custo de novo e esperar o ok.
