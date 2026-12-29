# Deu problema

| O que aconteceu | O que fazer |
|---|---|
| "Falta colar a chave" | Abrir `chave.env` pra pessoa conferir se colou depois de `FAL_KEY=` e salvou. Não ler o arquivo |
| Erro 401 ou 403 na fal.ai | Chave errada ou com escopo diferente de API. A pessoa cria outra |
| Aviso de saldo na fal.ai | Ela coloca crédito no site. Os clipes já enviados não se perdem |
| Clipe não baixou | `estudio.py baixar EP ID`. Não mandar de novo, cada envio cobra |
| O link do vídeo não baixou | Pedir o arquivo: salvo no celular ou gravação de tela |
| Cenas grudadas ou cortadas no lugar errado | Ver as folhas `referencia/tempo-N.jpg` e rodar `referencia.py` com `--cortes` |
| "Quem fala não está na cena" | Voz de fora: trocar `fala` por `narracao` no plano |
| Boca não bate | Ver em `info` o segundo da voz e ajustar `voz_em`. Se a boca nem se mexe, refazer o clipe com o custo aprovado |
| Rosto muda de cena pra cena | Faltou anexar a ficha, ou a descrição em `personagens` está vaga |
| Mão ou objeto estranho | Cortar com `trecho`, `zoom` e `foco`. Não deu, simplificar a ação e refazer |
| Legenda com tempo errado | Apagar só o `.json` daquele plano em `vozes/prontas/` e montar de novo |
| Codex não gera imagem | `codex login status`. Pode ser o limite do plano: esperar ou usar o chatgpt.com |
| Windows ou Mac bloqueou um programa | Não desligar a proteção. Dizer o nome do arquivo barrado e parar ali |
| Aviso "objc: Class AVF... is implemented in both" no Mac | Pode ignorar, não atrapalhou nos testes. Não mostrar pra pessoa |
| Primeira montagem demora | Está baixando o modelo que entende a fala. Só acontece uma vez |

Antes de tentar de novo algo pago, descobrir por que falhou e contar pra pessoa.
