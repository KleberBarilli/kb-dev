"""
Rich content mock-ups: builds one HTML page per screen state from the real content in src/content/.

    python -I design/mockups/rich-content/build.py
    node design/mockups/rich-content/capture.mjs

Every text comes from the YAML files, so the mock-ups cannot drift from the real content.
The few things the content does not have yet are declared in PROPOSED FIELDS below, each with the
sentence of the YAML it was taken from. Anything the owner still has to write or supply is shown
as a [MARKER] or a dashed box, never as an invented fact.

This is a design exploration (see AGENTS.md, "design/ holds throwaway explorations").
"""

import hashlib
import html
import json
import re
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CONTENT = ROOT / "src" / "content"
PAGES = HERE / "pages"

# ───────────────────────── content ─────────────────────────


def load(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


PROFILE = load(CONTENT / "profile.yaml")
COMPANIES = {p.stem: load(p) for p in (CONTENT / "companies").glob("*.yaml")}
PROJECTS = {p.stem: load(p) for p in (CONTENT / "projects").glob("*.yaml")}

INF = float("inf")


def company_order() -> list[str]:
    """Same order as getCompanies(): the current job first, then newest first."""
    return sorted(COMPANIES, key=lambda c: (-(COMPANIES[c]["end"] or INF), -COMPANIES[c]["start"]))


def project_end(p: dict) -> float:
    if "end" not in p:
        return p["year"]
    return p["end"] if p["end"] is not None else INF


def projects_of(company: str | None) -> list[str]:
    """Same order as byYearDesc: ongoing first, then by end year and start year."""
    ids = [k for k, p in PROJECTS.items() if p.get("company") == company]
    return sorted(ids, key=lambda k: (-project_end(PROJECTS[k]), -PROJECTS[k]["year"]))


# ───────────────────────── proposed fields (not in the YAML yet) ─────────────────────────

# `platforms`: where a project runs today. Taken from each project's own summary or result text.
PLATFORMS = {
    "psicoid": ["ios", "android", "web"],  # summary: "iOS, Android and web"
    "revyou": ["ios", "android", "web"],  # summary: "on iOS, Android and the web"
    "revyou-app": ["ios", "android"],  # summary: "The iOS and Android apps of Revyou"
    "sipcurve": ["iphone", "watch", "mac", "vision"],  # result: "iPhone, Apple Watch, Mac and Apple Vision"
    "stake-mate": ["web", "telegram"],  # result: "A web app and Telegram bot"
    "betty": ["windows"],  # summary: "A Windows app"
}

PLATFORM_LABEL = {
    "ios": "iOS", "android": "Android", "web": "Web", "windows": "Windows", "telegram": "Telegram",
    "iphone": "iPhone", "watch": "Apple Watch", "mac": "Mac", "vision": "Apple Vision",
}
# Generic device glyphs only: no company's logo (Apple and others do not allow theirs on third-party sites).
PLATFORM_ICON = {
    "ios": "phone", "android": "phone", "iphone": "phone", "watch": "watch",
    "mac": "monitor", "vision": "monitor", "windows": "monitor", "web": "globe", "telegram": "chat",
}

# `cover`: the field exists, the files are not in the repo yet. These three screenshots are the real
# product sites. `tone` (new) says the image is light, so the page can veil it; `caption` (new) says
# what the picture shows.
COVERS = {
    "psicoid": {
        "src": "psicoid.jpg", "tone": "light",
        "alt": {"pt": "Título \"A sua rotina clínica inteira num app só\" ao lado de um celular com a agenda do dia",
                "en": "The headline \"A sua rotina clínica inteira num app só\" beside a phone showing the day's schedule"},
        "caption": {"pt": "Página inicial do PsicoID.", "en": "PsicoID home page."},
    },
    "revyou": {
        "src": "revyou.jpg", "tone": "dark",
        "alt": {"pt": "Título \"Log. Rate. Remember.\" sobre uma parede de capas de jogos, filmes e séries",
                "en": "The headline \"Log. Rate. Remember.\" over a wall of game, film and series covers"},
        "caption": {"pt": "Página inicial do Revyou.", "en": "Revyou home page."},
    },
    "stake-mate": {
        "src": "stakemate.jpg", "tone": "dark",
        "alt": {"pt": "Título \"Calculate your mathematical edge on a bet\" ao lado de um cálculo de exemplo",
                "en": "The headline \"Calculate your mathematical edge on a bet\" beside a sample calculation"},
        "caption": {"pt": "Página inicial do Stake Mate.", "en": "Stake Mate home page."},
    },
}

# ───────────────────────── UI strings ─────────────────────────

T = {
    "pt": {
        "html": "pt-BR", "experience": "Experiência", "side": "Projetos pessoais", "about": "Sobre",
        "contact": "Contato", "back_menu": "Voltar ao menu", "back_exp": "Voltar para experiência",
        "back_side": "Voltar para projetos pessoais", "back_to": "Voltar para {name}", "now": "atual",
        "navigate": "Navegar", "select": "Selecionar", "back": "Voltar", "open": "Abrir",
        "remote": "Remoto", "hybrid": "Híbrido", "onsite": "Presencial", "open_source": "Open source",
        "projects": "Projetos", "view_code": "Ver código", "live_demo": "Ver demo", "next": "Próximo projeto",
        "resume_dl": "Baixar currículo", "problem": "O problema", "solution": "O que eu fiz",
        "result": "Resultado", "stack": "Stack", "runs_on": "Onde roda", "links": "Links",
        "my_part": "Meu papel", "decisions": "Decisões técnicas", "skills": "Tecnologias",
        "career": "Experiência",
        "email": "E-mail", "linkedin": "LinkedIn", "github": "GitHub", "x": "X (antigo Twitter)",
        "x_short": "X", "resume": "Currículo",
        "email_note": "O melhor canal para oportunidades de trabalho.",
        "linkedin_note": "Histórico profissional e recomendações.",
        "github_note": "Trabalhos open source e projetos pessoais.",
        "x_note": "Posts e novidades.", "resume_note": "Uma página, pronta para imprimir ou encaminhar.",
        "m_photo": "[SUA FOTO]", "m_screen": "[TELA DO APP]",
        "m_screens_caption": "[LEGENDA: o que as três telas mostram]",
        "m_bio": "[SUA BIO: duas ou três frases sobre quem você é, o que você constrói e o que procura agora.]",
        "m_role": "[SEU TÍTULO, em uma linha]", "m_resume": "[CURRÍCULO.PDF]",
        "m_part": "[SEU PAPEL: uma ou duas frases sobre o que você fez neste projeto e com quem.]",
        "m_decisions": "[DUAS A QUATRO DECISÕES TÉCNICAS, cada uma com o motivo em uma linha.]",
        "m_skills": "[SUAS TECNOLOGIAS PRINCIPAIS: cerca de dez, na ordem que você escolher.]",
        "m_facts": ["[Cidade, país]", "[Idiomas e nível]", "[Foco]", "[Disponibilidade]"],
    },
    "en": {
        "html": "en", "experience": "Experience", "side": "Side projects", "about": "About",
        "contact": "Contact", "back_menu": "Back to menu", "back_exp": "Back to experience",
        "back_side": "Back to side projects", "back_to": "Back to {name}", "now": "now",
        "navigate": "Navigate", "select": "Select", "back": "Back", "open": "Open",
        "remote": "Remote", "hybrid": "Hybrid", "onsite": "On site", "open_source": "Open source",
        "projects": "Projects", "view_code": "View code", "live_demo": "Live demo", "next": "Next project",
        "resume_dl": "Download résumé", "problem": "The problem", "solution": "What I did",
        "result": "Result", "stack": "Stack", "runs_on": "Runs on", "links": "Links",
        "my_part": "My part", "decisions": "Technical decisions", "skills": "Technologies",
        "career": "Experience",
        "email": "Email", "linkedin": "LinkedIn", "github": "GitHub", "x": "X (formerly Twitter)",
        "x_short": "X", "resume": "Résumé",
        "email_note": "Best for job opportunities.",
        "linkedin_note": "Career history and recommendations.",
        "github_note": "Open source work and side projects.",
        "x_note": "Posts and updates.", "resume_note": "One page, ready to print or forward.",
        "m_photo": "[YOUR PHOTO]", "m_screen": "[APP SCREEN]",
        "m_screens_caption": "[CAPTION: what the three screens show]",
        "m_bio": "[YOUR BIO: two or three sentences about who you are, what you build and what you are looking for next.]",
        "m_role": "[YOUR TITLE, in one line]", "m_resume": "[RESUME.PDF]",
        "m_part": "[YOUR PART: one or two sentences on what you did in this project and with whom.]",
        "m_decisions": "[TWO TO FOUR TECHNICAL DECISIONS, each with its reason in one line.]",
        "m_skills": "[YOUR MAIN TECHNOLOGIES: about ten, in the order you choose.]",
        "m_facts": ["[City, country]", "[Languages and level]", "[Focus]", "[Availability]"],
    },
}

# ───────────────────────── small helpers ─────────────────────────

e = html.escape


def period(start: int, end, now: str) -> str:
    return str(start) if start == end else f"{start} – {end if end is not None else now}"


def project_period(p: dict, now: str) -> str:
    return period(p["year"], p["year"] if "end" not in p else p["end"], now)


def host_of(url: str) -> str:
    return re.sub(r"^www\.", "", re.sub(r"^https?://", "", url).split("/")[0])


def display_url(url: str) -> str:
    return re.sub(r"/$", "", re.sub(r"^https?://(www\.)?", "", url))


# One icon family: Lucide (ISC licence), 24 px grid, drawn at 16 px with a 1.75 stroke.
ICONS = {
    "phone": '<rect width="14" height="20" x="5" y="2" rx="2" ry="2"/><path d="M12 18h.01"/>',
    "monitor": '<rect width="20" height="14" x="2" y="3" rx="2"/><path d="M8 21h8"/><path d="M12 17v4"/>',
    "globe": '<circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/><path d="M2 12h20"/>',
    "watch": '<circle cx="12" cy="12" r="6"/><path d="M12 10v2l1 1"/><path d="m16.13 7.66-.81-4.05a2 2 0 0 0-2-1.61h-2.68a2 2 0 0 0-2 1.61l-.78 4.05"/><path d="m7.88 16.36.8 4a2 2 0 0 0 2 1.61h2.72a2 2 0 0 0 2-1.61l.81-4.05"/>',
    "chat": '<path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z"/>',
    "go": '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
    "out": '<path d="M7 7h10v10"/><path d="M7 17 17 7"/>',
}


def icon(name: str) -> str:
    return f'<svg class="icon" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'


def platforms(slug: str) -> str:
    """One glyph per kind of device, followed by the names: 'phone: iOS, Android'."""
    groups: list[tuple[str, list[str]]] = []
    for key in PLATFORMS.get(slug, []):
        glyph = PLATFORM_ICON[key]
        if groups and groups[-1][0] == glyph:
            groups[-1][1].append(PLATFORM_LABEL[key])
        else:
            groups.append((glyph, [PLATFORM_LABEL[key]]))
    spans = "".join(f'<span class="platform">{icon(g)}{e(", ".join(names))}</span>' for g, names in groups)
    return f'<span class="platforms">{spans}</span>'


def tokens(items: list[str], as_list: bool = False) -> str:
    """The stack: one comma sentence in a card (as the site does today), a short list in the rail."""
    if not as_list:
        return e(", ".join(items))
    return '<ul class="tokens">' + "".join(f"<li>{e(i)}</li>" for i in items) + "</ul>"


def ext(url: str, text: str) -> str:
    label = e(text).replace("/", "/<wbr>")  # a long address breaks at a slash, never inside a word
    return f'<a class="ext" href="{e(url)}">{label}{icon("out")}</a>'


def shot(slug: str, lang: str) -> str:
    cover = COVERS.get(slug)
    if not cover:
        return ""
    return (f'<div class="media shot" data-tone="{cover["tone"]}">'
            f'<img src="../assets/{cover["src"]}" alt="{e(cover["alt"][lang])}"></div>')


def item(label: str, meta: str = "", badge: str = "", selected: bool = False, back: bool = False) -> str:
    li = ' class="back"' if back else ""
    sel = " data-selected" if selected else ""
    badge_html = f'<span class="badge">{e(badge)}</span>' if badge else ""
    meta_html = f'<span class="meta">{e(meta)}</span>' if meta else ""
    return f'<li{li}><a href="#"{sel}><span>{e(label)}{badge_html}</span>{meta_html}</a></li>'


def menu(items: list[str], label: str) -> str:
    return f'<nav aria-label="{e(label)}"><ul class="menu">{"".join(items)}</ul></nav>'


def hint(t: dict) -> str:
    return f'<p class="hint"><kbd>Enter</kbd>{t["open"]}</p>'


def card_name(name: str, extra: str = "") -> str:
    """
    A card's name. On a desktop it is plain text (the menu line is the link, and a preview holds
    nothing that takes focus). On a phone, where every card is laid out, it is the link to the item.
    """
    go = '<svg class="icon go" viewBox="0 0 24 24" aria-hidden="true">' + ICONS["go"] + "</svg>"
    return (f'<h2 class="name"><span class="only-desktop">{e(name)}</span>'
            f'<a class="only-phone" href="#">{e(name)}{go}</a>{extra}</h2>')


def hidden(flag: bool) -> str:
    return "" if flag else " hidden"


def section(title: str, body: str) -> str:
    return f'<section><h2 class="sec">{title}</h2>{body}</section>'


# ───────────────────────── cards ─────────────────────────


def company_card(cid: str, lang: str, selected: bool) -> str:
    """Experience preview: who, in what role, what the company is, and what was built there."""
    t, c = T[lang], COMPANIES[cid]
    # The period is on the selected menu line, so the desktop card leaves it out; a phone has no selection.
    facts = [c["role"][lang], period(c["start"], c["end"], t["now"])] + ([t[c["workMode"]]] if c.get("workMode") else [])
    spans = lambda items: "".join(f"<span>{e(i)}</span>" for i in items)
    meta = (f'<p class="meta-line only-desktop">{spans(facts[:1] + facts[2:])}</p>'
            f'<p class="meta-line only-phone">{spans(facts[:1])}</p>'
            f'<p class="meta-line tight only-phone">{spans(facts[1:])}</p>')
    rows = ""
    built = projects_of(cid)
    if built:
        lis = "".join(f'<li><span class="what">{e(PROJECTS[s]["name"])}</span>{platforms(s)}</li>' for s in built)
        rows = f'<div><p class="label">{t["projects"]}</p><ul class="lines">{lis}</ul></div>'
    return (f'<article class="panel card preview"{hidden(selected)}>'
            f'<div>{card_name(c["name"])}{meta}</div>'
            f'<p class="lead">{e(c["summary"][lang])}</p>{rows}{hint(t)}</article>')


def project_card(slug: str, lang: str, selected: bool) -> str:
    """Preview of a project: name, picture, one sentence, where it runs, what it is made of."""
    t, p = T[lang], PROJECTS[slug]
    badge = f'<span class="badge">{t["open_source"]}</span>' if p.get("openSource") else ""
    picture = shot(slug, lang)
    spec = f'<div><dt>{t["runs_on"]}</dt><dd>{platforms(slug)}</dd></div>'
    if p.get("stack"):
        spec += f'<div><dt>{t["stack"]}</dt><dd>{tokens(p["stack"])}</dd></div>'
    if picture:
        body = (f'<p class="lead">{e(p["summary"][lang])}</p>'
                f'<div class="body">{picture}<dl class="spec stacked">{spec}</dl></div>')
    else:
        body = f'<p class="lead">{e(p["summary"][lang])}</p><dl class="spec">{spec}</dl>'
    when = f'<p class="meta-line only-phone"><span>{e(project_period(p, t["now"]))}</span></p>'
    return (f'<article class="panel card preview"{hidden(selected)}>'
            f'<div>{card_name(p["name"], badge)}{when}</div>{body}{hint(t)}</article>')


# ───────────────────────── screens ─────────────────────────


def experience(lang: str, selected: str):
    t = T[lang]
    order = company_order()
    items = [item(COMPANIES[c]["name"], period(COMPANIES[c]["start"], COMPANIES[c]["end"], t["now"]),
                  selected=c == selected) for c in order]
    items.append(item(t["back_menu"], back=True))
    column = f'<h1>{t["experience"]}</h1>{menu(items, t["experience"])}'
    return "cards", column, "".join(company_card(c, lang, c == selected) for c in order)


def company(lang: str, cid: str, selected: str | None):
    t, c = T[lang], COMPANIES[cid]
    built = projects_of(cid)
    items = [item(PROJECTS[s]["name"], project_period(PROJECTS[s], t["now"]), selected=s == selected) for s in built]
    items.append(item(t["back_exp"], back=True, selected=not built))
    sub = f'{c["role"][lang]}, {period(c["start"], c["end"], t["now"])}.'
    if c.get("workMode"):
        sub += f' {t[c["workMode"]]}.'
    column = f'<h1>{e(c["name"])}</h1><p class="subtitle">{e(sub)}</p>{menu(items, c["name"])}'
    # The company's own card: its one home on all five company pages, with or without projects.
    about_company = f'<section class="panel card company-card"><p class="lead">{e(c["summary"][lang])}</p></section>'
    return "cards company", column, about_company + "".join(project_card(s, lang, s == selected) for s in built)


def side_projects(lang: str, selected: str):
    t = T[lang]
    built = projects_of(None)
    items = [item(PROJECTS[s]["name"], project_period(PROJECTS[s], t["now"]),
                  badge=t["open_source"] if PROJECTS[s].get("openSource") else "", selected=s == selected)
             for s in built]
    items.append(item(t["back_menu"], back=True))
    column = f'<h1>{t["side"]}</h1>{menu(items, t["side"])}'
    return "cards", column, "".join(project_card(s, lang, s == selected) for s in built)


def project(lang: str, slug: str, proposed: bool = False, screens: bool = False):
    """`proposed` adds the two new slots (my part, decisions); `screens` draws the portrait app screens slot."""
    t, p = T[lang], PROJECTS[slug]
    owner = COMPANIES[p["company"]] if p.get("company") else None
    siblings = projects_of(p.get("company"))
    actions = []
    if p.get("repo"):
        actions.append(item(t["view_code"], host_of(p["repo"]), selected=not actions))
    if p.get("demo"):
        actions.append(item(t["live_demo"], host_of(p["demo"]), selected=not actions))
    if len(siblings) > 1:
        actions.append(item(t["next"], selected=not actions))
    actions.append(item(t["back_to"].format(name=owner["name"]) if owner else t["back_side"], back=True))
    badge = f'<span class="badge">{t["open_source"]}</span>' if p.get("openSource") else ""
    where = owner["name"] if owner else t["side"]
    column = (f'<h1>{e(p["name"])}</h1><p class="subtitle">{e(where)}, {e(project_period(p, t["now"]))}{badge}</p>'
              f'{menu(actions, p["name"])}')

    figure = ""
    if screens:
        frames = "".join(f'<span class="phone-shot">{t["m_screen"]}</span>' for _ in range(3))
        figure = (f'<figure class="figure"><div class="media phones">{frames}</div>'
                  f'<figcaption class="todo">{t["m_screens_caption"]}</figcaption></figure>')
    elif slug in COVERS:
        figure = (f'<figure class="figure">{shot(slug, lang)}'
                  f'<figcaption>{e(COVERS[slug]["caption"][lang])}</figcaption></figure>')

    main = section(t["my_part"], f'<p class="todo">{t["m_part"]}</p>') if proposed else ""
    main += section(t["problem"], f'<p>{e(p["problem"][lang])}</p>')
    main += section(t["solution"], f'<p>{e(p["solution"][lang])}</p>')
    main += section(t["result"], f'<p>{e(p["result"][lang])}</p>')
    if proposed:
        main += section(t["decisions"], f'<p class="todo">{t["m_decisions"]}</p>')

    # Company and period are already in the subtitle on the left, so the rail does not repeat them.
    rail = f'<div><dt>{t["runs_on"]}</dt><dd>{platforms(slug)}</dd></div>'
    if p.get("stack"):
        rail += f'<div><dt>{t["stack"]}</dt><dd>{tokens(p["stack"], as_list=True)}</dd></div>'
    links = ""
    if p.get("repo"):
        links += f'<div>{ext(p["repo"], display_url(p["repo"]))}</div>'
    if p.get("demo"):
        links += f'<div>{ext(p["demo"], host_of(p["demo"]))}</div>'
    if links:
        rail += f'<div><dt>{t["links"]}</dt><dd>{links}</dd></div>'

    panel = (f'<article class="panel sheet-panel"><p class="lead">{e(p["summary"][lang])}</p>{figure}'
             f'<div class="sheet-body"><div class="sheet-main">{main}</div>'
             f'<aside class="sheet-rail"><dl class="spec stacked">{rail}</dl></aside></div></article>')
    return "sheet", column, panel


def about(lang: str, full: bool):
    """`full` assumes the photo, the title line, the chosen technologies and the résumé exist."""
    t = T[lang]
    items = []
    if full:
        items.append(item(t["resume_dl"], "[PDF]", selected=True))
    items.append(item(t["contact"], selected=not full))
    items.append(item(t["back_menu"], back=True))
    column = f'<h1>{t["about"]}</h1>{menu(items, t["about"])}'

    photo = f'<span class="photo missing">{t["m_photo"]}</span>' if full else ""
    role = f'<p class="todo">{t["m_role"]}</p>' if full else ""
    who = (f'<div class="who{"" if full else " no-photo"}">{photo}'
           f'<div><h2 class="name">{e(PROFILE["name"])}</h2>{role}</div>'
           f'<p class="lead todo bio">{t["m_bio"]}</p></div>')
    facts = "".join(f'<div><dt>{e(f["label"][lang])}</dt><dd class="todo">{e(marker)}</dd></div>'
                    for f, marker in zip(PROFILE["facts"], t["m_facts"]))
    skills = section(t["skills"], f'<p class="todo">{t["m_skills"]}</p>') if full else ""
    career = ""
    for cid in company_order():
        c = COMPANIES[cid]
        career += (f'<li><span class="what">{e(c["name"])}</span><span class="role">{e(c["role"][lang])}</span>'
                   f'<span class="when">{e(period(c["start"], c["end"], t["now"]))}</span></li>')
    panel = (f'<article class="panel sheet-panel">{who}<dl class="facts">{facts}</dl>{skills}'
             f'{section(t["career"], f"<ul class=career>{career}</ul>")}</article>')
    return "sheet", column, panel


def contact(lang: str, full: bool):
    """`full` adds the résumé; the other state is today's profile (X is there, the résumé is not)."""
    t = T[lang]
    channels = [
        ("email", PROFILE["email"], t["email"]),
        ("linkedin", display_url(PROFILE["linkedin"]), t["linkedin"]),
        ("github", display_url(PROFILE["github"]), t["github"]),
    ]
    if PROFILE.get("x"):
        channels.append(("x", display_url(PROFILE["x"]), t["x"]))
    if full:
        channels.append(("resume", t["m_resume"], t["resume"]))
    items = [item(label, selected=i == 0) for i, (_, _, label) in enumerate(channels)]
    items.append(item(t["back_menu"], back=True))
    column = f'<h1>{t["contact"]}</h1>{menu(items, t["contact"])}'
    rows = ""
    for i, (key, value, label) in enumerate(channels):
        short = t["x_short"] if key == "x" else label
        on = ' class="on"' if i == 0 else ""
        if key == "resume":
            where = f'<span class="where todo">{e(value)}</span>'
        else:
            where = (f'<span class="where only-desktop">{e(value)}</span>'
                     f'<a class="where only-phone" href="#">{e(value)}</a>')
        rows += f'<li{on}><span class="what">{e(short)}</span>{where}<span class="note">{e(t[key + "_note"])}</span></li>'
    panel = (f'<article class="panel card"><h2 class="name">{e(PROFILE["name"])}</h2>'
             f'<ul class="channels">{rows}</ul>{hint(t)}</article>')
    return "cards", column, panel


# ───────────────────────── page shell ─────────────────────────

SHELL = """<!doctype html>
<html lang="{html_lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Saira+Condensed:wght@700&family=Saira+Semi+Condensed:wght@500;600&family=Saira:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../mock.css?v={version}">
</head>
<body>
<div class="scene" aria-hidden="true"><img src="../../../../src/assets/backgrounds/datacenter.png" alt=""><div class="shade"></div></div>
<div class="screen {kind}">
<nav class="language" aria-label="Language"><a href="#"{en_cur}>EN</a><span aria-hidden="true">/</span><a href="#"{pt_cur}>PT</a></nav>
<main>
<div class="column"><div class="column-in">{column}</div></div>
<div class="panel-area">{panel}</div>
</main>
<footer class="hints"><span><kbd>↑↓</kbd>{navigate}</span><span><kbd>Enter</kbd>{select}</span><span><kbd>Esc</kbd>{back}</span></footer>
</div>
</body>
</html>
"""

# name, builder, whole-page desktop screenshot too
STATES = [
    ("experience-full", lambda l: experience(l, "idealizer"), False),
    ("experience-empty", lambda l: experience(l, "mkom"), False),
    ("company-full", lambda l: company(l, "idealizer", "psicoid"), False),
    ("company-empty", lambda l: company(l, "mkom", None), False),
    ("side-projects-full", lambda l: side_projects(l, "revyou"), False),
    ("side-projects-empty", lambda l: side_projects(l, "betty"), False),
    ("project-full", lambda l: project(l, "psicoid", proposed=True), True),
    ("project-empty", lambda l: project(l, "betty"), True),
    ("project-app", lambda l: project(l, "revyou-app", screens=True), True),
    ("about-full", lambda l: about(l, full=True), True),
    ("about-empty", lambda l: about(l, full=False), True),
    ("contact-full", lambda l: contact(l, full=True), False),
    ("contact-empty", lambda l: contact(l, full=False), False),
]


# The stylesheet link carries a short hash, so a browser never shows a page with a stale copy of it.
VERSION = hashlib.sha1((HERE / "mock.css").read_bytes()).hexdigest()[:8]


def main() -> None:
    PAGES.mkdir(exist_ok=True)
    manifest = []
    for lang in ("pt", "en"):
        t = T[lang]
        for name, build, long in STATES:
            kind, column, panel = build(lang)
            page = SHELL.format(
                html_lang=t["html"], title=f"{name} ({lang})", kind=kind, column=column, panel=panel,
                en_cur=' aria-current="true"' if lang == "en" else "",
                pt_cur=' aria-current="true"' if lang == "pt" else "",
                navigate=t["navigate"], select=t["select"], back=t["back"],
                version=VERSION,
            )
            file = f"{lang}-{name}"
            (PAGES / f"{file}.html").write_text(page, encoding="utf-8", newline="\n")
            manifest.append({"name": file, "lang": lang, "state": name, "long": long})
    (PAGES / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(manifest)} pages written to {PAGES.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
