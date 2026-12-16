"""Read-only access to the TVA legal catalogs.

The catalog JSON stays in ``openfisca_morocco/data/``; each module here exposes
one article or code:

* :mod:`openfisca_morocco.tva.article15` - pre-CGI Loi 30-85 snapshots;
* :mod:`openfisca_morocco.tva.article91_92` - exemption snapshots;
* :mod:`openfisca_morocco.tva.article99` - rate catalog, dated segments and
  turnover aggregation;
* :mod:`openfisca_morocco.tva.article100` - specific-rate periods and tax
  calculation;
* :mod:`openfisca_morocco.tva.article101` - fixed 2006 LAR snapshot.
"""
