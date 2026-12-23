# -*- coding: utf-8 -*-
from __future__ import absolute_import, division, print_function
import io
import json
import os
import shutil
import tempfile
import warnings
from lxml import etree
from musicxmlconverter import symbtr2musicxml
from musicxmlconverter._compat import compat_title, ensure_native_str
from musicxmlconverter.symbtr2musicxml import (
    HAS_SYMBTRDATAEXTRACTOR,
    SymbTrScore,
    get_usul,
)
from musicxmlconverter.symbtrnote import Note

UNITTESTS_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(UNITTESTS_DIR, '..', '..'))
SAMPLEDATA_DIR = os.path.join(REPO_ROOT, 'sampledata')
FIXTURE_PATH = os.path.join(UNITTESTS_DIR, 'fixtures', 'kurdi_sections.json')
SCORENAME = 'kurdi--turku--sofyan--dalda_cikmis--'
MBID_URL = 'http://musicbrainz.org/work/50bc4b54-5e14-4a98-bd44-ee5493479c7d'


def _sample_paths():
    txtpath = os.path.join(SAMPLEDATA_DIR, SCORENAME + '.txt')
    mu2path = os.path.join(SAMPLEDATA_DIR, SCORENAME + '.mu2')
    xmlpath = os.path.join(SAMPLEDATA_DIR, SCORENAME + '.xml')
    return txtpath, mu2path, xmlpath


def test_converter():
    txtpath, mu2path, xmlpath = _sample_paths()
    with open(xmlpath, 'rb') as savedxmlfile:
        savedxmlstr = ensure_native_str(savedxmlfile.read())

    with io.open(FIXTURE_PATH, 'r', encoding='utf-8') as fixfile:
        fixture = json.load(fixfile)

    # Cross-version (Py2.7 & Py3.x) byte-for-byte golden parity check
    piece_injected = SymbTrScore(
        txtpath,
        mu2path,
        symbtrname=SCORENAME,
        mbid_url=MBID_URL,
        mu2_metadata=fixture['mu2header'],
        sections=fixture['sectionsextracted'],
    )
    xmlstr_injected = piece_injected.convertsymbtr2xml()
    assert savedxmlstr == xmlstr_injected

    # Full end-to-end check with symbtrdataextractor when installed
    if HAS_SYMBTRDATAEXTRACTOR:
        piece_full = SymbTrScore(
            txtpath, mu2path, symbtrname=SCORENAME, mbid_url=MBID_URL)
        xmlstr_full = piece_full.convertsymbtr2xml()
        assert savedxmlstr == xmlstr_full


def test_fallback_without_symbtrdataextractor():
    txtpath, mu2path, _ = _sample_paths()
    orig_flag = symbtr2musicxml.HAS_SYMBTRDATAEXTRACTOR
    try:
        symbtr2musicxml.HAS_SYMBTRDATAEXTRACTOR = False
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            piece = SymbTrScore(txtpath, mu2path, mbid_url=[MBID_URL])
            xmlstr = piece.convertsymbtr2xml()

        assert any(issubclass(w.category, ImportWarning) for w in caught)
        doc = etree.fromstring(piece.getxmlbytes())
        assert doc.findtext('.//work-title') == u'Dalda Çıkmış Bir Elma'
        assert doc.findtext('.//attributes/time/beats') == '4'
        assert doc.findtext('.//attributes/time/beat-type') == '4'
        aranagme = doc.xpath(u'//lyric[@name="ARANAĞME"]')
        assert len(aranagme) == 4
        assert len(xmlstr) > 1000
    finally:
        symbtr2musicxml.HAS_SYMBTRDATAEXTRACTOR = orig_flag


def test_all_accidentals_and_invalid_pitch():
    expected = {
        '#1': ('quarter-sharp', '+0.5'),
        '#2': ('quarter-sharp', '+0.5'),
        '#3': ('sharp', '+1'),
        '#4': ('sharp', '+1'),
        '#5': ('slash-quarter-sharp', None),
        '#6': ('slash-quarter-sharp', None),
        '#7': ('slash-sharp', None),
        '#8': ('slash-sharp', None),
        'b1': ('quarter-flat', '-0.5'),
        'b2': ('quarter-flat', '-0.5'),
        'b3': ('slash-flat', None),
        'b4': ('slash-flat', None),
        'b5': ('flat', '-1'),
        'b6': ('flat', '-1'),
        'b7': ('double-slash-flat', None),
        'b8': ('double-slash-flat', None),
    }
    for suffix, (acc_name, alter_val) in expected.items():
        row = ['2', '9', 'La4', 'A4' + suffix, '305', '305', '1', '4',
               '500', '95', '96', 'la ', '0.25']
        note = Note(row)
        assert note.accidental == acc_name
        assert note.alter == alter_val
        assert note.wordend == 1

    bad_row = ['99', '9', 'X', 'X', '0', '0', '1', '4', '500', '95', '96',
               '', '0.0']
    raised = False
    try:
        Note(bad_row)
    except ValueError as exc:
        raised = True
        assert '99' in str(exc)
    assert raised


