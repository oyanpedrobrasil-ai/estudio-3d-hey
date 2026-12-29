# Personagens, cenários e storyboard

## Dois jeitos de gerar
**Automático, com o Codex** (`codex login status` diz que está ligado): `programas/imagem.py`, com o pedido em inglês salvo em `.txt`. Cada imagem leva de 1 a 3 minutos: rodar em segundo plano, até 3 por vez. O plano da pessoa tem limite: se acabar, avisar e esperar, ou passar pro jeito manual.

**Manual, no ChatGPT normal** (sem Codex): você escreve tudo e a pessoa só copia e cola. Vale pra personagem, ficha, cenário e cena. Pra cada imagem, mandar:
1. O nome da imagem ("Cena 03").
2. Quais arquivos anexar no ChatGPT, com a pasta já aberta pra ela.
3. O pedido completo num bloco de código, pronto pra copiar, com o formato (`vertical 9:16` ou `horizontal 16:9`) e o visual fixo dentro.
4. "Baixa e me manda aqui, ou salva na pasta que eu abri." Você renomeia e põe no lugar.

Mandar de 3 a 5 por vez, conferir com o pente-fino e, se tiver defeito, devolver o pedido de correção pronto. Fazer tudo na mesma conversa do ChatGPT ajuda a manter o rosto.


**Visual fixo em todo pedido:** `polished 3D animated feature film look, big expressive eyes, stylized cartoon proportions, soft skin shading, cinematic lighting, shallow depth of field, no text, no logo`. Mudou o visual, mudar em tudo e anotar em `serie.md`.

## 0. As referências da pessoa
Antes de criar qualquer personagem, resolver um papel por vez, começando pelo principal ("Quem vai ser o menino?"):
- Quem entra em cada papel da história (refazendo um vídeo, um pra cada personagem do original).
- Uma referência de cada: foto dela mesma, foto de alguém que autorizou, desenho, mascote da marca ou uma descrição (idade, corpo, cabelo, roupa, jeito).
- Como cada um se chama.

Foto vira personagem 3D com os traços da pessoa, não um retrato realista.

**Manter os personagens do vídeo:** usar as fotos de `referencia/` onde cada um aparece melhor e gerar a base e a ficha de novo, no visual do estúdio, com nome novo. Não dá pra manter, e aí criar outro no lugar:
- personagem famoso (filme, desenho, jogo) ou mascote de marca;
- personagem fixo de um criador, que é a cara do perfil dele;
- rosto de pessoa real sem autorização.

Sem referência, propor 2 opções de cada e deixar ela escolher.

Personagem aprovado fica em `<ESTUDIO>/personagens/` e vale pros próximos episódios.

## 1. Personagem base
Corpo inteiro, de frente, em pé, braços soltos, fundo cinza claro liso. Dar a cada um uma silhueta própria: altura, corpo, cabelo e uma cor de roupa só dele. Esperar o ok.

## 2. Ficha completa
Só depois da base aprovada, com ela como referência. Uma imagem deitada (16:9): em cima, o mesmo personagem de frente, 3/4, perfil e costas; embaixo, 4 expressões que a história usa e os objetos dele. É a ficha que segura o mesmo rosto nas cenas.

## 3. Cenários
Refazendo um vídeo, o cenário é o mesmo do original: mesmo tipo de lugar, disposição, luz e cores, gerado de novo a partir da foto do plano, sem as pessoas e sem marca ou texto. Se a pessoa pedir, trocar por um lugar do nicho dela.

Cada lugar vazio, vertical, com espaço no centro pros personagens. Mesma luz e mesma paleta. Lugar de dia e de noite são duas imagens.

## 4. Storyboard
**Refazendo um vídeo:** anexar também a foto do plano original (`referencia/NN.jpg`) e escrever no pedido: `Use the last reference only for composition: camera angle, framing, poses, position of each person and of the objects. Replace every character with the ones from the character sheets. Do not copy text or logos.` Depois comparar as duas lado a lado: mesma cena, com o elenco que a pessoa aprovou.

Uma imagem por plano em `quadros/ID.png`, vertical 9:16. Anexar a ficha de cada personagem da cena e o cenário. No pedido: quem está, onde, o que cada mão faz, pra onde olha, enquadramento. A imagem é o **primeiro instante** da ação, não o fim. Quem fala precisa estar com a boca visível.

Deixar rosto e mãos longe dos 250 px de cima e dos 450 de baixo (em 1080x1920), onde o Instagram cobre.

## Pente-fino, imagem por imagem
- Cada mão com 5 dedos, ligada ao braço certo. Contar os braços.
- Mesmo rosto, cabelo, idade, roupa e acessórios da ficha.
- Olhando pro lugar certo. Sem gente a mais.
- Objeto na mão certa e do mesmo tamanho do plano anterior.
- Contato entre personagens natural e sem leitura estranha: ver a imagem pequena, como quem passa o dedo no celular.
- Sem letra, logo ou marca inventada.

Com defeito: guardar a ruim com outro nome e refazer pedindo só a correção. Juntar tudo com `estudio.py folha EP quadros` e mandar pra pessoa aprovar de uma vez.
