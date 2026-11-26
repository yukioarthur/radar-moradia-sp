"""Prepara somente os arquivos do aplicativo para publicar em um repositório GitHub.

Uso: python preparar_publicacao_github.py
Saída: app_v5/dist_publicacao_github/ (não publica nada automaticamente).
"""
from pathlib import Path
import shutil

base = Path(__file__).resolve().parent
out = base / 'dist_publicacao_github'

files = [
    'app.py', 'requirements.txt', 'criterios_risco.py', 'README.md', 'LICENCIAMENTO.md', 'FONTES_E_DIREITOS.md',
    'METODOLOGIA_FAIXAS_DE_RISCO.md', 'DEPLOY_GITHUB.md',
    'preparar_publicacao_github.py', '.gitignore',
]
directories = ['dados', 'documentos', 'docs', '.streamlit']

required = [base / name for name in files + directories]
missing = [str(x.relative_to(base)) for x in required if not x.exists()]
if missing:
    raise SystemExit('Arquivos obrigatórios ausentes: ' + ', '.join(missing))

assert out.resolve().parent == base.resolve() and out.name == 'dist_publicacao_github'
if out.exists():
    raise SystemExit('Saída existente: preserve e compare antes de recriar')
out.mkdir(parents=True)

for name in files:
    shutil.copy2(base / name, out / name)
for name in directories:
    shutil.copytree(base / name, out / name, ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '.DS_Store', 'secrets.toml', '*.env'))

for name in ('mapa_b1.png','mapa_b2.png','mapa_c1.png','mapa_c2.png','mapa_de.png','trajetorias.png','impacto.png'):
    if not (out / 'docs' / 'img' / name).is_file():
        raise SystemExit('Imagem de preview ausente: ' + name)
if not (out / 'documentos' / 'relatorio.pdf').is_file():
    raise SystemExit('PDF não encontrado na pasta de publicação')
print('Pasta de publicação preparada:', out)
