# WordFinance Polaris AMD 1.0

Em 14/12/2026, o jogador conseguiu andar na cela em GTA VI e se aproximar de uma companheira até aparecer o comando de interação. O texto ficou difícil de ler e houve travamentos. A conclusão da interação e da primeira missão continua sem confirmação.

## Desempenho observado

Windows 10, Xeon E5-2666 v3, 16 GB de RAM, duas RX 570 de 4 GB e driver 31.0.21924.61. O perfil pediu renderização em 640 × 360, saída em 1280 × 720, janela limitada a 640 × 360 e fila curta. A segunda placa foi configurada para interpolação 2×. A primeira renderiza a cena.

| Trecho da sessão | Amostras | FPS de base, mediana | FPS exibidos, mediana |
|---|---:|---:|---:|
| 1 · limiar de interpolação em 12 FPS | 4 | 5,25 | 5,5 |
| 2 · limiar em zero | 4 | 5,30 | 10,5 |
| 3 · trecho final | 35 | 3,40 | 7,0 |

[Dados sem identificação](medicoes.csv) extraídos do título da janela, uma linha por leitura da placa principal. Cada coluna é calculada separadamente. As cenas variaram e os trechos iniciais são curtos. Não é possível atribuir o ganho à segunda placa isoladamente. A interpolação pode introduzir artefatos e a resposta aos comandos continua limitada pelos quadros de base. A sessão terminou com código 0. Houve quedas anteriores com 0x887A0006 e a estabilidade segue em teste.

## Como usar

1. Extraia o ZIP em uma pasta permanente. O pacote traz apenas o inicializador, o perfil, o código, a licença e as medições. É preciso ter o jogo completo e o [Old Wolf 0.3.2](https://github.com/bymsec/victory-rx580/tree/v0.3.2) em instalações próprias e confiáveis.
2. No Windows x64 com .NET Framework 4.x, abra WordFinance.exe ou compile o código com build.cmd. O executável é distribuído sem assinatura digital. Confira a origem e a soma SHA-256 antes de abrir.
3. Escolha victory.exe e game_scarlett_master.exe. Deixe a opção de duas placas desligada para usar o adaptador padrão. O modo duplo foi preparado para duas RX 570.
4. Clique em **Criar atalho na área de trabalho** e em **Iniciar**. As escolhas ficam salvas em %LOCALAPPDATA%\WordFinance\Polaris\perfil.txt. O atalho reabre o painel. A janela maior é uma opção nova para leitura, ainda sem medição em jogo. A escala interna permanece em 50%.
5. No mapeamento do teste, A corresponde a Enter ou Shift, B a Backspace ou R, X a Espaço, Y a F, LB a Tab e RB a Q. Seu bindings.ini pode ser diferente.

## Verificação e créditos

O parâmetro `--check "caminho completo de victory.exe" "caminho completo de game_scarlett_master.exe"` valida os quatro perfis sem iniciar uma partida. Código 0 indica sucesso. Verifica a presença de alguns arquivos e o SHA-256 de victory.exe (`8c4bbe6f272c128a4612dcd96f8ad7404d27091ff6501dc262a66ee906ed3692`). A verificação não autentica o jogo, as bibliotecas ou o conjunto completo de dados.

Os quatro identificadores de efeitos vêm do [perfil de bymsec](https://github.com/bymsec/victory-rx580/blob/v0.3.2/rx580/skip/skip_killfx.txt). Omitir efeitos pode alterar a imagem. Projeto independente da WordFinance, sem afiliação com Rockstar Games ou AMD.