def test_ornaments_splits_tuplets_repeats_and_groupings():
    tmpdir = tempfile.mkdtemp(prefix='mxml_test_')
    try:
        stem = 'hicaz--sarki--sofyan--test_eseri--dede_efendi'
        txtpath = os.path.join(tmpdir, stem + '.txt')
        mu2path = os.path.join(tmpdir, stem + '.mu2')
        outxml = os.path.join(tmpdir, 'out.xml')

        mu2_lines = [
            u'4\t4\tPay\tPayda\tLegato%\tBas\tÇek\tSöz-1\tSöz-2\t1',
            u'50\t\t\t\t\t\t\tHicaz\tB4b4/F5#4\t',
            u'51\t\t4\t4\t\t\t\tSofyan\t\t',
            u'57\t\t\t\t\t\t\tŞarkı\t\t',
            u'58\t\t\t\t\t\t\tHammâmîzâde İsmâil Dede Efendi\t\t',
            u'59\t\t\t\t\t\t\tTest Şair\t\t',
            u'60\t\t\t\t\t\t\tMÜZİK İLE TEST\t\t',
            u'62\t\t\t\t\t\t\tK\t\t',
            u'63\t\t\t\t\t\t\tTSM\t\t',
            u'14\t\t\t\t\t\t\t1111\t\t',
        ]
        with io.open(mu2path, 'w', encoding='utf-8') as mf:
            mf.write(u'\n'.join(mu2_lines) + u'\n')

        txt_rows = [
            (u'Sira\tKod\tNota53\tNotaAE\tKoma53\tKomaAE\tPay\tPayda\tMs\tLNS'
             u'\tBas\tSoz1\tOffset'),
            u'1\t51\t\t\t0\t0\t4\t4\t0\t6\t0\tSofyan\t0.0',
            u'2\t1\tLa4\tA4\t305\t305\t0\t0\t0\t95\t96\tARANAĞME\t0.0',
            u'3\t4\tSi4b4\tB4b4\t310\t310\t1\t4\t500\t95\t96\tbir\t0.25',
            u'4\t7\tDo5#4\tC5#4\t322\t322\t3\t8\t750\t95\t96\ti\t0.625',
            u'5\t12\tRe5\tD5\t327\t327\t7\t16\t875\t95\t96\tki \t1.0',
            u'6\t35\t\t\t0\t0\t0\t0\t0\t0\t0\t\t1.0',
            u'7\t8\tMi5\tE5\t336\t336\t1\t16\t0\t95\t96\t.\t1.0',
            u'8\t11\tRe5\tD5\t327\t327\t1\t12\t166\t95\t96\tüç  \t1.0833',
            u'9\t23\tDo5\tC5\t318\t318\t1\t12\t166\t95\t96\t.\t1.1666',
            u'10\t24\tSi4\tB4\t314\t314\t1\t12\t166\t95\t96\t.\t1.25',
            u'11\t28\tLa4\tA4\t305\t305\t5\t16\t625\t95\t96\the\t1.5625',
            u'12\t43\tSol4\tG4\t296\t296\t9\t16\t1125\t95\t96\tce \t2.0',
            u'13\t54\t\t\t0\t0\t0\t0\t0\t0\t0\t\t2.0',
            u'14\t44\tLa4\tA4\t305\t305\t1\t2\t1000\t95\t96\tson\t2.5',
            u'15\t9\tEs\tEs\t-1\t-1\t0\t0\t0\t100\t0\t\t2.5',
            u'16\t55\t\t\t0\t0\t0\t0\t0\t0\t0\t\t2.5',
            u'17\t53\t\t\t0\t0\t0\t0\t0\t0\t0\t\t2.5',
            u'18\t51\t\t\t0\t0\t3\t4\t2500\t6\t0\tSemai\t2.5',
            u'19\t9\tLa4\tA4\t305\t305\t1\t4\t3000\t95\t96\tson  \t2.75',
            u'20\t9\tEs\tEs\t-1\t-1\t1\t2\t4000\t100\t0\t\t3.25',
        ]
        with io.open(txtpath, 'w', encoding='utf-8') as tf:
            tf.write(u'\n'.join(txt_rows) + u'\n')

        orig_flag = symbtr2musicxml.HAS_SYMBTRDATAEXTRACTOR
        try:
            symbtr2musicxml.HAS_SYMBTRDATAEXTRACTOR = False
            with warnings.catch_warnings():
                warnings.simplefilter('ignore', ImportWarning)
                piece = SymbTrScore(txtpath, mu2path, verbose=False)
                piece.convertsymbtr2xml()
                piece.writexml(outxml)
        finally:
            symbtr2musicxml.HAS_SYMBTRDATAEXTRACTOR = orig_flag

        assert os.path.exists(outxml)
        doc = etree.parse(outxml)
        assert doc.findtext('.//work-title') == u'Müzik İle Test'
        assert len(doc.xpath('//ornaments/tremolo')) >= 1
        assert len(doc.xpath('//ornaments/trill-mark')) >= 1
        assert len(doc.xpath('//ornaments/mordent')) >= 2
        assert len(doc.xpath('//ornaments/inverted-mordent')) >= 2
        assert len(doc.xpath('//ornaments/turn')) >= 1
        assert len(doc.xpath('//glissando[@type="start"]')) >= 1
        assert len(doc.xpath('//glissando[@type="stop"]')) >= 1
        assert len(doc.xpath('//tuplet[@type="start"]')) == 1
        assert len(doc.xpath('//tuplet[@type="stop"]')) == 1
        assert len(doc.xpath('//grouping/feature[@type="flavor"]')) == 2
        assert len(doc.xpath('//grouping/feature[@type="phrase"]')) >= 1
        assert len(piece.get_measure_bounds()) >= 1
    finally:
        shutil.rmtree(tmpdir)


