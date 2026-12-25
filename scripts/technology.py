"""Scan owned public projects. Never execute downloaded code."""
import ast
import io
import tokenize
import base64
import hashlib
import json
import os
import re
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen
from urllib.error import HTTPError

OWNER = "giridharreddygoddilla"
BASE = f"https://github.com/{OWNER}"
TITLE = "## Technology across my projects"
END = "<!-- end technology -->"
EXT = dict(zip("py sql pbix pbit pbip xlsx xls xlsm twb twbx r rmd js jsx ts tsx html css java cpp cs go rs scala sh php dax m pq".split(),
    "Python|SQL|Power BI|Power BI|Power BI|Excel|Excel|Excel|Tableau|Tableau|R|R|JavaScript|JavaScript|TypeScript|TypeScript|HTML|CSS|Java|C++|C#|Go|Rust|Scala|Shell|PHP|DAX|Power Query|Power Query".split("|")))
LIBS = {k.lower(): k for k in "Pandas NumPy Matplotlib Seaborn PySpark TensorFlow Keras SciPy statsmodels XGBoost LightGBM CatBoost SQLAlchemy FastAPI Pydantic Uvicorn React Vite Streamlit Plotly Flask Django PyTorch Polars NLTK spaCy Transformers OpenCV Lenis Requests".split()}
LIBS.update(sklearn="scikit-learn", torch="PyTorch", torchvision="PyTorch",
            psycopg2="Psycopg", psycopg="Psycopg", sqlite3="SQLite",
            cv2="OpenCV", bs4="BeautifulSoup", tailwindcss="Tailwind CSS",
            **{"framer-motion":"Framer Motion", "next":"Next.js", "mysql":"MySQL",
               "pymysql":"MySQL", "pymongo":"MongoDB", "pyspark":"PySpark"})
IGNORE = re.compile(r"(^|/)(node_modules|dist|build|vendor|venv|\.venv|site-packages|__pycache__|\.ipynb_checkpoints|coverage|\.next|\.git)(/|$)|\.min\.js$", re.I)


def fetch(path):
    raw = path.startswith("https://raw.githubusercontent.com/")
    headers = {} if raw else {"Authorization": "Bearer " + os.environ["GH_TOKEN"]}
    url = path if raw else "https://api.github.com/" + path
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers=headers), timeout=12 if raw else 40) as resp:
                data = resp.read()
                return data.decode("utf-8-sig", "replace") if raw else json.loads(data)
        except (OSError, ValueError) as err:
            if raw or attempt == 2 or isinstance(err, HTTPError) and err.code in (404, 409):
                raise
            time.sleep(3 ** attempt)


def inventory():
    result = {}
    page = 1
    while True:
        batch = fetch(f"users/{OWNER}/repos?type=owner&sort=full_name&per_page=100&page={page}")
        for r in batch:
            if not r["fork"] and not r["private"] and r["name"].lower() != OWNER:
                result[r["name"]] = (r["default_branch"], r["pushed_at"], r["size"])
        if len(batch) < 100:
            return result
        page += 1


def imports(code):
    # Ignore comments, docstrings, notebook outputs and magics.
    try:
        tree = ast.parse(code, filename="project")
    except (SyntaxError, ValueError):
        return set(re.findall(r"(?m)^\s*(?:from|import)\s+(\w+)", code))
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module.split(".")[0])
        elif isinstance(node, ast.Import):
            names.update(x.name.split(".")[0] for x in node.names)
    return names


def without_comments(source):
    # Keep SQL inside Python strings, including multiline queries.
    tokens = []
    try:
        for token in tokenize.generate_tokens(io.StringIO(source).readline):
            if token.type != tokenize.COMMENT:
                tokens.append(token)
        return tokenize.untokenize(tokens)
    except (tokenize.TokenError, SyntaxError):
        return "\n".join(line for line in source.splitlines() if not line.lstrip().startswith("#"))


