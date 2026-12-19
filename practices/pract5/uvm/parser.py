"""Variant 1: mnemonics; variant 2: JSON; variant 3: CSV."""
import csv
import io
import json
from .spec import instruction


def integer(text):
    # Decimal only: this avoids surprising octal or boolean conversions.
    text = text.strip()
    if not text or not text.lstrip('+-').isascii() or not text.lstrip('+-').isdigit():
        raise ValueError('expected a decimal integer: ' + text)
    return int(text, 10)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON key: ' + key)
        result[key] = value
    return result


def parse(variant, text):
    result = []
    if variant == 2:
        data = json.loads(text, object_pairs_hook=unique_object)
        if not isinstance(data, list):
            raise ValueError('JSON program must be a list')
        for index, obj in enumerate(data, 1):
            if not isinstance(obj, dict) or set(obj) != {'op', 'args'}:
                raise ValueError('instruction %d must contain exactly op and args' % index)
            if not isinstance(obj['op'], str) or not isinstance(obj['args'], list):
                raise ValueError('op must be a string and args a list')
            result.append(instruction(variant, obj['op'], obj['args']))
    elif variant == 1:
        for lineno, line in enumerate(text.splitlines(), 1):
            line = line.split('#', 1)[0].strip()
            if not line:
                continue
            parts = line.split(None, 1)
            args = [] if len(parts) == 1 else [integer(x) for x in parts[1].split(',')]
            try:
                result.append(instruction(variant, parts[0], args))
            except ValueError as exc:
                raise ValueError('line %d: %s' % (lineno, exc)) from exc
    elif variant == 3:
        for lineno, row in enumerate(csv.reader(io.StringIO(text), strict=True), 1):
            if not row or all(not x.strip() for x in row):
                continue
            try:
                result.append(instruction(variant, row[0].strip(), [integer(x) for x in row[1:]]))
            except ValueError as exc:
                raise ValueError('CSV row %d: %s' % (lineno, exc)) from exc
    else:
        raise ValueError('variant must be 1, 2 or 3')
    if not result:
        raise ValueError('program is empty')
    return result
