---
name: estudio-3d
description: Cria vídeos verticais (9:16) em animação 3D estilo filme animado, do roteiro ao mp4 pronto - personagens com o mesmo rosto, cenários, storyboard, vozes, animação com a boca seguindo a voz, efeitos, música e legenda. O caminho principal é refazer, cena por cena, um vídeo que já deu certo, com os personagens da própria pessoa. Use quando a pessoa mandar um vídeo animado pra "adaptar", "fazer igual" ou "trocar o personagem", ou pedir "vídeo 3D", "animação 3D", "vídeo de bonequinho 3D", "historinha animada", "série animada", "novelinha de IA", "continua meu episódio", "instala tudo" ou "deu problema" no estúdio.
---

# Estúdio 3D do Hey

`<SKILL>` é a pasta deste arquivo. `<ESTUDIO>` é a pasta de trabalho da pessoa: `~/estudio-3d`. Nada da pessoa fica dentro de `<SKILL>`, porque a atualização troca essa pasta.

```
<ESTUDIO>/chave.env            chave da fal.ai (só a pessoa abre)
<ESTUDIO>/.venv/               Python do estúdio
<ESTUDIO>/serie.md             história, regras e decisões aprovadas
<ESTUDIO>/personagens/         NOME.png e NOME-ficha.png
<ESTUDIO>/cenarios/            cada lugar vazio
<ESTUDIO>/episodios/NOME/      roteiro.json, quadros, vozes, clipes, musica, efeitos, saida
```

`EP` nos guias é a pasta do episódio: `episodios/NOME`. Rodar os programas de dentro de `<ESTUDIO>`: `.venv/bin/python <SKILL>/programas/estudio.py` (Windows: `.venv/Scripts/python.exe`).

## Por onde começar
1. Não existe `<ESTUDIO>/.venv`, ou pediu "instala tudo": seguir `guias/instalar.md`.
2. Existe episódio pela metade: olhar as pastas, dizer em que etapa parou e continuar dali.
3. Episódio novo: pedir **o link ou o arquivo do vídeo que a pessoa quer adaptar** e seguir "O caminho principal". Já mandar junto as páginas de exemplo e 3 ideias de `guias/ideias.md`. Se nada servir, criar do zero.

## O caminho principal
A pessoa manda um vídeo que já deu certo. **Mantém o cenário e a cena. O personagem pode ser novo ou o do vídeo.**

1. Desmontar o vídeo com `programas/referencia.py`.
2. Perguntar: **"Quer criar personagens novos ou manter os do vídeo?"** Se já houver algum salvo em `personagens/`, oferecer também. Sugerir novos: o vídeo fica com a cara da pessoa e dá pra repetir nos próximos. Quer manter os do vídeo? Pode, quando são personagens comuns ("o menino", "o velhinho"): ver `guias/imagens.md`, item 0.
3. Montar o elenco junto com ela, um personagem pra cada papel do original. Dá pra misturar novos e do vídeo.
4. Refazer plano por plano: mesmo cenário, mesma ordem, mesma ação, mesmo enquadramento, mesma duração, mesma emoção e mesma virada.
5. Falas: vídeo gringo, traduzir pro português do Brasil, do jeito que se fala aqui. Vídeo já em português, reescrever com outras palavras: nunca copiar a fala igual. Se a pessoa quiser adaptar pro nicho dela, adaptar junto. O final leva a chamada dela.

Não inventar cena nova, não cortar cena e não "melhorar" a história sem ela pedir.

## As etapas
Ler o guia da etapa antes de executar. Só passar pra próxima com o ok da pessoa.

| # | Etapa | Guia | A pessoa aprova |
|---|---|---|---|
| 1 | Desmontar o vídeo | `guias/roteiro.md` | |
| 2 | Roteiro | `guias/roteiro.md` | o texto, plano por plano |
| 3 | Personagens | `guias/imagens.md` | a base, depois a ficha |
| 4 | Cenários | `guias/imagens.md` | os lugares |
| 5 | Storyboard | `guias/imagens.md` | todas as cenas |
| 6 | Vozes | `guias/vozes.md` | o áudio |
| 7 | 1 clipe de teste | `guias/animacao.md` | o custo, depois o clipe |
| 8 | Os outros clipes | `guias/animacao.md` | o custo do lote |
| 9 | Montagem | `guias/montagem.md` | o vídeo |
| 10 | Entrega | `guias/montagem.md` | |

Deu erro em qualquer ponto: `guias/problemas.md`.

## Regras que não mudam
1. **Dinheiro.** Antes de todo lote pago, dizer quantos clipes, quantos segundos e o valor em dólar, e esperar a pessoa dizer que pode. O valor aprovado vai no `--aprovado`. Um ok vale só pra aquele lote.
2. **Chave e senha.** Nunca pedir, ler, mostrar ou copiar. A pessoa cola no arquivo. Se ela colar na conversa, avisar pra apagar aquela chave no site e criar outra.
3. **Conta, assinatura e pagamento:** quem faz é a pessoa.
4. **Aprovado não se mexe.** Não refazer imagem, voz ou clipe aprovado sem perguntar.
5. **Olhar antes de mostrar.** Abrir cada imagem e cada folha de quadros em tamanho grande. Achou defeito, contar ou refazer, nunca mandar calado.
6. **Elenco.** Esta skill não traz personagem pronto. Personagem novo pede as referências da pessoa antes (`guias/imagens.md`).
7. **Tudo gerado de novo.** Nada do arquivo original entra no vídeo: nem imagem, nem voz, nem trecho. Nome, marca e texto na tela são da pessoa.
8. **Gente de verdade:** só com autorização, tanto o rosto quanto a voz. Nunca imitar famoso nem clonar voz de outra pessoa.
9. **Sem nome de estúdio ou filme** nos pedidos de imagem e vídeo. Descrever o visual.
10. Não prometer que vai viralizar nem quanto vai vender.
11. Anotar em `serie.md` cada decisão aprovada, na hora.

## Como falar
A pessoa quase sempre está começando. Levar pela mão:
- **Uma pergunta por mensagem**, sempre com a sua sugestão pronta, pra ela poder responder só "pode".
- Nunca perguntar algo que você consegue decidir ou descobrir sozinho.
- Não usar "storyboard", "plano", "prompt" ou "render" sem explicar. Falar "cena", "pedido", "vídeo pronto".
- Quando ela precisar fazer algo fora daqui (criar conta, colar chave), dizer onde clicar, um clique por linha, e esperar o "pronto".
- Mostrar em que ponto está: "Etapa 3 de 10: personagens".
- Resposta vaga ou "não sei": seguir com a sugestão e avisar que dá pra mudar depois.

Português do Brasil, simples, frases curtas. Um passo por vez. Sem código, caminho técnico ou log, a não ser que a pessoa peça. Nunca mandar a pessoa abrir o Terminal se você mesmo consegue rodar. No fim de cada etapa: mostrar o resultado, dizer a próxima e fazer uma pergunta só.
