"""Build BMVC 2026 metadata from official proceedings and schedule pages."""

import argparse
import json
import re
import time
from collections import Counter
from pathlib import Path
from urllib.request import urlopen

from bs4 import BeautifulSoup


BASE = "https://bmvc2026.bmva.org/"
DAYS = ["monday", "tuesday", "wednesday", "thursday"]


def check(condition, message):
    if not condition:
        raise ValueError(message)


def load(url):
    with urlopen(url, timeout=45) as response:
        check(response.headers.get_content_type() == "text/html", url)
        return BeautifulSoup(response.read().decode("utf-8"), "html.parser")


def clean(value):
    return " ".join(value.split())


def text(node):
    return clean(node.get_text(" ", strip=True))


def title_text(title):
    # Convert the six math-formatting snippets in the published titles.
    return (title.replace(r"$^2$", "²").replace(r"$^3$", "³")
            .replace(r"$\texttt{3D-MRL}$", "3D-MRL")
            .replace(r"$\!\times\!$", "×").replace(r"$\text{DA}^2$", "DA²"))


def parse_listing(path):
    soup = load(BASE + path)
    records = {}
    for row in soup.select("table tbody tr"):
        id_cell, metadata = row.select("td")
        paper_id = text(id_cell)
        title, authors, label = map(clean, metadata.stripped_strings)
        check(paper_id.isdigit() and paper_id not in records, paper_id)
        slug = f"paper_{int(paper_id):05d}"
        expected = f"https://www.bmva.org/bmvc/2026/proceedings/papers/{slug}.html"
        check(label == "Paper Page" and metadata.select_one("a")["href"] == expected, paper_id)
        # The association's links forward via JavaScript. Link directly to the HTML landing pages.
        records[paper_id] = {
            "id": paper_id,
            "title": title_text(title),
            "authors": re.split(", | and ", authors),
            "url": BASE + f"proceedings/papers/{slug}/",
        }
    return records


def slots(event, kind, start, end):
    if kind == "Poster":
        for row in event.select("table.responsive-table tr"):
            number, _, authors = row.select("td")
            # Some entries show a poster position before the actual paper ID.
            paper_id = text(number).split(":")[-1].strip()
            yield paper_id, text(authors), start, end
        return

    talks = []
    for talk in event.select(".oralcell"):
        row = talk.find_parent("tr")
        paper_id = text(row.select_one("td.tdoral"))
        authors = text(talk.select("div")[1])
        slot = text(row.select("th")[-1]).zfill(5)
        talks.append((paper_id, authors, slot))
    check(talks and talks[0][2] == start, "Unexpected oral start")
    for i, (paper_id, authors, slot) in enumerate(talks):
        finish = talks[i + 1][2] if i + 1 < len(talks) else end
        yield paper_id, authors, slot, finish


def add_schedule(papers):
    for day, weekday in enumerate(DAYS, 23):
        soup = load(BASE + f"programme/{weekday}/")
        check(weekday.capitalize() in text(soup.title) and str(day) in text(soup.title), weekday)
        for heading in soup.select(".tableevent summary.oral, .tableevent summary.poster"):
            event = heading.find_parent("details")
            name, hours = (text(el) for el in heading.select("div"))
            start, end = [s.strip().zfill(5) for s in hours.split("-")]
            match = re.fullmatch(r"(Oral|Poster) Session (\d+): (.+)", name)
            check(match, name)
            kind, number, topic = match.groups()
            room = text(event.select_one(".loc")).removeprefix("Location: ")
            for paper_id, authors, begin, finish in slots(event, kind, start, end):
                check(paper_id in papers and "type" not in papers[paper_id], paper_id)
                check(start <= begin < finish <= end, paper_id)
                paper = papers[paper_id]
                # The third author of 1070 is formatted differently in the two sources.
                if paper_id != "1070":
                    check(", ".join(paper["authors"]) == authors, f"Author mismatch {paper_id}")
                paper.update({
                    "session": f"{kind} {number} · {topic}",
                    "code": kind[0] + number,
                    "date": f"2026-11-{day}",
                    "time": f"{begin}–{finish}",
                    "room": room,
                    "type": kind,
                })


def verify_pages(records):
    for paper in records:
        page = load(paper["url"])
        check(title_text(text(page.select_one("h2"))) == paper["title"], paper["url"])
        authors = re.split(", | and ", text(page.select_one("h4")))
        check(authors == paper["authors"], paper["url"])
        time.sleep(0.2)
    print(f"Verified all {len(records)} paper pages")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-pages", action="store_true",
                        help="Also verify title and author headings on each paper landing page")
    options = parser.parse_args()
    papers = parse_listing("proceedings/")
    check(papers == parse_listing("programme/accepted_papers/"), "Public lists differ")
    check(len(papers) == len({p["title"].casefold() for p in papers.values()}) == 405,
          "Unexpected number of entries or duplicate titles")
    add_schedule(papers)
    counts = Counter(p.get("type", "Unscheduled") for p in papers.values())
    check(counts == {"Oral": 25, "Poster": 379, "Unscheduled": 1}, counts)
    check("type" not in papers["37"], "Review the schedule for paper 37")
    check(len({p["code"] for p in papers.values() if "code" in p}) == 11, "Session count")
    records = sorted(papers.values(), key=lambda p: (p.get("date", "z"),
                     p.get("time", "z"), int(p["id"])))
    if options.verify_pages:
        verify_pages(records)
    payload = json.dumps(records, ensure_ascii=False, indent=2) + "\n"
    check("\ufffd" not in payload and ".pdf" not in payload.lower(), "Unexpected content")
    Path(__file__).with_name("data.json").write_text(payload, encoding="utf-8", newline="\n")
    print(f"{len(papers)} papers, {dict(counts)}")


if __name__ == "__main__":
    main()
