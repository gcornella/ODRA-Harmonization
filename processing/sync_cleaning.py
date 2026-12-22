"""Copy the cleaning instructions next to the data, and refresh the overview page.

docs/cleaning/ holds one readable .md per dataset: citation, license, numbers before and after
cleaning, what was removed or changed, and why. That is the copy to edit, because data/ is not
in git. Keep its headings, which odra/metadata.py reads. After editing one, run

    python processing/sync_cleaning.py

It copies every file next to its _data.json and _reps.json, and rewrites the table in
docs/dataset-cleaning-instructions.md.
"""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from odra import io, metadata

PAGE = os.path.join(metadata.ROOT, "docs", "dataset-cleaning-instructions.md")
BEGIN = "<!-- table: written by processing/sync_cleaning.py -->"
END = "<!-- end of table -->"


def main():
    rows = ["| Dataset | What was removed | Shared in ODRA under |", "|---|---|---|"]
    copied = 0
    for key in metadata.datasets():
        info = metadata.cleaning(key)
        shared = info["license"]["name"] if info["license"]["shared_with_odra"] else "not shared"
        rows.append("| [%s](cleaning/%s) | %s | %s |"
                    % (key, metadata.cleaning_name(key), info["in_short"], shared))
        if os.path.exists(io.paths(key)[0]):
            shutil.copyfile(metadata.cleaning_path(key),
                            os.path.join(io.DATA_DIR, metadata.cleaning_name(key)))
            copied += 1

    with open(PAGE, encoding="utf-8") as fh:
        text = fh.read()
    before, rest = text.split(BEGIN)
    after = rest.split(END)[1]
    with open(PAGE, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(before + BEGIN + "\n\n" + "\n".join(rows) + "\n\n" + END + after)
    print("%d cleaning files copied to %s; overview page updated" % (copied, io.DATA_DIR))


if __name__ == "__main__":
    main()
