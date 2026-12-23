import html
import json
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

AUTO_PREFIXES = (
    "Recurso online",
    "Projeto no GitHub:",
    "Jogo ou coleção indie",
    "Acervo digital no Internet Archive:",
    "Ferramenta ",
    "Jogo ou recurso",
    "Recurso de saúde",
)

TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)
META_DESC_RE = re.compile(
    r"""<meta[^>]+(?:name=["']description["']|property=["']og:description["'])[^>]+content=["']([^"']+)["']"""
    r"""|<meta[^>]+content=["']([^"']+)["'][^>]+(?:name=["']description["']|property=["']og:description["'])""",
    re.IGNORECASE | re.DOTALL,
)


def fetch_meta(url: str) -> tuple[str, str]:
    try:
        req = urllib.request.Request(
            url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        )
        with urllib.request.urlopen(req, timeout=6) as resp:
            ctype = resp.headers.get("Content-Type", "")
            if "text/html" not in ctype and "application/xhtml" not in ctype:
                return "", ""
            raw = resp.read(150_000).decode("utf-8", errors="ignore")
        t_m = TITLE_RE.search(raw)
        d_m = META_DESC_RE.search(raw)
        title = html.unescape(re.sub(r"\s+", " ", t_m.group(1)).strip()) if t_m else ""
        desc_raw = (d_m.group(1) or d_m.group(2)) if d_m else ""
        desc = html.unescape(re.sub(r"\s+", " ", desc_raw).strip())
        if len(desc) > 240:
            desc = desc[:237].rstrip() + "..."
        return title[:120], desc
    except Exception:
        return "", ""


def main() -> None:
    files = sorted(Path("data/categories").glob("*.json"))
    targets = []
    data_by_file = {}
    for f in files:
        d = json.loads(f.read_text(encoding="utf-8"))
        data_by_file[f] = d
        for it in d.get("items", []):
            desc = (it.get("description") or "").strip()
            if any(desc.startswith(p) for p in AUTO_PREFIXES):
                targets.append(it)

    print(f"Fetching real metadata for {len(targets)} items...")
    updated = 0
    with ThreadPoolExecutor(max_workers=24) as pool:
        fut_map = {pool.submit(fetch_meta, it["url"]): it for it in targets}
        for fut in as_completed(fut_map):
            it = fut_map[fut]
            title, desc = fut.result()
            if desc:
                it["description"] = desc
                updated += 1
            if title and ("." in it.get("title", "") or it.get("title", "").startswith("http")):
                it["title"] = title

    for f, d in data_by_file.items():
        f.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Updated {updated} items with real site meta descriptions.")


if __name__ == "__main__":
    main()