def analyse(files, read):
    tech, libs = set(), set()
    docs, code = [], []
    for path in files:
        if IGNORE.search(path):
            continue
        name = path.lower().split("/")[-1]
        ext = name.rpartition(".")[2]
        if ext in EXT:
            tech.add(EXT[ext])
        if name == "dockerfile":
            tech.add("Docker")
        if name == "readme.md" and "/" not in path:
            docs.append(read(path))
        if name == "package.json":
            pkg = json.loads(read(path))
            libs.update(set(pkg.get("dependencies", {})) | set(pkg.get("devDependencies", {})))
            tech.add("Node.js")
        if ext not in ("ipynb", "py", "sql"):
            continue
        src = read(path)
        if ext == "ipynb":
            nb = json.loads(src)
            src = "\n".join("".join(c.get("source", [])) for c in nb.get("cells", [])
                            if c.get("cell_type") == "code")
            if not src.strip():
                continue
            tech.add("Jupyter")
            meta = nb.get("metadata", {})
            lang = meta.get("language_info", {}).get("name") or meta.get("kernelspec", {}).get("language", "")
            if lang.lower() == "r":
                tech.add("R")
                continue
            if "python" in lang.lower() or imports(src):
                tech.add("Python")
        if ext != "sql":
            src = without_comments(src)
            libs.update(imports(src))
        code.append(src)
    if not tech:
        return set()
    tech.update(LIBS[x] for x in libs if x in LIBS)
    src = "\n".join(code).lower()
    doc = re.split(r"(?im)^#+ .*(?:future|next steps|roadmap|planned improvements)", "\n".join(docs).lower())[0]
    doc = "\n".join(line for line in doc.splitlines() if not re.search(r"planned|optional alternative|future work", line))
    if re.search(r"\bselect\b[^;]{1,500}\bfrom\b|\bcreate\s+table\b", src):
        tech.add("SQL")
    if "TensorFlow" in tech and re.search(r"\b(?:tensorflow|tf)\.keras\b|from\s+tensorflow\s+import\s+keras\b", src):
        tech.add("Keras")
    if re.search(r"postgresql\+psycopg2?\b", src):
        tech.add("Psycopg")
    if "Psycopg" in tech or re.search(r"postgres(?:ql)?(?:\+[\w]+)?://", src) or ("SQL" in tech and "postgresql" in doc):
        tech.add("PostgreSQL")
    if "SQL" in tech and "sqlite" in doc:
        tech.add("SQLite")
    # A workbook can be a raw input to a Python or Power BI project.
    if "Excel" in tech and tech & {"Python", "Power BI", "SQL", "R", "Tableau"}:
        if not re.search(r"pivot\s*table|excel (?:dashboard|analysis|formula)|excel.{0,30}\b(vba|slicers)\b", doc):
            tech.discard("Excel")
    if "Power BI" in tech and re.search(r"\bdax\b", doc):
        tech.add("DAX")
    if tech & {"Power BI", "Excel"} and "power query" in doc:
        tech.add("Power Query")
    if tech & {"TensorFlow", "PyTorch", "Keras"} and re.search(r"lstm|dense\(|nn\.|neural network|deep learning|generative adversarial", src + doc):
        tech.add("Deep learning")
    if "Deep learning" in tech or tech & {"XGBoost", "LightGBM", "CatBoost"} or re.search(
            r"\bpyspark\.ml(?:lib)?\.|from\s+pyspark\s+import\s+ml\b|sklearn\.(cluster|linear_model|ensemble|svm|neighbors|tree|naive_bayes)|\b(kmeans|randomforestclassifier|linearregression)\(", src):
        tech.add("Machine learning")
    if tech & {"NLTK", "spaCy"} or re.search(r"tfidfvectorizer|countvectorizer|textvectorization", src) or (
            "Machine learning" in tech and re.search(r"\bnlp\b|natural language processing", doc)):
        tech.add("NLP")
    return tech


def scan(name, branch, size):
    try:
        tree = fetch(f"repos/{OWNER}/{name}/git/trees/{quote(branch, safe='')}?recursive=1")
    except HTTPError as err:
        if err.code == 409 and size == 0:
            return set()
        raise
    if tree["truncated"]:
        raise RuntimeError("Incomplete tree: " + name)
    files = {f["path"]: f["sha"] for f in tree["tree"] if f["type"] == "blob" and f.get("size") and f["mode"] != "120000"}

    def read(path):
        try:
            return fetch(f"https://raw.githubusercontent.com/{OWNER}/{name}/{quote(branch)}/{quote(path)}")
        except OSError:
            blob = fetch(f"repos/{OWNER}/{name}/git/blobs/{files[path]}")
            if blob.get("encoding") != "base64":
                raise ValueError("Missing blob data")
            return base64.b64decode(blob["content"]).decode("utf-8-sig", "replace")

    return analyse(files, read)

HEADER = '''<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="656" viewBox="0 0 1160 656" role="img" aria-labelledby="t">
<title id="t">Technology use across {n} public projects</title>
<defs>
<linearGradient id="g0"><stop stop-color="#0099aa"/><stop offset="1" stop-color="#51ffce"/></linearGradient><linearGradient id="g1"><stop stop-color="#546fff"/><stop offset="1" stop-color="#80ceff"/></linearGradient>
<pattern id="p" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1" fill="#286078" opacity=".35"/></pattern></defs>
<rect width="1160" height="656" rx="26" fill="#071a2c"/><rect width="1160" height="656" rx="26" fill="url(#p)"/>
<g font-family="DejaVu Sans, sans-serif" fill="#f2fbff">
<text x="40" y="65" font-size="36" font-weight="bold">Technology across my projects</text>
<text x="1116" y="61" text-anchor="end" font-size="20" fill="#68f7d9">{n} projects  •  {len(rows)} tools &amp; methods</text>
<path d="M40 98H1120 M580 126V574 M40 590H1120" stroke="#24445e"/>
'''


