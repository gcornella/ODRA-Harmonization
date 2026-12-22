"""Put the link to the data in the README, the citation file and the web page, and the link to the
paper in the web page.

    python processing/set_links.py --doi 10.1234/example.5678
    python processing/set_links.py --doi none
    python processing/set_links.py --paper https://doi.org/10.1038/s41597-000-00000-0

Until the data are public the README says so and the button of the page shows "coming soon".
`--doi none` goes back to that. Running it twice is safe, and running it with another DOI or link
replaces the first one.
"""
import argparse
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

README = re.compile(r"(?<=<!-- data link: written by processing/set_links\.py -->\n).*?"
                    r"(?=\n<!-- end of data link -->)", re.S)
PUBLIC = """**Download the data from the [ODRA record on Zenodo](https://doi.org/%s).** All 26 datasets can be
explored on the [ODRA page](https://gcornella.github.io/ODRA-Harmonization/) before downloading
anything."""
NOT_PUBLIC = """**The ODRA files are not public yet.** They will be released after the paper has been reviewed,
and the link will be added here. Until then, you can explore all 26 datasets on the
[ODRA page](https://gcornella.github.io/ODRA-Harmonization/), read what was changed in each one in
[docs/cleaning/](docs/cleaning/), and make the files of 15 datasets yourself with the scripts in
[Rebuilding a dataset](#rebuilding-a-dataset)."""
CITATION = re.compile(r"^(?:doi: .*\n)?(?=repository-code:)", re.M)
DATASET_BUTTON = re.compile(r'(?<=^  dataset: )".*"(?=,$)', re.M)
PAPER_BUTTON = re.compile(r'(?<=^  paper: )".*"(?=,$)', re.M)


def put(name, pattern, text, before):
    after, n = pattern.subn(lambda _: text, before, count=1)
    if not n:
        sys.exit("%s: found no place for the link" % name)
    return after


def readme(before, doi):
    """The text of README.md with the link to the data, or without it when doi is None."""
    return put("README.md", README, PUBLIC % doi if doi else NOT_PUBLIC, before)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--doi", help="the DOI of the data, or none to take the link out")
    ap.add_argument("--paper", help="the link to the paper, e.g. https://doi.org/10.1038/...")
    ap.add_argument("--root", default=ROOT, help=argparse.SUPPRESS)
    args = ap.parse_args()
    if not (args.doi or args.paper):
        ap.error("give --doi, --paper or both")
    if args.doi and args.doi != "none" and not re.fullmatch(r"10\.\d{4,}/[^\s\"\\]+", args.doi):
        sys.exit("A DOI looks like 10.1234/example.5678, not a link. Got %r" % args.doi)
    if args.paper and not re.fullmatch(r"https://[^\s\"\\]+", args.paper):
        sys.exit("The paper link must start with https://. Got %r" % args.paper)

    links = os.path.join("site", "links.js")
    jobs = []
    if args.doi:
        doi = None if args.doi == "none" else args.doi
        jobs += [("README.md", lambda s: readme(s, doi)),
                 ("CITATION.cff", lambda s: put("CITATION.cff", CITATION,
                                                "doi: %s\n" % doi if doi else "", s)),
                 (links, lambda s: put(links, DATASET_BUTTON,
                                       '"https://doi.org/%s"' % doi if doi else '""', s))]
    if args.paper:
        jobs.append((links, lambda s: put(links, PAPER_BUTTON, '"%s"' % args.paper, s)))
    for name, change in jobs:
        path = os.path.join(args.root, name)
        with open(path, encoding="utf-8") as fh:
            before = fh.read()
        after = change(before)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(after)
        print("%-16s %s" % (name, "changed" if after != before else "already so"))


if __name__ == "__main__":
    main()
