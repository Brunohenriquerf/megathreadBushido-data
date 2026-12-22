# Catalog Data Repository (Template)

Repositório estruturado para armazenar um catálogo de links em formato legível por LLMs e scripts, mantendo cada categoria organizada em JSON padronizado.

## Estrutura

```text
.
├── data/
│   ├── links.schema.json        # Schema oficial dos registros
│   ├── index.json               # Gerado automaticamente pelo script (resumo das categorias)
│   └── categories/              # Um arquivo JSON por categoria (ex.: ferramentas.json)
└── scripts/
    └── import_notion_zip.py     # Converte um export Markdown & CSV (.zip) do Notion para data/
```

## Como carregar seus dados

1. Exporte sua página/base do Notion em **Markdown & CSV** (marque *Include subpages*).
2. Execute o script apontando para o `.zip`:

```powershell
python scripts/import_notion_zip.py "C:\caminho\ExportBlock.zip"
```

3. Revise os arquivos gerados em `data/categories/` e `data/index.json`.
4. Suba para o GitHub:

```powershell
git add .
git commit -m "chore: import catalog data"
git push
```

## Formato para outra LLM inserir novos links

Ao pedir para uma LLM adicionar um link, peça para seguir `data/links.schema.json`:

```json
{
  "title": "Nome do Site",
  "url": "https://example.com",
  "category": "categoria-slug",
  "description": "Resumo curto do recurso.",
  "tags": ["tag1", "tag2"],
  "added_at": "2026-12-22"
}
```
