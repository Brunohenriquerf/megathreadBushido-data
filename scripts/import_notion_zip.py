import csv
import io
import json
import re
import sys
import unicodedata
import zipfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATEGORIES_DIR = ROOT / "data" / "categories"
INDEX_PATH = ROOT / "data" / "index.json"

LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return text or "geral"


def clean_category_name(filename: str) -> str:
    stem = Path(filename).stem
    stem = re.sub(r"\s+[0-9a-f]{32}$", "", stem, flags=re.IGNORECASE)
    stem = re.sub(r"_all$", "", stem, flags=re.IGNORECASE)
    return stem.strip() or "Geral"


def parse_markdown(content: str, category_slug: str, today: str) -> list[dict]:
    items = []
    seen = set()
    for match in LINK_RE.finditer(content):
        title, url = match.group(1).strip(), match.group(2).strip()
        if url in seen:
            continue
        seen.add(url)
        items.append({
            "title": title,
            "url": url,
            "category": category_slug,
            "description": "",
            "tags": [],
            "added_at": today,
        })
    return items


def parse_csv(content: str, category_slug: str, today: str) -> list[dict]:
    items = []
    seen = set()
    reader = csv.DictReader(io.StringIO(content.lstrip("\ufeff")))
    for row in reader:
        lower = {k.lower().strip(): (v or "").strip() for k, v in row.items() if k}
        url = lower.get("url") or lower.get("link") or lower.get("site") or ""
        if not url.startswith("http") or url in seen:
            continue
        seen.add(url)
        title = lower.get("name") or lower.get("nome") or lower.get("title") or url
        desc = lower.get("description") or lower.get("descrição") or lower.get("descricao") or ""
        raw_tags = lower.get("tags") or ""
        tags = [t.strip() for t in re.split(r"[,;]", raw_tags) if t.strip()]
        items.append({
            "title": title,
            "url": url,
            "category": category_slug,
            "description": desc,
            "tags": tags,
            "added_at": today,
        })
    return items


def main() -> None:
    if len(sys.argv) < 2:
        print("Uso: python scripts/import_notion_zip.py <caminho-do-export.zip>")
        sys.exit(1)

    zip_path = Path(sys.argv[1])
    if not zip_path.exists():
        print(f"Arquivo nao encontrado: {zip_path}")
        sys.exit(1)

    CATEGORIES_DIR.mkdir(parents=True, exist_ok=True)
    today = date.today().isoformat()
    by_category: dict[str, dict] = {}

    with zipfile.ZipFile(zip_path, "r") as zf:
        for name in zf.namelist():
            if name.endswith("/"):
                continue
            ext = Path(name).suffix.lower()
            if ext not in {".md", ".csv"}:
                continue

            cat_name = clean_category_name(name)
            cat_slug = slugify(cat_name)
            raw = zf.read(name).decode("utf-8", errors="ignore")

            parsed = parse_markdown(raw, cat_slug, today) if ext == ".md" else parse_csv(raw, cat_slug, today)
            if not parsed:
                continue

            bucket = by_category.setdefault(cat_slug, {"category": cat_slug, "name": cat_name, "items": []})
            existing_urls = {it["url"] for it in bucket["items"]}
            for item in parsed:
                if item["url"] not in existing_urls:
                    bucket["items"].append(item)
                    existing_urls.add(item["url"])

    index_categories = []
    for cat_slug, payload in sorted(by_category.items()):
        out_file = CATEGORIES_DIR / f"{cat_slug}.json"
        out_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        index_categories.append({
            "category": cat_slug,
            "name": payload["name"],
            "file": f"data/categories/{cat_slug}.json",
            "count": len(payload["items"]),
        })

    index_data = {
        "updated_at": today,
        "total_categories": len(index_categories),
        "total_items": sum(c["count"] for c in index_categories),
        "categories": index_categories,
    }
    INDEX_PATH.write_text(json.dumps(index_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Importacao concluida: {index_data['total_items']} itens em {index_data['total_categories']} categorias.")


if __name__ == "__main__":
    main()