def test_serbest_long_usul_cp1254_and_title():
    beats, beat_type = get_usul('sofyan')
    assert (beats, beat_type) == (4, 4)
    assert compat_title(u'MÜZİK') == u'Müzik'

    tmpdir = tempfile.mkdtemp(prefix='mxml_usul_')
    try:
        for usul_slug, pulses, mertebe in [
            ('serbest', 0, 0),
            ('zencir', 60, 4),
        ]:
            stem = 'rast--taksim--{0}--test--'.format(usul_slug)
            txtpath = os.path.join(tmpdir, stem + '.txt')
            mu2path = os.path.join(tmpdir, stem + '.mu2')
            mu2_header = {
                'makam': {'mu2_name': u'Rast'},
                'form': {'mu2_name': u'Taksim'},
                'usul': {
                    'mu2_name': ensure_title(usul_slug),
                    'number_of_pulses': pulses,
                    'mertebe': mertebe,
                },
                'composer': {'mu2_name': u''},
                'lyricist': {'mu2_name': u''},
                'title': {'mu2_title': None},
            }
            rows = [
                (u'Sira\tKod\tNota53\tNotaAE\tKoma53\tKomaAE\tPay\tPayda\tMs'
                 u'\tLNS\tBas\tSoz1\tOffset'),
                u'1\t51\t\t\t0\t0\t4\t4\t0\t6\t0\tTest\t0.0',
                u'2\t9\tSol4\tG4\t296\t296\t1\t1\t1000\t95\t96\t.\t1.0',
                u'3\t9\tLa4\tA4\t305\t305\t1\t2\t500\t95\t96\t.\t1.5',
            ]
            with io.open(txtpath, 'w', encoding='utf-8') as tf:
                tf.write(u'\n'.join(rows) + u'\n')
            with io.open(mu2path, 'w', encoding='utf-8') as mf:
                mf.write(u'header\n')

            piece = SymbTrScore(
                txtpath, mu2path, mu2_metadata=mu2_header, sections={})
            piece.convertsymbtr2xml()
            doc = etree.fromstring(piece.getxmlbytes())
            if usul_slug == 'serbest':
                assert doc.find('.//time/senza-misura') is not None
            else:
                assert piece.subdivisionthreshold > 0
    finally:
        shutil.rmtree(tmpdir)


def ensure_title(val):
    return compat_title(val)


def test_demo_notebook_cells_compile():
    nb_path = os.path.join(REPO_ROOT, 'demo.ipynb')
    with io.open(nb_path, 'r', encoding='utf-8') as nbf:
        nb = json.load(nbf)
    cells = nb.get('cells') or nb.get('worksheets', [{}])[0].get('cells', [])
    code_cells = [
        c for c in cells if c.get('cell_type', c.get('type')) == 'code'
    ]
    assert len(code_cells) >= 3
    for idx, cell in enumerate(code_cells):
        src = u''.join(cell.get('source', cell.get('input', [])))
        compile(src, 'demo.ipynb#cell-{0}'.format(idx), 'exec')
