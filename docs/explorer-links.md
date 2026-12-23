# Legislation Explorer reference links

Parameter `metadata.reference` links are public citations for the Legislation
Explorer. They must point to official public publishers only (or an archived
copy of one). The test allowlist currently accepts `www.sgg.gov.ma`,
`sgg.gov.ma` (only under `/legimaroc/`), `www.anss.gov.ma`, `www.cnss.ma`,
`www.rcar.ma`, `www.courdescomptes.ma`, `www.emploi.gov.ma` and
`web.archive.org`. Private research corpora, including `morocco-holy-graph`,
and corpus paths must never appear in parameter references.

Legimaroc (`https://sgg.gov.ma/legimaroc/`) is the SGG's official full-text
search over the *Bulletin officiel*. Use it to find an instrument, BO issue or
candidate page, but cite the direct official BO PDF on `www.sgg.gov.ma` in
`href` whenever it is available. Its page text is OCR and only a search aid;
the published BO is authoritative, and a Legimaroc URL alone must not replace
the BO citation when a direct PDF can be linked.

When a reference list contains both an annual law/decree and a consolidated
Code Général des Impôts (CGI) or article text, place the annual law/decree
first, newest year first, and the consolidated CGI/article text after it. Other
SGG entries follow the annual law/decree entries, and non-SGG official agency
entries remain after the SGG entries. Lists with no SGG link keep the relevant
agency publisher first. When a list carries both a direct `www.sgg.gov.ma` PDF
and a Legimaroc link, the direct PDF comes first.

Put printed Bulletin Officiel page numbers (folios) in the citation title.
Use a `#page=N` fragment only when `N` is the actual 1-based page index in the
PDF. A printed folio is not necessarily the PDF page index. Do not invent
either number; omit a PDF fragment when the actual PDF page index is unknown.

Variable `reference` attributes follow the same no-corpus rule. They may cite
the competent public authority (SGG, DGI `tax.gov.ma`, ANSS, CNSS, emploi,
MALOI, ACAPS) when no gazette URL is encoded.

Current coverage: 159 SGG parameter references. 144 carry a printed folio
(`p. N`), each checked against the page of the cited article in the linked
Bulletin Officiel. The other 15 say in one line why no folio is given: 2 point
at the BO landing page, which names no issue, 12 at BO n° 7253, which does not
print the cited finance-law provision, and 1 at article 160 bis, absent from
the 2007 CGI consolidation. Every href is unchanged and official.

Before deployment, check every reference URL and require an HTTP 200 response.
The reference tests enforce the host allowlist, restrict bare `sgg.gov.ma` to
the `/legimaroc/` path, block corpus links, check SGG and annual law/decree
ordering, and require any existing `#page=` fragment to be a positive integer.
