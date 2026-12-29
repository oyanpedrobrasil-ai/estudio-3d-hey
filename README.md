# Estúdio 3D do Hey

Skill do Claude Code que cria vídeos verticais em animação 3D, do roteiro ao arquivo pronto pra postar. Feita por Yan Pedro ([@heyinvestidor](https://www.instagram.com/heyinvestidor/)) pros alunos.

Você manda um vídeo que já deu certo e escolhe: criar personagens novos ou manter os do vídeo. O Claude refaz cena por cena: monta os cenários, grava as vozes, anima e monta com efeito, música e legenda. Você aprova cada etapa.

## Do que você precisa

| Pra quê | Ferramenta | Custo |
|---|---|---|
| Comandar tudo | Claude Code, na aba **Code** do app do Claude | plano pago do Claude |
| Imagens | ChatGPT Plus com o Codex (automático) ou ChatGPT normal (o Claude escreve o pedido e você cola) | plano do ChatGPT |
| Vozes | [ElevenLabs](https://elevenlabs.io), plano Starter. Alternativa: [Fish Audio](https://fish.audio) | US$ 6 por mês no Starter |
| Animação | [fal.ai](https://fal.ai), modelo Happy Wan | por segundo de clipe |
| Montagem | programa que já vem aqui | grátis |

Um vídeo de 1 minuto costuma usar de 80 a 125 segundos de clipe. Em 720p, a fal.ai cobra US$ 0,10 por segundo (US$ 0,05 até 13/01/2027), então dá uns **US$ 8 a 13** no preço cheio, sem contar cena refeita. Os preços mudam: confira no site antes. O Claude sempre diz o valor e espera o seu ok antes de gastar.

## Instalar (uma vez só)

Abra o app do Claude, entre na aba **Code**, escolha uma pasta e cole:

```
Instala a skill deste link pra mim: https://github.com/oyanpedrobrasil-ai/estudio-3d-hey
Copia a pasta skills/estudio-3d pra pasta de skills do meu usuário (.claude/skills/estudio-3d) e me avisa quando terminar.
```

Depois abra uma **conversa nova** e escreva:

```
/estudio-3d instala tudo
```

O Claude instala os programas e liga as contas com você, uma por vez.

<details><summary>Prefere instalar como plugin?</summary>

Dentro do Claude Code, um comando de cada vez:

```
/plugin marketplace add oyanpedrobrasil-ai/estudio-3d-hey
/plugin install estudio-3d@estudio-3d-hey
```

Escolha só um dos dois jeitos.
</details>

## Usar

O melhor caminho é adaptar um vídeo que já deu certo:

```
/estudio-3d quero refazer esse vídeo com os meus personagens (anexe o arquivo do vídeo)
```

Também dá pra começar do zero:

```
/estudio-3d quero criar um vídeo sobre [tema]
```

**Vai criar personagens novos?** Tenha em mãos uma referência de cada um: uma foto sua, um desenho, o mascote da sua marca ou uma boa descrição.

Tudo fica na pasta `estudio-3d`, dentro da sua pasta de usuário. Os vídeos prontos saem em `episodios/NOME/saida/`, com e sem legenda.

## Regras da casa

- **Sua chave é só sua.** Nunca cole chave ou senha na conversa. O Claude abre o arquivo certo e você cola lá.
- **O vídeo original tem dono.** Nada do arquivo dele entra no seu: imagem e voz são geradas de novo. Personagem famoso, mascote de marca e rosto de gente real ficam de fora. Ponha o seu nicho e as suas palavras nas falas.
- **Música com licença.** Principalmente em anúncio.
- **Conteúdo de IA:** marque quando a rede social pedir.

## Atualizar

```
Atualiza a minha skill estudio-3d com a versão nova deste link: https://github.com/oyanpedrobrasil-ai/estudio-3d-hey
Não mexe na minha pasta estudio-3d, onde ficam os meus vídeos.
```

## Deu problema?

Escreva pro Claude: `/estudio-3d deu problema` e conte o que aconteceu. Ele tem um guia só pra isso.
