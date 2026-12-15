"""XLSX tables whose DimensionID starts with H or R must keep their .tbl.xml.

Each Power Pivot table stores its segment metadata in ``<DimensionID>.<n>.tbl.xml``.
The pattern that collects these files used to start with the character class
``[^H$R$]``, meant to skip the internal ``H$`` (hierarchy) and ``R$`` (relationship)
tables. A character class rejects the first *character*, though, so every table whose
id begins with ``H`` or ``R`` -- e.g. a ``RENAES_<guid>`` table in public-sector
models -- lost its .tbl.xml. Nothing raised: the table got cardinality 0 and no
segments, and ``get_table`` returned an empty DataFrame.

None of the sample workbooks has such a table, so the fixture is a stub file log.
"""
from types import SimpleNamespace

import pbixray.meta.xml_source as xml_source
from pbixray.meta.xml_source import TBL_XML_PATTERN, XmlMetadataSource


def _ids(names):
    return [m.group(1) for m in map(TBL_XML_PATTERN.match, names) if m]


def test_user_tables_starting_with_h_or_r_are_matched():
    names = [
        "RENAES_43327cb8-f4a8-4fed-bcf1-a695b4fff9d7.89.tbl.xml",
        "Hospital_5f1c.12.tbl.xml",
        "Ubigeo_CDC_5436c69d.7.tbl.xml",
    ]
    assert _ids(names) == [
        "RENAES_43327cb8-f4a8-4fed-bcf1-a695b4fff9d7",
        "Hospital_5f1c",
        "Ubigeo_CDC_5436c69d",
    ]


def test_internal_hierarchy_and_relationship_tables_are_skipped():
    names = [
        "H$RENAES_43327cb8$COD_ESTAB.5.tbl.xml",
        "R$RENAES_43327cb8$1a2b.6.tbl.xml",
        "$Internal.3.tbl.xml",
        "RENAES_43327cb8.89.dim.xml",
    ]
    assert _ids(names) == []


def test_tbl_collection_keys_r_dimension(monkeypatch):
    source = XmlMetadataSource.__new__(XmlMetadataSource)
    source.data_model = SimpleNamespace(file_log=[
        {"FileName": "RENAES_43327cb8.89.tbl.xml"},
        {"FileName": "R$RENAES_43327cb8$1a2b.6.tbl.xml"},
        {"FileName": "PAIS_fdd83d2b.4.tbl.xml"},
    ])
    monkeypatch.setattr(xml_source, "get_data_slice", lambda dm, name: name.encode())
    store = {}
    source._load_xml_collection(TBL_XML_PATTERN, lambda s: s, store, "table")
    assert sorted(store) == ["PAIS_fdd83d2b", "RENAES_43327cb8"]
