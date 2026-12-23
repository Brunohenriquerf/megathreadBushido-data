import json
import re
from pathlib import Path
from urllib.parse import urlparse

OVERRIDES = {
    "https://slowroads.io/": (
        "Slow Roads",
        "Jogo relaxante de direção infinita em estradas geradas proceduralmente direto no navegador, ideal para dirigir sem compromisso."
    ),
    "https://radio.garden/visit/mogi-das-cruzes-sp/KXtGCGHA": (
        "Radio Garden",
        "Explore estações de rádio ao vivo do mundo inteiro girando um globo 3D interativo direto no navegador."
    ),
    "https://wallhaven.cc/w/k83xvq": (
        "Wallhaven (Wallpaper 4K Evangelion)",
        "Plataforma gratuita com milhares de papéis de parede em alta resolução (Full HD, 4K e Ultrawide) — link direto para wallpaper 4K minimalista."
    ),
    "https://wallhaven.cc/": (
        "Wallhaven",
        "Plataforma gratuita e comunidade com milhares de papéis de parede em alta resolução (Full HD, 4K e Ultrawide) para desktop."
    ),
    "https://devicetests.com/": (
        "DeviceTests",
        "Conjunto de testes online no navegador para verificar microfone, webcam, teclado, mouse, gamepad e tela."
    ),
    "https://www.supercalendario.com.br/2025": (
        "SuperCalendário",
        "Calendário online gratuito com feriados nacionais do Brasil, fases da lua e planejamento anual."
    ),
    "https://csgo.exchange/": (
        "CSGO Exchange",
        "Banco de dados de itens e calculadora de valor de inventário e floats de skins de Counter-Strike (CS2/CS:GO)."
    ),
    "https://flashpointproject.github.io/flashpoint-database/": (
        "Flashpoint Database",
        "Base de dados e catálogo pesquisável do projeto Flashpoint com milhares de jogos e animações em Flash preservados."
    ),
    "https://hellogithub.com/en": (
        "HelloGitHub",
        "Curadoria mensal que destaca os projetos open-source mais interessantes e em alta no GitHub."
    ),
    "https://spotify-downloader.com/": (
        "Spotify Downloader",
        "Site para baixar músicas e playlists do Spotify (atualmente instável; há alternativas open-source no GitHub)."
    ),
    "https://www.pythonanywhere.com/": (
        "PythonAnywhere",
        "Plataforma em nuvem para hospedar, executar e agendar scripts e aplicações web em Python gratuitamente."
    ),
    "https://www.qrcode-tiger.com/": (
        "QR Code Tiger",
        "Gerador online gratuito de QR Codes personalizados com logotipo, cores e opção estática que não expira."
    ),
    "https://scoop.sh/": (
        "Scoop",
        "Gerenciador de pacotes por linha de comando para instalar e atualizar programas no Windows de forma limpa e portátil."
    ),
    "http://www.lagom.nl/lcd-test/": (
        "Lagom LCD Monitor Test",
        "Conjunto clássico de imagens de teste no navegador para calibrar contraste, nitidez, gama, tempo de resposta e cores do monitor."
    ),
    "https://cpu.userbenchmark.com/": (
        "UserBenchmark CPU",
        "Ferramenta online de benchmark e comparação rápida de processadores, placas de vídeo e SSDs baseada em testes de usuários."
    ),
    "https://delphi.tools/": (
        "Delphi Tools",
        "Coleção de ferramentas visuais online gratuitas para artistas digitais, incluindo paletas, referências e utilitários criativos."
    ),
    "https://tinywow.com/": (
        "TinyWow",
        "Suíte online gratuita com dezenas de ferramentas para editar PDF, comprimir vídeos, remover fundos de imagens e converter arquivos."
    ),
    "https://world-monitor.com/": (
        "World Monitor",
        "Painel global em tempo real com monitoramento de notícias, eventos geopolíticos, voos, clima e indicadores mundiais."
    ),
    "https://www.worldmonitor.app/": (
        "World Monitor App",
        "Painel de inteligência global em tempo real reunindo mapas, notícias e monitoramento de eventos pelo mundo."
    ),
    "https://www.cpuid.com/softwares/hwmonitor.html": (
        "HWMonitor (CPUID)",
        "Software gratuito para Windows que monitora em tempo real temperaturas, voltagens, consumo de energia e rotação das fans do PC."
    ),
    "https://www.wolframalpha.com/": (
        "Wolfram|Alpha",
        "Motor de conhecimento computacional que resolve equações matemáticas, gráficos, estatísticas e perguntas técnicas passo a passo."
    ),
    "https://winaerotweaker.com/": (
        "Winaero Tweaker",
        "Utilitário gratuito completo para personalizar ajustes avançados, interface, menus e privacidade no Windows 10 e 11."
    ),
    "https://ok.ru/video/showcase": (
        "OK.ru Vídeos",
        "Plataforma de vídeos e rede social russa onde usuários publicam filmes, séries, clipes e transmissões completas."
    ),
    "https://jklm.fun/": (
        "JKLM.FUN",
        "Plataforma gratuita de party games multiplayer no navegador (como BombParty e PopSauce) para jogar em grupo com amigos."
    ),
    "https://www.wordscoach.com/": (
        "Word Coach",
        "Treinador diário de vocabulário em inglês no navegador com perguntas rápidas, definições e exemplos práticos."
    ),
    "https://thingdle.app/en/thingdle?utm_source=listdle": (
        "Thingdle",
        "Jogo diário de adivinhação no navegador onde você descobre o objeto secreto do dia em até seis tentativas usando dicas de atributos."
    ),
    "https://sandboxels.r74n.com/": (
        "Sandboxels",
        "Jogo sandbox de física e química no navegador com mais de 500 elementos que interagem por calor, densidade, reações e explosões."
    ),
    "https://crowdin.com/project/ludusavi": (
        "Ludusavi (Tradução no Crowdin)",
        "Projeto colaborativo no Crowdin para tradução do Ludusavi, ferramenta open-source de backup de saves de jogos de PC."
    ),
    "https://git.magicbean.dev/MagicBeanDev": (
        "MagicBeanDev",
        "Repositório Git do desenvolvedor MagicBean com projetos e ferramentas experimentais."
    ),
    "https://votv.dev/": (
        "Voices of the Void",
        "Site oficial de Voices of the Void, jogo indie de simulação, ficção científica e terror onde você opera um observatório espacial decodificando sinais."
    ),
    "https://github.com/MoonWalker440/Music-Megathread": (
        "Music Megathread (GitHub)",
        "Lista abrangente no GitHub reunindo recursos, ferramentas, players e comunidades dedicadas a música e áudio."
    ),
    "https://cs.rin.ru/forum/": (
        "CS.RIN.RU - Fórum",
        "Fórum internacional focado em discussões técnicas, compatibilidade, ferramentas e informações sobre jogos de PC na Steam."
    ),
    "https://github.com/black070131/index-web": (
        "black070131/index-web",
        "Repositório no GitHub com código-fonte e recursos do projeto index-web."
    ),
    "https://github.com/go-forgejo/forgejo": (
        "Forgejo (GitHub)",
        "Espelho oficial do Forgejo, plataforma leve e auto-hospedável de gerenciamento de repositórios Git (fork comunitário do Gitea)."
    ),
    "https://github.com/ItsNotRexed/Leonida": (
        "ItsNotRexed/Leonida",
        "Repositório no GitHub do projeto Leonida mantido por ItsNotRexed."
    ),
    "https://github.com/LooperSalty/AnyXboxX": (
        "LooperSalty/AnyXboxX",
        "Repositório no GitHub do projeto AnyXboxX com utilitários voltados para controles/ecossistema Xbox no PC."
    ),
    "https://github.com/R0Y00/Xbox2Windows": (
        "R0Y00/Xbox2Windows",
        "Repositório no GitHub do projeto Xbox2Windows para integração e utilitários entre Xbox e Windows."
    ),
    "https://github.com/rakanki911/DLSS5-Swapper": (
        "DLSS5-Swapper",
        "Ferramenta no GitHub para gerenciar e atualizar facilmente versões de DLLs do NVIDIA DLSS nos jogos instalados."
    ),
    "https://git.notrexed.dev/BlueShell/BlueShell": (
        "BlueShell",
        "Projeto de código-fonte hospedado em git.notrexed.dev (BlueShell)."
    ),
    "https://git.notrexed.dev/Hookshot/Hookshot": (
        "Hookshot",
        "Projeto de código-fonte hospedado em git.notrexed.dev (Hookshot)."
    ),
}

