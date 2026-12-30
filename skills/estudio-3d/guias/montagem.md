# Montagem e entrega

1. `montar.py EP info`: tempos e em que segundo cada frase encaixa na boca. Onde aparecer **CONFERIR A BOCA**, olhar o clipe e, se precisar, pôr `"voz_em": segundo` no plano (com pausa no meio da fala, um tempo por frase). Onde aparecer **CONFERIR A LEGENDA**, tirar uma `foto` nesse segundo; se estiver errada, corrigir os tempos em `vozes/prontas/ID.json`.
2. Efeitos e música, abaixo.
3. `montar.py EP foto FINAL 1.0 5.5 ...`: fotos com legenda. Conferir se não cobre rosto nem sai da área livre.
4. `montar.py EP tudo`: gera com e sem legenda pra cada final, em `saida/`. Leva alguns minutos, mais se o computador estiver cheio de coisa aberta: rodar em segundo plano e avisar.
5. `montar.py EP conferir`: ouve o vídeo pronto e compara com o roteiro. Abaixo de 90%, descobrir o motivo.
6. Assistir por folha de quadros, do começo ao fim, antes de mandar.

## Ritmo
Refazendo um vídeo, o original manda: com `dura` em cada plano, a montagem já segue a duração dele. O `info` avisa onde ficou diferente; quando é a fala que precisa de mais tempo, tudo bem. Música do mesmo clima, entrando no mesmo ponto.

Corte seco no fim da frase, sem sobra de reação. Aproximação lenta em quase todo plano (`zoom` de 1.0 até 1.12 a 1.3). A câmera fica em quem fala.

## Som
- **Efeitos:** toda cena leva pelo menos um: ambiente, passo, objeto, impacto, brilho. Sempre abaixo da voz (`volume_db` entre -6 e -16). Criar na ElevenLabs ou usar banco com licença.
- **Música:** começa junto com o vídeo e cresce até a virada da história. Ajustar `inicio` pra parte forte cair no clímax. `volume_db` perto de -16; se atrapalhar a fala, abaixar.
- Música conhecida pode ser silenciada pela rede e barrada em anúncio. Usar faixa com licença, ou pôr a música da biblioteca do app na hora de postar. Anotar a origem em `serie.md`.
- O volume final sai em -14 LUFS, sozinho.

## Entrega
Dizer onde estão os vídeos e a duração. Oferecer a legenda do post: primeira linha com a chamada ou a frase mais forte, texto curto depois. Lembrar de marcar como conteúdo de IA se a rede pedir. Anúncio: sem promessa de ganho que não dê pra provar.

Anotar em `serie.md` o que foi aprovado e o que a pessoa pediu pra mudar, pra valer no próximo.
