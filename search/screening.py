"""Screening counts for the twelve Crossref query blocks.

The counts below are from a re-run of the twelve blocks on 16 December
2026, not from the original search that built the paper's map: Crossref's
relevance ordering is not stable over time, so an earlier search cannot be
reconstructed. The protocol is stated in search_protocol.md.

Run:  python3 search/screening.py
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    rows = list(csv.DictReader(open(os.path.join(HERE, "crossref_retrieved.csv"),
                                    encoding="utf-8")))
    adm = json.load(open(os.path.join(HERE, "admitted.json"), encoding="utf-8"))
    cited = {l.strip().lower() for l in
             open(os.path.join(HERE, "cited_dois.txt"), encoding="utf-8") if l.strip()}

    by_block = {}
    for r in rows:
        by_block.setdefault(r["block"], []).append(r)

    out = []
    for b in sorted(by_block):
        recs = by_block[b]
        ranks = set(adm["admitted"][b])
        admitted = [r for r in recs if int(r["rank"]) in ranks]
        dois = {r["doi"].lower() for r in admitted if r["doi"]}
        nonres = adm["non_research"][b]
        out.append({
            "block": b,
            "query": recs[0]["query"],
            "retrieved": len(recs),
            "non_research_records": nonres,
            "excluded_off_topic": len(recs) - nonres - len(admitted),
            "admitted_to_abstract_screening": len(admitted),
            "unique_dois_admitted": len(dois),
            "already_cited_in_the_paper": len(dois & cited),
            "not_cited_in_the_paper": len(dois - cited),
        })

    keys = list(out[0].keys())
    with open(os.path.join(HERE, "screening_counts.csv"), "w",
              newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(out)
        total = {"block": "all", "query": "twelve blocks"}
        for k in keys[2:]:
            total[k] = sum(r[k] for r in out)
        w.writerow(total)

    hdr = f"{'blk':<4}{'retr':>6}{'non-res':>9}{'off-topic':>11}{'admitted':>10}{'cited':>7}{'new':>6}"
    print(hdr)
    print("-" * len(hdr))
    for r in out:
        print(f"{r['block']:<4}{r['retrieved']:>6}{r['non_research_records']:>9}"
              f"{r['excluded_off_topic']:>11}{r['admitted_to_abstract_screening']:>10}"
              f"{r['already_cited_in_the_paper']:>7}{r['not_cited_in_the_paper']:>6}")
    print("-" * len(hdr))
    print(f"{'all':<4}{sum(r['retrieved'] for r in out):>6}"
          f"{sum(r['non_research_records'] for r in out):>9}"
          f"{sum(r['excluded_off_topic'] for r in out):>11}"
          f"{sum(r['admitted_to_abstract_screening'] for r in out):>10}"
          f"{sum(r['already_cited_in_the_paper'] for r in out):>7}"
          f"{sum(r['not_cited_in_the_paper'] for r in out):>6}")
    print()
    print(f"Cited records in the paper carrying a DOI: {len(cited)}")
    print("written: screening_counts.csv")


if __name__ == "__main__":
    main()
