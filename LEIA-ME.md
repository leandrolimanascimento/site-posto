# Site do Posto do Pescador — www.postodopescador.com.br

Página única hospedada no GitHub Pages (grátis), ramo `main`, raiz do repositório.
Domínio no Registro.br: CNAME `www` + 4 registros A na raiz. Nunca mexer em MX/TXT (e-mail Google Workspace).

## O que muda sozinho (no navegador do visitante)
- **Aberto agora / Fechado** por unidade, pelo horário de Brasília (`app.js`).
- **Faixa Piracema/temporada** com contagem até 01/03 (`app.js`).
- **Novidades**: `novidades.json`; cada item aparece na data/hora do post e some depois de `ate`.
- **Foto do topo**: sorteada a cada abertura, sem repetir a anterior; usa as fotos "todas" + as da
  estação (seca = maio a outubro, cheia = novembro a abril). Lista `FOTOS` no `index.html`.

## Regras de conteúdo
- Sem CNPJ no site.
- Foto do topo: só autorizada do banco de parceiros, crédito "Foto: @perfil", sem texto,
  marca de terceiros ou cena de pesca.
- Nada vai ao ar sem o OK do Leandro (exceção: novidades de posts já aprovados, publicadas pelo robô das pautas).

## Ferramentas (não são publicadas no site; ver `_config.yml`)
| Comando | Faz |
|---|---|
| `python -I ferramentas/validar.py` | Confere novidades, fotos do topo e CNAME; mostra só os problemas |
| `python -I ferramentas/foto_topo.py listar` | Fotos do topo por estação |
| `python -I ferramentas/foto_topo.py incluir FOTO.jpg --perfil X --estacao todas\|seca\|cheia` | Reduz, numera e põe no sorteio |
| `python -I ferramentas/foto_topo.py remover t05` | Tira do sorteio e apaga o arquivo |

Todos aceitam `--simular` (exceto listar). Novidades entram pelo robô das pautas:
`projeto-claude/marketing/scripts/atualizar_site_novidades.py`.

## Publicar
`python -I ferramentas/validar.py`, depois `git add -A`, `git commit` e `git push`.
O GitHub publica em ~1 min. Se a publicação falhar (erro 500 do GitHub), rodar de novo:
`gh run rerun --failed` ou um commit vazio.

## Conferência automática (`.github/workflows/conferir.yml`)
- A cada push: roda `validar.py`.
- Todo dia 07:30: site no ar, redirecionamentos, novidades e validade do certificado HTTPS.
- Falhou → o GitHub manda e-mail ao dono do repositório. Ver com `gh run list`.
