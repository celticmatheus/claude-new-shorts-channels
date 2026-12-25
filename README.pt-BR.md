# Ache canais novos e virais de Shorts com o Claude

**[Read in English](README.md)**

Skill grátis para o Claude Code que acha **canais criados nos últimos meses com Shorts que já têm muitas views**.
Você diz o nicho e recebe a lista com os links.

- API oficial do YouTube, com a sua própria chave grátis
- Só dados públicos, do jeito que o YouTube devolve
- Um arquivo Python, sem nada para instalar
- Cada rodada esconde os canais que você já viu

> **Achou um canal que você gostou? O próximo passo é criar o seu.** É isso que a gente faz na
> [Criadores IA](https://matheusceltic.com/criadoresia/?utm_source=github&utm_medium=readme&utm_campaign=new-shorts-channels),
> com skills prontas, aulas e um grupo de criadores.

## O que você recebe
Uma tabela, salva em `.md` e `.json`, com uma linha por canal:

| Coluna | Para que serve |
|---|---|
| Created (criado em) | mostra se o canal é novo mesmo |
| Subscribers, Total views, Videos | o tamanho dele hoje |
| Top Short found | o vídeo que colocou o canal na lista |
| Latest Shorts | as views dos 5 Shorts mais novos, para separar canal constante de um acerto só |

## 1. Instalar
Você precisa do [Claude Code](https://claude.com/claude-code) e do Python 3.9 ou mais novo.

**Windows (PowerShell)**
```powershell
git clone https://github.com/celticmatheus/claude-new-shorts-channels "$HOME\.claude\skills\new-shorts-channels"
```
**Mac ou Linux**
```bash
git clone https://github.com/celticmatheus/claude-new-shorts-channels ~/.claude/skills/new-shorts-channels
```
Não tem git? Clique em **Code → Download ZIP** e descompacte nessa mesma pasta, com o `SKILL.md` direto dentro dela.

## 2. Criar a sua chave grátis
1. Abra o [Google Cloud Console](https://console.cloud.google.com/) e entre com a sua conta Google.
2. No menu de projetos, no topo, clique em **Novo projeto**, dê qualquer nome e crie.
3. Com esse projeto selecionado, abra a [YouTube Data API v3](https://console.cloud.google.com/apis/library/youtube.googleapis.com) e clique em **Ativar**.
4. Abra [Credenciais](https://console.cloud.google.com/apis/credentials) e clique em **Criar credenciais → Chave de API**. Copie a chave.
5. Nas configurações da chave, em **Restrições de API**, deixe só a **YouTube Data API v3** e salve.
6. Guarde a chave num arquivo de texto no seu computador. O comando abre o arquivo; cole a chave na primeira linha e salve:

**Windows (PowerShell)**
```powershell
notepad "$HOME\.claude\youtube_api_key.txt"
```
**Mac ou Linux**
```bash
nano ~/.claude/youtube_api_key.txt
```

**A chave é só sua.** Não cole no chat, não mostre em vídeo e não suba no GitHub. Se vazar, apague na página de
Credenciais e crie outra.

## 3. Usar
Abra o Claude Code em qualquer pasta e peça:

> Ache canais novos de Shorts sobre histórias com IA

Ou rode você mesmo, dentro da pasta da skill:
```bash
python tools/find_new_shorts_channels.py --check
python tools/find_new_shorts_channels.py -q "ai story" -q "ai animation" --max-channel-age 60
```
Por padrão, ela procura canais em inglês. Para o Brasil, peça "em português" ou use `--lang pt --region BR`.
Todas as opções aparecem com `--help`.

## Bom saber
- O YouTube dá 100 buscas grátis por dia para cada projeto. Cada termo usa 2, então uma rodada com 4 termos usa 8.
- A API não diz se um vídeo é Short. A skill considera Short o vídeo de até 3 minutos, então pode entrar algum vídeo
  curto na horizontal.
- A busca do YouTube não devolve todos os vídeos. Se um canal não apareceu, não quer dizer que ele não está crescendo.
- Os relatórios são apagados depois de 30 dias, na próxima rodada na mesma pasta.
- Use a lista para estudar formatos, não para copiar ou repostar vídeo dos outros.

Esta ferramenta usa os Serviços de API do YouTube. Ao usar, você concorda com os [Termos de Serviço do YouTube](https://www.youtube.com/t/terms);
veja também a [Política de Privacidade do Google](https://policies.google.com/privacy). Ela roda no seu computador e só
envia pedidos para a API do YouTube. Sem ligação com YouTube, Google ou Anthropic, nem aprovação deles.

## Licença
MIT, veja [LICENSE](LICENSE).

## Sobre a Criadores IA
Esta skill faz parte da **Criadores IA**, a comunidade de Matheus Celtic que ensina a fazer vídeos com IA e a crescer canais no YouTube, com skills prontas, aulas e um grupo de criadores. Saiba mais: https://matheusceltic.com/criadoresia/
