"""Word version of the proposal: converts proposal/main.tex with pandoc, APA 7 citations
(apa.csl from the Citation Style Language project) and the same references.bib.

Output: handover/Capstone Proposal - Emmanuel Adutwum.docx
Run from the repository root, after make_assets.py:
    .venv/bin/python proposal/make_word.py
"""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "proposal"
OUT = ROOT / "handover" / "Capstone Proposal - Emmanuel Adutwum.docx"


def main():
    tex = (P / "main.tex").read_text()
    # PNG copies of the PDF figures (Word cannot show PDF images).
    for f in (P / "figures").glob("*.pdf"):
        subprocess.run(["pdftoppm", "-r", "220", "-png", "-singlefile", str(f), str(f.with_suffix(""))], check=True)
    tex = re.sub(r"figures/(\w+)\.pdf", r"figures/\1.png", tex)
    # pandoc reads plain tabular better than tabularx; inline \input files.
    tex = re.sub(r"\\input\{(tables/[\w.]+)\}", lambda m: (P / m.group(1)).read_text(), tex)

    def plain_tab(m):
        spec = m.group(1)
        n = len(re.findall(r"[LXlcrp]|P\{", spec)) - spec.count("p{") * 0
        n = len(re.findall(r"P\{[^}]*\}|p\{[^}]*\}|[LXlcr]", spec))
        return "\\begin{tabular}{" + "l" * n + "}"
    tex = re.sub(r"\\begin\{tabularx\}\{\\textwidth\}\{((?:[^{}]|\{[^{}]*\})*)\}", plain_tab, tex)
    tex = tex.replace("\\end{tabularx}", "\\end{tabular}")
    tex = re.sub(r"\\shortstack\{([^}]*)\}", lambda m: m.group(1).replace("\\\\", " "), tex)
    title = re.search(r"\\title\[[^\]]*\]\{(.+?)\}\n", tex).group(1)
    abstract = re.search(r"\\abstract\{(.+?)\}\n", tex, re.S).group(1)
    keywords = re.search(r"\\keywords\{(.+?)\}", tex).group(1)
    body = tex[tex.index("\\maketitle") + len("\\maketitle"):tex.index("\\bibliography{references}")]
    body = body.replace("\\backmatter", "").replace("\\bmhead{Acknowledgements}", "\\section*{Acknowledgements}")
    body = re.sub(r"\\section\{", r"\\section{", body)
    head = ("\\documentclass{article}\n\\usepackage{graphicx,booktabs,tabularx,amsmath}\n\\begin{document}\n"
            f"\\title{{{title}}}\n\\author{{Emmanuel Adutwum\\\\ Social and Behavioral Sciences, Soka University of America\\\\ "
            "Capstone 390 Proposal. Mentor: Professor Diya Mazumder}\n\\date{December 2026}\n\\maketitle\n"
            f"\\begin{{abstract}}\n{abstract}\n\n\\textbf{{Keywords:}} {keywords}\n\\end{{abstract}}\n")
    tail = "\n\\end{document}\n"
    src = P / "_word.tex"
    src.write_text(head + body + tail)
    subprocess.run(["pandoc", src.name, "-o", str(OUT), "--citeproc", "--bibliography=references.bib",
                    "--csl=apa.csl", "--resource-path=.", "-M", "link-citations=true",
                    "-M", "reference-section-title=References"], cwd=P, check=True)
    src.unlink()
    print("wrote", OUT.name)


if __name__ == "__main__":
    main()
