"""
Clickable prototype of the inner screens: today's site and three proposals, switchable on one page.

    python -I design/mockups/rich-content/prototype_build.py

Reads the real content from src/content/ and writes:
- prototype.html            a full page, to open from this folder (assets/ beside it)
- <out>/index.html + assets  the same page as a fragment, in the shape the Artifact tool publishes

The few fields the content does not have yet (platforms, the three screenshots, the technologies
named in a company's own summary) are declared below with the sentence they come from.
"""

import json
import sys
from pathlib import Path

import yaml
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CONTENT = ROOT / "src" / "content"
NOW = "atual"


def load(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def period(start, end) -> str:
    return str(start) if start == end else f"{start} – {end if end is not None else NOW}"


PROFILE = load(CONTENT / "profile.yaml")
COMPANIES = {p.stem: load(p) for p in (CONTENT / "companies").glob("*.yaml")}
PROJECTS = {p.stem: load(p) for p in (CONTENT / "projects").glob("*.yaml")}
INF = float("inf")
MODE = {"remote": "Remoto", "hybrid": "Híbrido", "onsite": "Presencial"}

# Proposed `platforms`, from each project's own summary or result text. One glyph per kind of device.
PLATFORMS = {
    "psicoid": [("phone", "iOS, Android"), ("globe", "Web")],
    "revyou": [("phone", "iOS, Android"), ("globe", "Web")],
    "revyou-app": [("phone", "iOS, Android")],
    "sipcurve": [("phone", "iPhone"), ("watch", "Apple Watch"), ("monitor", "Mac, Apple Vision")],
    "stake-mate": [("globe", "Web"), ("chat", "Telegram")],
    "betty": [("monitor", "Windows")],
}

# The three real screenshots (the `cover` field exists; the files are not in src/content yet).
COVERS = {
    "psicoid": {"src": "psicoid.jpg", "tone": "light", "alt": "Página inicial do PsicoID", "caption": "Página inicial do PsicoID."},
    "revyou": {"src": "revyou.jpg", "tone": "dark", "alt": "Página inicial do Revyou", "caption": "Página inicial do Revyou."},
    "stake-mate": {"src": "stakemate.jpg", "tone": "dark", "alt": "Página inicial do Stake Mate", "caption": "Página inicial do Stake Mate."},
}

# Proposed `company.stack` (used by proposal C only): the technologies each summary itself names.
COMPANY_STACK = {
    "mkom": ["Node.js", "Apache Kafka"],
    "quikdev": ["TypeScript", "NestJS", "AWS (S3, SES, CloudWatch)", "Swagger"],
    "compasso": ["Java", "Spring Boot", "React"],
}


def project_end(p: dict) -> float:
    if "end" not in p:
        return p["year"]
    return p["end"] if p["end"] is not None else INF


def projects_of(company) -> list[str]:
    ids = [k for k, p in PROJECTS.items() if p.get("company") == company]
    return sorted(ids, key=lambda k: (-project_end(PROJECTS[k]), -PROJECTS[k]["year"]))


def data() -> dict:
    order = sorted(COMPANIES, key=lambda c: (-(COMPANIES[c]["end"] or INF), -COMPANIES[c]["start"]))
    companies = []
    for cid in order:
        c = COMPANIES[cid]
        companies.append({
            "id": cid, "name": c["name"], "role": c["role"]["pt"], "start": c["start"], "end": c["end"],
            "period": period(c["start"], c["end"]), "mode": MODE.get(c.get("workMode"), ""),
            "summary": c["summary"]["pt"], "projects": projects_of(cid), "stack": COMPANY_STACK.get(cid, []),
        })
    projects = {}
    for slug, p in PROJECTS.items():
        projects[slug] = {
            "name": p["name"], "company": p.get("company"),
            "period": period(p["year"], p["year"] if "end" not in p else p["end"]),
            "stack": p.get("stack", []), "openSource": bool(p.get("openSource")),
            "repo": p.get("repo"), "demo": p.get("demo"),
            "summary": p["summary"]["pt"], "problem": p["problem"]["pt"],
            "solution": p["solution"]["pt"], "result": p["result"]["pt"],
            "platforms": [{"icon": i, "label": l} for i, l in PLATFORMS[slug]],
            "cover": COVERS.get(slug),
        }
    profile = {
        "name": PROFILE["name"], "email": PROFILE["email"], "linkedin": PROFILE["linkedin"],
        "github": PROFILE["github"], "x": PROFILE.get("x"),
        "facts": [f["label"]["pt"] for f in PROFILE["facts"]],
    }
    return {"companies": companies, "projects": projects, "side": projects_of(None), "profile": profile}


def main() -> None:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    template = (HERE / "prototype.template.html").read_text(encoding="utf-8")
    page = template.replace("/*DATA*/null", json.dumps(data(), ensure_ascii=False))

    scene = HERE / "assets" / "datacenter.jpg"
    if not scene.exists():
        image = Image.open(ROOT / "src" / "assets" / "backgrounds" / "datacenter.png").convert("RGB")
        image.resize((1600, 900), Image.LANCZOS).save(scene, quality=84)

    full = ('<!doctype html>\n<html lang="pt-BR">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n</head>\n<body>\n'
            + page + "\n</body>\n</html>\n")
    (HERE / "prototype.html").write_text(full, encoding="utf-8", newline="\n")
    print("prototype.html written")

    if out:
        (out / "assets").mkdir(parents=True, exist_ok=True)
        (out / "index.html").write_text(page, encoding="utf-8", newline="\n")
        for name in ("datacenter.jpg", "psicoid.jpg", "revyou.jpg", "stakemate.jpg"):
            (out / "assets" / name).write_bytes((HERE / "assets" / name).read_bytes())
        print(f"artifact files written to {out}")


if __name__ == "__main__":
    main()