def render(projects, key):
    n = len(projects)
    if not n:
        raise RuntimeError("No projects detected")
    usage = defaultdict(list)
    for repo, tags in sorted(projects.items()):
        for tag in tags:
            usage[tag].append(repo)
    rows = sorted(usage, key=lambda t: (-len(usage[t]), t))
    pct = lambda t: f"{100 * len(usage[t]) / n:.1f}".removesuffix(".0") + "%"
    svg = HEADER.replace("{n}", str(n)).replace("{len(rows)}", str(len(rows)))
    groups = [[], []]
    for tag in rows:
        groups[int(tag in {"SQL", "PostgreSQL", "Power BI", "Excel", "DAX", "SQLite", "PySpark", "Power Query", "Tableau", "MySQL", "MongoDB"})].append(tag)
    for i, title in enumerate(["ANALYSIS &amp; DEVELOPMENT", "DATABASES, BI &amp; PROCESSING"]):
        color = ["#68f7d9", "#80ceff"][i]
        svg += f'<g transform="translate({40+576*i},0)"><text y="145" font-weight="bold" font-size="18" letter-spacing="2" fill="{color}">{title}</text>'
        show = groups[i][:8]
        if i and "PySpark" in groups[i] and "PySpark" not in show:
            show[-1] = "PySpark"
        for j, tag in enumerate(show):
            width = 219 * len(usage[tag]) / n
            svg += f'''<g transform="translate(0,{190+51*j})"><text y="7" font-size="20">{tag}</text>
<rect x="190" y="-7" width="219" height="14" rx="7" fill="#19364c"/>
<rect x="190" y="-7" width="{width:.3f}" height="14" rx="7" fill="url(#g{i})"/>
<text x="502" y="7" text-anchor="end" font-size="20" font-weight="bold">{pct(tag)}</text></g>'''
        svg += "</g>"
    svg += '<text x="40" y="630" font-size="19" fill="#b5ccdf">Share of public projects using each technology   •   Categories overlap</text></g></svg>\n'
    date = datetime.now(timezone.utc).strftime("%d %b %Y")
    md = f"""{TITLE}

![Technology usage across {n} public projects](https://raw.githubusercontent.com/{OWNER}/{OWNER}/main/assets/technology-usage.svg?v={key})

**{n} projects** · {len(rows)} tools and methods · Updated {date} UTC · [Refresh history]({BASE}/{OWNER}/actions/workflows/technology.yml)

<details>
<summary>See percentages and supporting repositories</summary>

Each tool counts once per project. Percentages overlap and measure project coverage, not skill or code volume. The scan checks default branches of my public, non-fork repositories for recognised project files, excluding this profile. It uses file formats, imports, notebook code, package declarations and selected documentation clues. Detection is approximate. [How the scan works]({BASE}/{OWNER}/blob/main/scripts/README.md)

| Technology or method | Projects | Share | Project links |
| :--- | ---: | ---: | :--- |
"""
    for t in rows:
        links = " · ".join(f"[{repo}]({BASE}/{repo})" for repo in usage[t])
        md += f"| {t} | {len(usage[t])}/{n} | {pct(t)} | {links} |\n"
    return svg, md + "\n</details>\n" + END


def main():
    readme = Path("README.md")
    before, marker, rest = readme.read_text().partition(TITLE)
    if not marker or (END not in rest and not rest.rstrip().endswith("</details>")):
        raise RuntimeError("Check README section boundaries")
    repos = inventory()
    key = hashlib.sha256(json.dumps(repos, sort_keys=True).encode() + Path(__file__).read_bytes()).hexdigest()[:20]
    if f"?v={key})" in rest and os.getenv("GITHUB_EVENT_NAME") == "schedule":
        print("Public inventory unchanged")
        return
    cache_path = Path(".github/technology-cache.json")
    version = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    old = {}
    if cache_path.exists() and os.getenv("GITHUB_EVENT_NAME") == "schedule":
        cached = json.loads(cache_path.read_text())
        if cached.get("version") == version:
            old = cached["repositories"]
    fresh = {}
    projects = {}
    for name, (branch, pushed, size) in sorted(repos.items()):
        stamp = [branch, pushed, size]
        entry = old.get(name, {})
        tags = (set(entry["tags"]) if entry.get("stamp") == stamp
                else scan(name, branch, size))
        fresh[name] = {"stamp": stamp, "tags": sorted(tags)}
        print(name, sorted(tags), flush=True)
        if tags:
            projects[name] = tags
    if inventory() != repos:
        raise RuntimeError("Projects changed during scan. Retry next run.")
    svg, section = render(projects, key)
    cache_path.parent.mkdir(exist_ok=True)
    cache_path.write_text(json.dumps({"version": version, "repositories": fresh},
                                     indent=2, sort_keys=True) + "\n")
    Path("assets/technology-usage.svg").write_text(svg)
    readme.write_text(before + section + (rest.partition(END)[2] or "\n"))


if __name__ == "__main__":
    main()
