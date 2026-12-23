import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATEGORIES_DIR = ROOT / "data" / "categories"
INDEX_PATH = ROOT / "data" / "index.json"

CATEGORY_RULES = [
    ("saude-e-odontologia", "Saúde e Odontologia", [
        "odontologia", "odonto", "dentista", "endodontia", "endo-e", "crosp",
        "kenhub", "anatomia", "medscape", "pubmed", "scielo", "bvsalud",
        "bulario", "anvisa", "bugsanddrugs", "dentalcremer", "dentsply",
        "saude", "saúde", "medicamentos",
    ]),
    ("inteligencia-artificial", "Inteligência Artificial", [
        "ai", "ia", "llm", "gpt", "claude", "gemini", "ollama", "deepseek",
        "chatgpt", "prompt", "agent", "agentic", "whisper", "stable diffusion",
        "comfyui", "huggingface", "openai", "anthropic", "copilot",
    ]),
    ("seguranca-e-privacidade", "Segurança e Privacidade", [
        "seguranca", "segurança", "privacidade", "privacy", "security",
        "vpn", "dns", "adguard", "ublock", "bitwarden", "keepass", "firewall",
        "virustotal", "malware", "antivirus", "tor", "encrypt", "2fa", "auth",
        "password", "senha",
    ]),
    ("desenvolvimento", "Desenvolvimento", [
        "dev", "code", "coding", "git", "github", "api", "sql", "database",
        "python", "javascript", "typescript", "docker", "kubernetes", "vscode",
        "terminal", "cli", "sdk", "framework", "compiler", "regex", "json",
    ]),
    ("jogos", "Jogos", [
        "game", "gaming", "jogo", "jogos", "steam", "epic", "emulator", "emulador",
        "rom", "mod", "mods", "nexus", "lutris", "proton", "retroarch", "pcsx2",
        "rpcs3", "yuzu", "ryujinx", "dolphin", "decomp", "dlss", "fps", "shader",
    ]),
    ("midia-e-streaming", "Mídia e Streaming", [
        "video", "vídeo", "audio", "áudio", "music", "música", "stream", "streaming",
        "iptv", "plex", "jellyfin", "kodi", "vlc", "mpv", "legend", "subtitle",
        "aegisub", "obs", "ffmpeg", "podcast", "imagem", "photo", "editor",
    ]),
    ("produtividade", "Produtividade", [
        "notion", "obsidian", "note", "nota", "calendar", "agenda", "task", "tarefa",
        "todo", "kanban", "pdf", "office", "excel", "docs", "markdown", "resume",
        "curriculo", "currículo", "linkedin", "job", "carreira", "study", "estudo",
    ]),
    ("ferramentas-e-utilidades", "Ferramentas e Utilidades", [
        "tool", "tools", "ferramenta", "util", "windows", "powertoys", "winget",
        "download", "backup", "sync", "driver", "benchmark", "monitor", "cleanup",
        "compact", "zip", "converter", "conversor", "extens", "plugin", "addon",
        "browser", "chrome", "firefox", "brave", "clipboard", "screenshot",
    ]),
]

TAG_KEYWORDS = {
    "github": ["github.com", "github"],
    "open-source": ["open source", "open-source", "oss"],
    "windows": ["windows", "win32", "powershell", "winget"],
    "linux": ["linux", "ubuntu", "arch", "appimage", "flatpak"],
    "android": ["android", "apk", "play.google"],
    "web": ["web app", "online", "browser", "navegador"],
    "extensao": ["extens", "addon", "plugin", "chrome", "firefox"],
    "ia": ["ia", "ai", "llm", "gpt", "claude", "gemini", "ollama", "deepseek"],
    "saude": ["saude", "saúde", "medscape", "pubmed", "anatomia", "medicamentos"],
    "odontologia": ["odontologia", "odonto", "dentista", "crosp", "endodontia", "dentalcremer"],
    "automacao": ["autom", "script", "bot", "workflow", "cli"],
    "seguranca": ["security", "seguranca", "segurança", "malware", "virustotal", "firewall"],
    "privacidade": ["privacy", "privacidade", "vpn", "dns", "adguard", "ublock", "tracker"],
    "jogos": ["game", "jogo", "steam", "mod", "dlss", "fps"],
    "emulador": ["emulador", "emulator", "retroarch", "pcsx2", "rpcs3", "dolphin"],
    "audio": ["audio", "áudio", "music", "música", "eq", "equalizer"],
    "video": ["video", "vídeo", "ffmpeg", "obs", "jellyfin", "plex", "vlc"],
    "design": ["design", "figma", "icon", "svg", "css", "ui", "ux"],
    "produtividade": ["notion", "obsidian", "pdf", "excel", "markdown", "kanban"],
    "desenvolvimento": ["api", "sql", "python", "docker", "git", "code", "dev"],
}


def classify(item: dict) -> tuple[str, str]:
    blob = " ".join([
        str(item.get("category", "")),
        str(item.get("title", "")),
        str(item.get("url", "")),
        str(item.get("description", "")),
        " ".join(item.get("tags", [])),
    ]).lower()

    for slug, label, keywords in CATEGORY_RULES:
        if any(re.search(rf"\b{re.escape(kw)}\b", blob) for kw in keywords):
            return slug, label
    return "geral", "Geral"


def generate_tags(item: dict, category_slug: str) -> list[str]:
    blob = " ".join([
        str(item.get("title", "")),
        str(item.get("url", "")),
        str(item.get("description", "")),
    ]).lower()
    tags = set(t.strip().lower() for t in item.get("tags", []) if t and t.strip())
    tags.add(category_slug)
    for tag, keywords in TAG_KEYWORDS.items():
        if any(re.search(rf"\b{re.escape(kw)}\b", blob) for kw in keywords):
            tags.add(tag)
    return sorted(tags)[:8]


def main() -> None:
    if not CATEGORIES_DIR.exists():
        print("Pasta data/categories nao encontrada.")
        return

    all_items: list[dict] = []
    seen_urls: set[str] = set()

    for json_file in sorted(CATEGORIES_DIR.glob("*.json")):
        data = json.loads(json_file.read_text(encoding="utf-8"))
        for item in data.get("items", []):
            url = (item.get("url") or "").strip()
            if not url or url in seen_urls:
                continue
            seen_urls.add(url)
            all_items.append(item)

    grouped: dict[str, dict] = {}
    for item in all_items:
        cat_slug, cat_name = classify(item)
        item["category"] = cat_slug
        item["tags"] = generate_tags(item, cat_slug)
        bucket = grouped.setdefault(cat_slug, {"category": cat_slug, "name": cat_name, "items": []})
        bucket["items"].append(item)

    # Clear old category files
    for old_file in CATEGORIES_DIR.glob("*.json"):
        old_file.unlink()

    today = date.today().isoformat()
    index_categories = []
    for cat_slug, payload in sorted(grouped.items()):
        payload["items"].sort(key=lambda x: (x.get("title") or "").lower())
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
    print(f"Reorganizado: {index_data['total_items']} itens em {index_data['total_categories']} categorias.")
    for c in index_categories:
        print(f"  - {c['name']} ({c['category']}): {c['count']}")


if __name__ == "__main__":
    main()
