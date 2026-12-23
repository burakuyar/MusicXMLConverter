# -*- coding: utf-8 -*-
from __future__ import absolute_import, division, print_function
import sys

PY2 = sys.version_info[0] == 2

if PY2:
    string_types = (basestring,)  # noqa: F821
    text_type = unicode  # noqa: F821
    binary_type = str

    def iteritems(mapping):
        return mapping.iteritems()
else:
    string_types = (str,)
    text_type = str
    binary_type = bytes

    def iteritems(mapping):
        return mapping.items()


def ensure_text(value, encoding='utf-8'):
    if isinstance(value, binary_type):
        return value.decode(encoding)
    return value


def ensure_native_str(utf8_bytes):
    if PY2:
        return utf8_bytes
    if isinstance(utf8_bytes, binary_type):
        return utf8_bytes.decode('utf-8')
    return utf8_bytes


def compat_title(text):
    # Python 3 str.title() expands Turkish U+0130 ('İ') inside words to
    # 'i' + U+0307 (combining dot above), whereas Python 2 unicode.title()
    # produced plain 'i'. Normalize for deterministic Py2/Py3 XML parity.
    return ensure_text(text).title().replace(u'i\u0307', u'i')
