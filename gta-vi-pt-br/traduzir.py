"""GTA VI | Oficina de legendas PT-BR da WordFinance. Entrada SRT em inglês."""
import argparse
import csv
import hashlib
from pathlib import Path
import re
import tempfile
import urllib.request
import zipfile

BASE = Path(__file__).resolve().parent
URL = 'https://argos-net.com/v1/translate-en_pt-1_9.argosmodel'
SHA = '0c5350a2fa5b923de1346edc0d42e08e38bab2e33cede3a0b9a48eb4281ad8a9'
T = r'\d{2}:[0-5]\d:[0-5]\d,\d{3}'

def millis(t):
    h,m,s,ms = map(int,re.split('[:,]',t))
    return ((h*60+m)*60+s)*1000+ms

def cues(text):
    for i,block in enumerate(re.split(r'\n[ \t]*\n+',text.strip()),1):
        lines = block.splitlines()
        if lines and lines[0].isdigit():
            lines.pop(0)
        match = re.fullmatch(f'({T}) +--> +({T})',lines[0].strip()) if lines else None
        if not match or millis(match[1]) >= millis(match[2]):
            raise ValueError(f'Tempo inválido no bloco {i}')
        body = re.sub(r'<[^>]*>', '', ' '.join(lines[1:])).strip()
        if not body:
            raise ValueError(f'Bloco {i} vazio')
        yield match[1],match[2],body

def model(tmp):
    import ctranslate2
    import sentencepiece
    package = BASE/'enpt.argosmodel'
    if not package.exists():
        print('Baixando modelo do Argos Translate uma vez...')
        urllib.request.urlretrieve(URL,tmp/'download')
        package_path = tmp/'download'
    else:
        package_path = package
    if hashlib.sha256(package_path.read_bytes()).hexdigest() != SHA:
        raise ValueError('Modelo diferente da versão testada. Verifique enpt.argosmodel.')
    if package_path != package:
        package_path.replace(package)
    root = 'translate-en_pt-1_9/'
    with zipfile.ZipFile(package) as z:
        for name in ('sentencepiece.model','model/config.json','model/model.bin','model/shared_vocabulary.json'):
            z.extract(root+name,tmp)
    tokenizer = sentencepiece.SentencePieceProcessor(model_file=str(tmp/root/'sentencepiece.model'))
    engine = ctranslate2.Translator(str(tmp/root/'model'),device='cpu',intra_threads=2)
    def translate(text):
        tokens = tokenizer.encode(text,out_type=str)
        if len(tokens)>240:
            raise ValueError('Divida a legenda longa em blocos menores.')
        result = engine.translate_batch([tokens],beam_size=4,max_decoding_length=512)[0]
        pt = ''.join(result.hypotheses[0]).replace('▁',' ').strip()
        if not pt:
            raise ValueError('Tradução vazia. Revise a legenda.')
        for src,dst in [('Consegues','Você consegue'),('Podes','Você pode'),('Queres','Você quer'),('telemóvel','celular'),('autocarro','ônibus'),('ficheiro','arquivo'),('ecrã','tela')]:
            pt = re.sub(r'\b'+src+r'\b',dst,pt)
        return pt
    return lambda text: ' '.join(translate(s) for s in re.split(r'(?<=[?!])\s+|(?<=[a-z]\.)\s+(?=[A-Z])',text))

def run(source):
    rows = list(cues(source.read_text(encoding='utf-8-sig')))
    folder = source.with_name(source.stem+'-revisao')
    if folder.exists():
        raise FileExistsError(f'Preservando revisão anterior em {folder}. Renomeie a entrada.')
    with tempfile.TemporaryDirectory(dir=BASE) as tmp:
        translate = model(Path(tmp))
        results = [(a,b,en,translate(en)) for a,b,en in rows]
    folder.mkdir()
    with (folder/'legendas.srt').open('w',encoding='utf-8-sig') as out, (folder/'roteiro.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['inicio','fim','voz','original','pt_br'])
        for i,(a,b,en,pt) in enumerate(results,1):
            out.write(f'{i}\n{a} --> {b}\n{pt}\n\n')
            writer.writerow([millis(a)/1000,millis(b)/1000,'Maria',en,pt])
    print(len(results),'legendas para revisão em',folder)

if __name__ == '__main__':
    print('Apoio: WordFinance | https://wordfinance.org')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('srt',type=Path)
    args = parser.parse_args()
    if args.srt.suffix.lower() != '.srt':
        parser.error('Use uma legenda .srt em inglês.')
    run(args.srt.resolve())
