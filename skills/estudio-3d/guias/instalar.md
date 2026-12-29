# Instalar e ligar as contas

Explicar cada passo em uma frase. "Instala tudo" já vale como ok pro que fica dentro de `<ESTUDIO>` (Python e bibliotecas). Programa novo no computador (uv, Codex): dizer o nome e esperar o ok. Só sites oficiais. Nunca desligar nem pedir pra desligar a proteção do computador.

## Programas
1. Criar `<ESTUDIO>` com `personagens/`, `cenarios/`, `episodios/` e um `serie.md` com título.
2. **uv**, que cuida do Python. Testar `uv --version`. Se faltar:
   - Mac: `curl -LsSf https://astral.sh/uv/install.sh | sh`
   - Windows: `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`
   - Se não for achado logo depois, usar `~/.local/bin/uv` (Windows: `%USERPROFILE%\.local\bin\uv.exe`).
3. Dentro de `<ESTUDIO>`: `uv venv --python 3.12 .venv` e `uv pip install --python .venv -r <SKILL>/programas/requisitos.txt`. Baixa algumas centenas de MB.
4. Conferir com `estudio.py checar`.

## Contas (uma por vez, só passar pra próxima quando a anterior funcionar)
**ChatGPT (imagens).** Perguntar se ela tem o Codex. Se não tiver e não quiser instalar, tudo bem: usa o ChatGPT normal e você manda os pedidos prontos pra copiar (`guias/imagens.md`). Com o Codex sai automático. Testar `codex login status`. Se faltar, instalar pelo jeito oficial da OpenAI (https://developers.openai.com/codex) e rodar `codex login`: abre o navegador e a pessoa entra na conta dela.

**ElevenLabs (vozes).** A pessoa cria a conta e assina o Starter, o plano mais barato com licença comercial. Se preferir a Fish Audio, ver `guias/vozes.md`. Pra ligar no Claude: configurações do app, Conectores, ElevenLabs, Conectar. Sem o conector também dá: ela grava no site, baixa o MP3 e você põe no lugar.

**fal.ai (animação).**
1. A pessoa cria a conta em fal.ai e coloca crédito (US$ 10 dá pra começar). O cadastro e o pagamento são com ela.
2. Em Dashboard > API Keys, ela cria uma chave com escopo **API**.
3. Você cria `<ESTUDIO>/chave.env` com a linha `FAL_KEY=` (se o arquivo não existir ainda) e abre no bloco de notas: Mac `open -e`, Windows `notepad`.
4. Ela cola a chave depois do `=`, salva e avisa. Não abrir nem ler o arquivo.
5. `estudio.py checar` diz só se encontrou.

No fim, dizer o que ficou funcionando e o que não ficou, e perguntar se ela quer criar o primeiro vídeo.
