"""Fill in the GitHub username and the Zenodo DOI everywhere they are still placeholders.

Five files carry a placeholder that cannot be known until the repository and the Zenodo
record exist. Editing them by hand is easy to get half-right, so this does all of them at
once and reports what it changed.

    python processing/set_links.py --user your-github-username
    python processing/set_links.py --user your-github-username --doi 10.5281/zenodo.1234567

The DOI is optional: run it with --user now, and again with --doi once the record is
reserved. Running it twice is safe, and it never touches a file it has nothing to change.
"""
import argparse
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Every spelling of the username placeholder that appears in the tree.
USER_PATTERNS = [r"\[USER\]", r"<user>", r"(?<![A-Za-z0-9_])USER(?![A-Za-z0-9_])"]

FILES = ["README.md", "CITATION.cff", "site/index.html", "site/README.md",
         "zenodo/zenodo_template.json", "docs/dataset-cleaning-instructions.md"]

DOI_PATTERNS = [r"\[DOI of the ODRA (?:paper|record)\]", r"\[ZENODO_DOI\]",
                r"10\.5281/zenodo\.XXXXXXX"]


def substitute(path, user, doi):
    """Rewrite one file, returning how many replacements were made."""
    full = os.path.join(ROOT, path)
    if not os.path.exists(full):
        return 0
    before = io.open(full, encoding="utf-8").read()
    text, n = before, 0
    for pat in USER_PATTERNS:
        text, k = re.subn(pat, user, text)
        n += k
    if doi:
        for pat in DOI_PATTERNS:
            text, k = re.subn(pat, doi, text)
            n += k
        # The README's "not yet published" line becomes a real link once a DOI exists.
        text, k = re.subn(r"_The Zenodo record is not published yet[^_]*_",
                          "https://doi.org/%s" % doi, text)
        n += k
    if n:
        io.open(full, "w", encoding="utf-8", newline="").write(text)
    return n


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--user", required=True, help="your GitHub username or organisation")
    ap.add_argument("--doi", help="the Zenodo DOI, e.g. 10.5281/zenodo.1234567")
    args = ap.parse_args()

    if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?", args.user):
        sys.exit("That does not look like a GitHub username: %r" % args.user)
    if args.doi and not args.doi.startswith("10."):
        sys.exit("A DOI starts with '10.', not a URL. Got %r" % args.doi)

    total = 0
    for path in FILES:
        n = substitute(path, args.user, args.doi)
        total += n
        print("  %-40s %s" % (path, "%d replaced" % n if n else "nothing to change"))

    print("\n%d placeholder%s filled." % (total, "" if total == 1 else "s"))
    print("Pages will serve at https://%s.github.io/ODRA-Harmonization/" % args.user)
    if not args.doi:
        print("Run again with --doi once the Zenodo record is reserved.")

    # Anything still bracketed is a placeholder this script does not know about.
    left = []
    for path in FILES:
        full = os.path.join(ROOT, path)
        if not os.path.exists(full):
            continue
        for i, line in enumerate(io.open(full, encoding="utf-8"), 1):
            if re.search(r"\[(USER|DOI|Given names|Surname|Institution|0000-)", line):
                left.append("  %s:%d  %s" % (path, i, line.strip()[:90]))
    if left:
        print("\nStill to fill in by hand:")
        print("\n".join(left))


if __name__ == "__main__":
    main()