DOMAIN_TITLE_MAP = {
    "https://": "",
    "http://": "",
}


def clean_truncated_desc(desc: str) -> str:
    # Remove trailing " - owner/repo..." from GitHub meta descriptions
    desc = re.sub(r"\s*-\s*[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]*\.{0,3}$", "", desc).strip()
    if desc.endswith("...") and len(desc) > 80:
        cut = desc[:-3].rstrip()
        # Try cutting at last sentence end or last space
        last_dot = cut.rfind(".")
        if last_dot > 60:
            return cut[: last_dot + 1]
        last_space = cut.rfind(" ")
        if last_space > 50:
            return cut[:last_space].rstrip(",;:-") + "."
    return desc


def clean_title(title: str) -> str:
    t = title.strip()
    if t.startswith("http://") or t.startswith("https://"):
        parsed = urlparse(t)
        host = parsed.netloc.lower().removeprefix("www.")
        return host
    if t.startswith("GitHub - "):
        # "GitHub - owner/repo: ..." -> "owner/repo"
        rest = t[len("GitHub - "):]
        if ":" in rest:
            return rest.split(":", 1)[0].strip()
    return t


def main() -> None:
    cats_dir = Path("data/categories")
    updated = 0
    for f in sorted(cats_dir.glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        changed = False
        for it in d.get("items", []):
            url = (it.get("url") or "").strip()
            old_t = it.get("title", "")
            old_d = (it.get("description") or "").strip()

            if url in OVERRIDES:
                new_t, new_d = OVERRIDES[url]
                if new_t != old_t or new_d != old_d:
                    it["title"] = new_t
                    it["description"] = new_d
                    updated += 1
                    changed = True
                continue

            new_t = clean_title(old_t)
            new_d = clean_truncated_desc(old_d)
            if new_t != old_t or new_d != old_d:
                it["title"] = new_t
                it["description"] = new_d
                updated += 1
                changed = True

        if changed:
            f.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"Refined {updated} items.")


if __name__ == "__main__":
    main()
