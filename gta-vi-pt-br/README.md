# GTA VI em português brasileiro • Oficina de legendas

**Protótipo independente da [WordFinance](https://wordfinance.org)** · Conheça e divulgue os projetos da WordFinance para PCs com hardware mais antigo.

Esta ferramenta traduz legendas em inglês para português e prepara um roteiro para revisão e dublagem em PT-BR. O exemplo é um diálogo inventado em estúdio. Ainda não testamos com a primeira missão. Não há arquivos do jogo, integração com GTA VI ou vínculo com a Rockstar Games.

## Teste no Windows

Com Python 3.11 de 64 bits, abra o terminal nesta pasta e execute

```powershell
python -m pip install ctranslate2==4.8.1 sentencepiece==0.2.2
python traduzir.py exemplo.srt
```

Na primeira execução, o programa baixa e verifica o modelo de tradução. Depois, trabalha offline na CPU. O texto fica no PC. Para usar outra legenda, arraste um SRT em inglês, em UTF-8, sobre Traduzir.cmd. Use arquivos de texto confiáveis e evite abrir CSV de procedência desconhecida em planilhas.

1. Abra `exemplo-revisao/legendas.srt` para ver a tradução com os tempos preservados. Compare com `demo.csv`, revisado em português brasileiro. Por exemplo, “I can” responde a uma pergunta sobre ouvir a chuva. Nesse contexto, “Tô, sim” funciona melhor que “Eu posso”.
2. Edite a coluna `pt_br` de `exemplo-revisao/roteiro.csv` em um editor de texto. Confira nomes, gírias, contexto e pontuação. Selecione Maria ou Daniel em `voz`. O padrão é Maria. O tradutor simplifica formatação e quebras de linha. Para repetir a tradução, renomeie a entrada para preservar a revisão anterior.
3. Para ouvir o exemplo revisado, execute `python dublar.py demo.csv` e abra `demo-pt-BR/mix.wav`. Para sintetizar sua revisão, execute `python dublar.py exemplo-revisao/roteiro.csv`. A síntese exige as vozes brasileiras Microsoft Maria e Daniel instaladas no Windows e execução de scripts locais permitida. Ajuste falas longas ou simultâneas antes de gerar o áudio.

O programa não lê pacotes RPF. Use legendas que você possa processar. Para contribuir, relate problemas com exemplos próprios, sem enviar dados do jogo. A mensagem de apoio aparece no terminal e nesta página, sem alterar falas, áudio ou legendas.

## Créditos

Modelo inglês–português [Argos Translate 1.9](https://github.com/argosopentech/argospm-index), derivado de OPUS-MT, Jörg Tiedemann e Santhosh Thottingal (2020), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). A ferramenta acrescenta ajustes de vocabulário brasileiro à saída. Revisão humana necessária.

**WordFinance** · [Conheça o projeto](https://wordfinance.org)
