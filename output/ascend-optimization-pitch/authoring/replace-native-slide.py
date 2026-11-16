#!/usr/bin/env python3
"""Replace one authored native slide while preserving the rest of a PPTX.

The authored slide is produced and validated through Artifact Tool. This helper
copies only its slide XML and speaker-note XML into an existing deck, retaining
the base deck's order, relationships, theme, and every other package part.
Asset-bearing slides or additional relationships require a full import and are
rejected rather than copied with broken links. Finalize and render the resulting
PPTX before publishing it.
"""

import argparse
from pathlib import Path
import posixpath
import xml.etree.ElementTree as ET
import zipfile


P = 'http://schemas.openxmlformats.org/presentationml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'


def relationships(archive, part):
    parent, name = posixpath.split(part)
    rel_part = posixpath.join(parent, '_rels', name + '.rels')
    entries = {}
    for rel in ET.fromstring(archive.read(rel_part)):
        if rel.get('TargetMode') == 'External':
            raise ValueError(f'External relationship in {part}')
        target = rel.attrib['Target']
        resolved = target.lstrip('/') if target.startswith('/') else posixpath.normpath(posixpath.join(parent, target))
        entries[rel.attrib['Id']] = (rel.attrib['Type'].rsplit('/', 1)[-1], resolved)
    return entries


def slide_at(archive, number):
    root = ET.fromstring(archive.read('ppt/presentation.xml'))
    slides = root.find(f'{{{P}}}sldIdLst')
    if slides is None or not 1 <= number <= len(slides):
        raise ValueError(f'Slide {number} is outside this deck')
    rel_id = slides[number - 1].attrib[f'{{{R}}}id']
    kind, part = relationships(archive, 'ppt/presentation.xml')[rel_id]
    if kind != 'slide':
        raise ValueError('Presentation entry does not reference a slide')
    return part


def note_for(archive, slide):
    rels = list(relationships(archive, slide).values())
    if sorted(kind for kind, _ in rels) != ['notesSlide', 'slideLayout']:
        raise ValueError('Only native slides with layout and speaker notes are supported')
    return next(part for kind, part in rels if kind == 'notesSlide')


def checked_payload(archive, part):
    payload = archive.read(part)
    root = ET.fromstring(payload)
    if any(key.startswith(f'{{{R}}}') for node in root.iter() for key in node.attrib):
        raise ValueError(f'{part} contains a relationship-bearing object; import it instead')
    return payload


def replace_slide(base, authored, number, output, authored_number=None):
    if output.resolve() in {base.resolve(), authored.resolve()}:
        raise ValueError('Output must be a new file, separate from both inputs')
    with zipfile.ZipFile(base) as original, zipfile.ZipFile(authored) as replacement:
        base_root = ET.fromstring(original.read('ppt/presentation.xml'))
        new_root = ET.fromstring(replacement.read('ppt/presentation.xml'))
        if base_root.find(f'{{{P}}}sldSz').attrib != new_root.find(f'{{{P}}}sldSz').attrib:
            raise ValueError('Slide dimensions must match')
        old_slide = slide_at(original, number)
        new_slide = slide_at(replacement, authored_number or number)
        old_note = note_for(original, old_slide)
        new_note = note_for(replacement, new_slide)
        if sorted(kind for kind, _ in relationships(replacement, new_note).values()) != ['notesMaster', 'slide']:
            raise ValueError('Speaker notes contain unsupported relationships')
        updates = {
            old_slide: checked_payload(replacement, new_slide),
            old_note: checked_payload(replacement, new_note),
        }
        output.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(output, 'x') as result:
            for info in original.infolist():
                result.writestr(info, updates.get(info.filename, original.read(info.filename)))
    with zipfile.ZipFile(base) as original, zipfile.ZipFile(output) as result:
        if original.namelist() != result.namelist():
            raise ValueError('Package contents changed outside the selected slide')
        changed = {name for name in original.namelist() if original.read(name) != result.read(name)}
        if not changed.issubset(updates):
            raise ValueError(f'Unexpected changed parts: {sorted(changed)}')
    print(f'Replaced slide {number} and its notes; all other package parts are unchanged.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, required=True)
    parser.add_argument('--authored', type=Path, required=True)
    parser.add_argument('--slide', type=int, required=True)
    parser.add_argument('--authored-slide', type=int, help='Source position when authored and base orders differ')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    replace_slide(args.base, args.authored, args.slide, args.output, args.authored_slide)


if __name__ == '__main__':
    main()
