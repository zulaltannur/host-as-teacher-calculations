# Search protocol and screening counts

## What this records, and what it does not

These counts come from a **re-run** of the paper's twelve Crossref query
blocks, carried out on 16 December 2026. They are not a reconstruction of
the original search that built the paper's map. Crossref's relevance
ordering is not stable over time, so an earlier search cannot be recovered
after the fact; what can be done, and what is done here, is to re-run the
same blocks under a stated protocol and record the counts.

## Protocol

1. **Source.** Crossref, through the `crossref_search` helper of the
   `sci-core-lit-review` skill. No personal or contact data was sent with
   any request.
2. **Blocks.** The twelve query blocks named in the appendix.
3. **Filter.** Works from 2010 onwards.
4. **Retrieval.** The top 50 records per block by Crossref relevance, 600
   in all. The 50-record cap is a choice made for this re-run; Crossref's
   reported total for a words query is not a meaningful retrieval count,
   because the matching is loose.
5. **Screening.** Every retrieved title was read. Three outcomes:
   - *non-research record*: editorial boards, tables of contents,
     publisher's notes, peer-review reports, decision letters, editor's
     evaluations, reviewer comments, author responses, recommendation
     records, journal front matter, dictionary and encyclopedia entries,
     drug monographs, and conference-volume titles carrying no research
     content;
   - *excluded as off-topic*: a research record whose title shows the
     query matched words rather than the concept sought;
   - *admitted*: a research record whose title bears on the block's
     concept, passed to abstract screening.
6. **Comparison.** Admitted records were matched by DOI against the
   paper's reference list.

## Counts

| Block | Query | Retrieved | Non-research | Off-topic | Admitted | Already cited |
|---|---|---:|---:|---:|---:|---:|
| B01 | artificial intelligence, in vivo computation in living brain tissue | 50 | 1 | 47 | 2 | 0 |
| B02 | brain organoid transplantation as a computational substrate | 50 | 12 | 30 | 8 | 0 |
| B03 | the writing of synaptic weights | 50 | 18 | 22 | 10 | 0 |
| B04 | the information rate of plasticity in bits | 50 | 18 | 28 | 4 | 0 |
| B05 | in situ learning in neural implants | 50 | 5 | 39 | 6 | 0 |
| B06 | the genomic bottleneck | 50 | 7 | 42 | 1 | 0 |
| B07 | the power and thermal budget of an intracranial implant | 50 | 4 | 46 | 0 | 0 |
| B08 | in vivo biological network computing | 50 | 0 | 48 | 2 | 0 |
| B09 | organoid intelligence and biocomputing | 50 | 13 | 12 | 25 | 1 |
| B10 | graft–host circuit integration | 50 | 9 | 39 | 2 | 0 |
| B11 | teaching bandwidth | 50 | 5 | 45 | 0 | 0 |
| B12 | reservoir computing with living neurons | 50 | 0 | 46 | 4 | 0 |
| **All** | | **600** | **92** | **444** | **64** | **1** |

## What the counts show

**The Crossref blocks were a breadth check rather than the source of the
map.** Of the 64 records admitted at title screening, one is in the
paper's reference list. The map was built from the PubMed, PubMed Central,
Europe PMC, bioRxiv and arXiv axes named in the appendix; Crossref's word
matching returns a different and far noisier set.

**Two blocks returned nothing admissible.** B07, the power and thermal
budget of an intracranial implant, returned semiconductor process
engineering and dental implantology. B11, teaching bandwidth, returned
network engineering. The second is expected: the term is defined in this
paper and is not otherwise in use, which is itself a result bearing on the
originality claim.

**One block carried most of what was admitted.** B09, organoid
intelligence and biocomputing, supplied 25 of the 64. Most are commentary,
ethics and review pieces rather than measurements.

## Files

| File | What it holds |
|---|---|
| `crossref_retrieved.csv` | All 600 retrieved records: block, query, rank, DOI, year, type, title |
| `admitted.json` | The title-screening decisions, by rank, with the rules applied |
| `cited_dois.txt` | DOIs extracted from the paper's reference list |
| `screening.py` | Produces the counts and the comparison |
| `screening_counts.csv` | The table above, machine-readable |
