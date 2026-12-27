# BMVC 2026 Paper Explorer

Explore the **405 papers listed in the official proceedings** of the [37th British Machine Vision Conference](https://bmvc2026.bmva.org/), held November 23–26, 2026 in Lancaster, UK. All times are local to Lancaster (GMT). Sources were checked on December 27, 2026.

## Why the totals differ

The [conference announcement](https://bmvc2026.bmva.org/programme/accepted_papers/) reports 406 acceptances from 1,448 submissions. The [BMVA statistics table](https://www.bmva.org/bmvc/statistics/) records 404 acceptances. The conference's public accepted-paper table and [proceedings](https://bmvc2026.bmva.org/proceedings/) each list the same 405 distinct paper IDs, titles, and author lists. This explorer includes every one of those 405 entries.

The [schedule](https://bmvc2026.bmva.org/programme/programme/) is marked tentative and lists 404 paper presentations in 11 sessions. [Paper 37, Recursive Flow](https://bmvc2026.bmva.org/proceedings/papers/paper_00037/), has a proceedings entry without a matching programme slot. It remains searchable, with its presentation type, date, time, room, and session left unspecified.

| Programme day | Oral | Poster | Scheduled |
| --- | ---: | ---: | ---: |
| [November 23](https://bmvc2026.bmva.org/programme/monday/) | 5 | 127 | 132 |
| [November 24](https://bmvc2026.bmva.org/programme/tuesday/) | 10 | 127 | 137 |
| [November 25](https://bmvc2026.bmva.org/programme/wednesday/) | 10 | 125 | 135 |
| **Total** | **25** | **379** | **404** |

[November 26](https://bmvc2026.bmva.org/programme/thursday/) was reserved for workshops. The explorer covers the main conference.

## Data and verification

`data.json` uses proceedings titles and author names, with 1,723 author credits in publication order. Six title formatting expressions are rendered as plain text or Unicode. The build joins daily schedules by paper ID, so revisions to titles and author spellings in the proceedings are preserved. It uses the listed session interval for posters. Each oral ends at the next talk's start or at the end of the session.

All 405 linked conference HTML landing pages were checked against the proceedings for matching titles and authors. The dataset excludes abstracts, full papers, and supplementary material. The proceedings index does not provide affiliations or keywords.

## Rebuild and preview

With Python 3.10 or later, run these commands in the repository directory.

```sh
python -m pip install beautifulsoup4==4.14.3
python build.py
python -m http.server 8000
```

Open [localhost:8000](http://localhost:8000/). To repeat verification of the individual landing pages as well, use `python build.py --verify-pages`. This makes one extra public HTML request per paper. The build reads HTML in memory and writes only the selected metadata.

## Using the explorer

[Open the explorer](https://gisbi-kim.github.io/bmvc2026-explorer/) · [All conferences](https://gisbi-kim.github.io/conference-explorers/) · [Trends](https://gisbi-kim.github.io/bmvc2026-explorer/#trends)

Use the search box to match every entered word across the public metadata. Choose a filter or select a name, session or chart bar to narrow the list. Copy link preserves the view and filters. Bookmarks are kept in this browser only. CSV exports all matching rows across pages.

The charts count distinct records per exact label. Names can have variants or refer to different people. Title terms are lowercased words with a common-word exclusion list. Counts reflect the indexed snapshot. They do not estimate acceptance rates.

The static frontend uses `index.html`, `style.css`, `app.js`, the APRL theme and mascot, and `data.json`. GitHub Pages serves the root of `main`. To verify a refresh, compare the total and session filters with the source, test search and bookmarks, and check that the row count of a filtered CSV matches the displayed total.
