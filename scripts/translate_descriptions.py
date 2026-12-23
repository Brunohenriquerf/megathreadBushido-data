import json
import re
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

PT_HINTS = re.compile(
    r"\b(para|com|sem|sobre|seu|sua|seus|suas|você|voce|ferramenta|jogo|jogos|site|página|pagina|"
    r"grátis|gratis|gratuito|gratuita|melhor|buscar|baixar|criar|gerenciador|arquivo|arquivos|"
    r"código|codigo|aberto|brasileiro|brasileira|navegador|vídeo|video|áudio|audio|saúde|saude|"
    r"sistema|plataforma|dados|lista|guia|todos|todas|online|permite|ajuda|repositório|repositorio)\b",
    re.IGNORECASE,
)


def looks_portuguese(text: str) -> bool:
    if not text or len(text) < 4:
        return True
    if any(ch in text for ch in "ãõçáéíóúâêôà"):
        return True
    matches = PT_HINTS.findall(text)
    return len(matches) >= 2


def translate_pt(text: str) -> str:
    if looks_portuguese(text):
        return text
    try:
        q = urllib.parse.quote(text)
        url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl=auto&tl=pt&dt=t&q={q}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=8) as r:
            data = json.loads(r.read().decode("utf-8"))
        translated = "".join(seg[0] for seg in data[0] if seg and seg[0]).strip()
        return translated or text
    except Exception:
        return text


def main() -> None:
    files = sorted(Path("data/categories").glob("*.json"))
    data_by_file = {}
    targets = []
    for f in files:
        d = json.loads(f.read_text(encoding="utf-8"))
        data_by_file[f] = d
        for it in d.get("items", []):
            desc = (it.get("description") or "").strip()
            if desc and not looks_portuguese(desc):
                targets.append(it)

    print(f"Translating {len(targets)} descriptions to Portuguese...")
    translated_count = 0
    with ThreadPoolExecutor(max_workers=20) as pool:
        fut_map = {pool.submit(translate_pt, it["description"]): it for it in targets}
        for fut in as_completed(fut_map):
            it = fut_map[fut]
            res = fut.result()
            if res and res != it["description"]:
                it["description"] = res
                translated_count += 1

    for f, d in data_by_file.items():
        f.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Translated {translated_count} descriptions.")


if __name__ == "__main__":
    main()
