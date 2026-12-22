# megathreadBushido (data)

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

## Formato e Schema para LLMs inserirem novos links

Cada item em `data/categories/<categoria>.json` deve seguir rigorosamente `data/links.schema.json` (**`additionalProperties: false`** — não adicione campos extras):

- **`title`** *(string, obrigatório, mín. 1 caractere)*: nome curto do site/ferramenta.
- **`url`** *(string, obrigatório, formato URI)*: URL completa (`https://...`), sem duplicatas no catálogo.
- **`category`** *(string, obrigatório, padrão `^[a-z0-9-]+$`)*: slug da categoria (mesmo nome do arquivo JSON).
- **`description`** *(string, opcional)*: resumo objetivo do recurso.
- **`tags`** *(array de strings, opcional)*: palavras-chave em minúsculas para busca (até 8 tags recomendadas).
- **`added_at`** *(string, opcional, formato `YYYY-MM-DD`)*: data de inclusão.

### Categorias padrão
- `inteligencia-artificial`
- `seguranca-e-privacidade`
- `desenvolvimento`
- `jogos`
- `midia-e-streaming`
- `produtividade`
- `ferramentas-e-utilidades`
- `geral`

### Exemplo válido

```json
{
  "title": "Nome do Site",
  "url": "https://example.com",
  "category": "ferramentas-e-utilidades",
  "description": "Resumo curto do recurso.",
  "tags": ["open-source", "windows"],
  "added_at": "2026-12-22"
}
```

### Reorganização e atualização do índice
Após inserir novos itens ou reimportar um export do Notion, rode:

```powershell
python scripts/reorganize_catalog.py
```

Ele remove URLs duplicadas, normaliza categorias, gera tags pesquisáveis e atualiza `data/index.json` automaticamente.
