# Tabela do Brasileirão 2027

Site: https://vcanedo88.github.io/brasileirao-2027/

Os 380 jogos da Série A de 2027 em oito abas: Rodadas, Por clube, Tabela planejada, Classificação planejada, Grade completa, Clássicos, Sequências e viagens, Datas em conflito. A aba Classificação aparece sozinha quando entrar o primeiro placar.

Links diretos: `#rodada-5`, `#clube-flamengo`, `#planejada-vasco`, `#classplan`, `#grade`, `#classicos`, `#sequencias`, `#alertas`.

## Como atualizar

1. Edite `dados/jogos.csv`. Colunas para preencher: `data` (AAAA-MM-DD), `hora`, `estadio`, `cidade`, `tv`, `gols_mandante`, `gols_visitante`, `xg_mandante`, `xg_visitante` (xG do FotMob). Vazio quer dizer "ainda não divulgado".
2. Rode `python3 scripts/gerar.py`. Ele confere se as 38 rodadas fecham e gera `dados.js`.
3. Faça commit e push.

## Arquivos

- `dados/jogos.csv`: os jogos, da tabela básica da CBF emitida em 19/12/2026. O jogo 330 está na 33ª rodada (o documento traz "34", mas ele fecha o bloco da 33ª).
- `dados/rodadas.csv`: data-base e datas possíveis de cada rodada.
- `dados/clubes.json`: cidade, copa continental e força de cada clube (modelo do canal, fim de 2026).
- `dados/clubes.json` também guarda o `objetivo` de cada clube na planejada: `tit`, `lib`, `sul` ou `per`. Para mudar, troque ali e rode o script.
- `dados/objetivos.json`: pontos e campanha (V, E, D) de cada objetivo.
- `dados/calendario.json`: outras competições, do calendário da CBF para 2027 (versão de 09/10/2026).
- `dados/alertas.json`: textos e jogos da aba Datas em conflito.

Por @vcanedo.
