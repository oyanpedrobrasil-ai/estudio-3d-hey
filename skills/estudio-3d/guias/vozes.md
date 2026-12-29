# Vozes

A voz vem **antes** da animação, porque a boca segue ela.

**Onde gravar**
- **ElevenLabs** é o caminho principal. O plano Starter (US$ 6 por mês em dezembro de 2026) já serve pra começar e tem licença comercial; o grátis não tem.
- **Fish Audio** (fish.audio) é a alternativa. O grátis serve pra testar e pra uso pessoal. Pra vender ou anunciar, precisa do plano pago. A pessoa grava no site, baixa o MP3 e te manda. Lá tem muita voz copiada de gente famosa: não usar.

Conferir o preço no site antes de dizer, porque muda. O resto do processo é igual nos dois.

**Não gravar o roteiro todo antes de a pessoa escolher a voz de cada personagem.** Voz reprovada depois joga tudo fora.

1. **Entender cada personagem.** Em uma linha pra cada: idade, corpo, jeito e o que sente na história. A idade da voz pode ser diferente da do rosto: em personagem sábio ou poderoso, sugerir voz mais madura.
2. **Separar 3 opções por personagem**, da biblioteca do site: português do Brasil (conferir o sotaque de cada resultado, a busca mistura idiomas) e qualidade de estúdio (na ElevenLabs, filtro `high_quality`). A pessoa pode usar a própria voz. Não clonar voz de ninguém sem autorização.
3. **Teste curto.** Gravar só a fala mais importante daquele personagem nas 3 opções, sem marcação de emoção. Mandar um personagem por vez, com "opção 1, 2, 3" e a sua sugestão. Quem decide é o ouvido da pessoa: não gostou, perguntar o que faltou (mais velha, mais calma, mais firme) e trazer outras. Anotar a escolhida em `serie.md`.
4. **Só então gravar as falas do roteiro.** Começar com a voz limpa, igual ao teste. Emoção entre colchetes, em inglês (`[excited]`, `[surprised]`), só na cena que pede. Evitar sussurro e voz de locutor. Fazer 2 tomadas e ficar com a melhor. Duração muito maior que o normal quer dizer que a frase saiu repetida: regravar.
5. Palavra em inglês ou sigla saindo errada: escrever como se fala só no texto da gravação. No `roteiro.json` fica o certo, por causa da legenda.
6. Salvar como `vozes/ID.mp3` e rodar `estudio.py vozes EP`. Ele tira o silêncio das pontas, iguala o volume e diz se cabe. Não coube: aumentar `segundos` ou encurtar a fala, nunca acelerar a voz. Narração segue igual, com o mesmo nome de arquivo.
7. Pausa sobrando no meio da frase estraga o ritmo: regravar.
8. Transcrever cada áudio e comparar com o texto antes de mostrar. Atenção na chamada final: "Comenta amém" pode sair grudado. Escrever `Comenta: "AMÉM"` na gravação resolve.
9. Juntar as falas na ordem, num áudio só, e mandar pra pessoa ouvir como diálogo. Esperar o ok.

Trocou uma voz depois de animar? O clipe dela precisa ser refeito, e isso custa. Avisar.
