#!/usr/bin/env python3
"""Move Markdown tables and standalone images into a numbered report appendix.

The main narrative receives stable links to each item. Existing appendix material
is preserved. No evidence is deleted or truncated.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

APPENDIX_HEADING = "# Appendices and supporting evidence"
TABLE_SEPARATOR = re.compile(r"^\|(?:\s*:?-+:?\s*\|)+\s*$")
IMAGE_LINE = re.compile(r"^!\[(.*?)\]\((.*?)\)(.*)$")


def is_table_start(lines: list[str], index: int) -> bool:
    return (
        index + 1 < len(lines)
        and lines[index].startswith("|")
        and TABLE_SEPARATOR.match(lines[index + 1]) is not None
    )


def extract_assets(markdown: str) -> tuple[str, list[tuple[str, str, str]]]:
    lines = markdown.splitlines()
    try:
        appendix_at = next(i for i, line in enumerate(lines) if line.strip() == APPENDIX_HEADING)
    except StopIteration as exc:
        raise SystemExit(f"Required appendix heading not found: {APPENDIX_HEADING}") from exc

    body = lines[:appendix_at]
    appendix = lines[appendix_at:]
    rewritten: list[str] = []
    assets: list[tuple[str, str, str]] = []
    heading = "Project report"
    table_no = 0
    figure_no = 0
    in_fence = False
    fence_marker = ""

    i = 0
    while i < len(body):
        line = body[i]
        fence = re.match(r"^\s*(\`\`\`+|~~~+)", line)
        if fence:
            marker = fence.group(1)
            if not in_fence:
                in_fence, fence_marker = True, marker[0]
            elif marker[0] == fence_marker:
                in_fence = False
            rewritten.append(line)
            i += 1
            continue

        if not in_fence:
            if re.match(r"^#{1,6}\s+", line):
                heading = re.sub(r"^#{1,6}\s+", "", line).strip()

            image_match = IMAGE_LINE.match(line.strip())
            if image_match:
                figure_no += 1
                anchor = f"appendix-figure-a{figure_no}"
                alt, target, attrs = image_match.groups()
                caption = alt.strip() or f"Supporting figure from {heading}"
                assets.append(("figure", anchor, f"### Figure A{figure_no}: {caption} {{#{anchor}}}\n\n![{alt}]({target}){attrs}"))
                rewritten.append(f"Supporting visual: [Appendix Figure A{figure_no}](#{anchor}).")
                i += 1
                continue

            if is_table_start(body, i):
                table_no += 1
                anchor = f"appendix-table-a{table_no}"
                j = i + 2
                while j < len(body) and body[j].startswith("|"):
                    j += 1
                table_lines = body[i:j]
                caption = f"Supporting table from {heading}"
                assets.append(("table", anchor, f"### Table A{table_no}: {caption} {{#{anchor}}}\n\n" + "\n".join(table_lines)))
                rewritten.append(f"Supporting detail: [Appendix Table A{table_no}](#{anchor}).")
                i = j
                continue

        rewritten.append(line)
        i += 1

    if not assets:
        raise SystemExit("No Markdown tables or standalone images were found in the main report.")

    table_assets = [item[2] for item in assets if item[0] == "table"]
    figure_assets = [item[2] for item in assets if item[0] == "figure"]
    appendix_text = "\n".join(appendix).rstrip()
    appendix_text += "\n\n## Tables and figures\n\n"
    if table_assets:
        appendix_text += "\n\n".join(table_assets) + "\n\n"
    if figure_assets:
        appendix_text += "\n\n".join(figure_assets) + "\n"

    result = "\n".join(rewritten).rstrip() + "\n\n" + appendix_text
    return result, assets



SECTION_LIMITS = {
    "1. Introduction and project summary": 400,
    "2. Project charter (part a)": 650,
    "3. Stakeholders, engagement and roles (part b)": 550,
    "4. WBS, schedule and budget (part c)": 850,
    "5. Risk, communication and quality (part d)": 650,
    "Section (e): Execution and control": 1500,
    "Section (f): Closing": 650,
    "Section (g): Defence": 1100,
}


def check_section_word_limits(lines: list[str]) -> None:
    """Report narrative word counts; warn rather than silently deleting content."""
    counts = {title: 0 for title in SECTION_LIMITS}
    current: str | None = None
    in_fence = False
    for line in lines:
        fence = re.match(r"^\s*(\`\`\`+|~~~+)", line)
        if fence:
            in_fence = not in_fence
            continue
        if in_fence:
            continue

        heading_match = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line)
        if heading_match:
            level, title = len(heading_match.group(1)), heading_match.group(2).strip()
            if level == 1:
                current = title if title in counts else None
            elif level == 2 and title in counts:
                current = title
            elif level == 2 and current not in {
                "Section (e): Execution and control",
                "Section (f): Closing",
                "Section (g): Defence",
            }:
                current = None
            continue

        if current:
            counts[current] += len(re.findall(r"\b[\w’'-]+\b", line, flags=re.UNICODE))

    for title, limit in SECTION_LIMITS.items():
        count = counts[title]
        status = "OK" if count <= limit else "OVER"
        print(f"SECTION WORDS [{status}]: {title}: {count}/{limit}")
        if count > limit:
            print(
                f"WARNING: condense this section by at least {count - limit} words; "
                "content is not automatically deleted."
            )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--main-only", action="store_true",
                        help="write only the narrative before the appendices")
    args = parser.parse_args()

    source = args.source.read_text(encoding="utf-8")
    transformed, assets = extract_assets(source)
    check_section_word_limits(transformed.splitlines())
    if args.main_only:
        transformed = transformed.split(APPENDIX_HEADING, 1)[0].rstrip() + "\n"

    args.destination.parent.mkdir(parents=True, exist_ok=True)
    args.destination.write_text(transformed, encoding="utf-8")
    table_count = sum(kind == "table" for kind, _, _ in assets)
    figure_count = sum(kind == "figure" for kind, _, _ in assets)
    print(f"Moved {table_count} tables and {figure_count} figures to the appendix.")
    print(f"Wrote {args.destination}")


if __name__ == "__main__":
    main()
