#!/usr/bin/env python3
"""Insert authored native slides and reorder a deck without dropping originals.

The JSON order is a list of {"base": N} or {"authored": N} entries, using
one-based presentation positions. Every base slide must appear exactly once.
New slides must be asset-free native content with speaker notes. Reuse the
base's blank layout, notes master and table styles. Finalize and render the
assembled candidate before publishing it.
"""

import argparse
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import re
import zipfile

spec = importlib.util.spec_from_file_location('archive_slides', Path(__file__).with_name('archive-slides.py'))
H = importlib.util.module_from_spec(spec)
spec.loader.exec_module(H)
E = H.E


def assemble(base, authored, order_path, output, report_path=None):
    if output.exists() or output.resolve() in {base.resolve(), authored.resolve()}:
        raise ValueError('Use a new output file')
    with zipfile.ZipFile(base) as z:
        infos = z.infolist()
        parts = {i.filename: z.read(i.filename) for i in infos}
    with zipfile.ZipFile(authored) as z:
        new_parts = {n: z.read(n) for n in z.namelist()}
    presentation = H.parse(parts['ppt/presentation.xml'])
    if presentation.find(f'{{{H.P}}}sldSz').attrib != H.parse(new_parts['ppt/presentation.xml']).find(f'{{{H.P}}}sldSz').attrib:
        raise ValueError('Slide dimensions differ')
    listing = presentation.find(f'{{{H.P}}}sldIdLst')
    original_entries = list(listing)
    original_order = H.slide_parts(parts)
    authored_order = H.slide_parts(new_parts)
    order = json.loads(order_path.read_text())
    if any(len(item) != 1 or not set(item).issubset({'base', 'authored'}) for item in order):
        raise ValueError('Order entries must select one base or authored position')
    if sorted(item['base'] for item in order if 'base' in item) != list(range(1, len(original_order) + 1)):
        raise ValueError('Every base slide must be retained exactly once')
    if any(not 1 <= item['authored'] <= len(authored_order) for item in order if 'authored' in item):
        raise ValueError('Authored position outside deck')
    layout = next(t for k, t in H.relationships(parts, original_order[0]).values() if k == 'slideLayout')
    if H.parse(parts[layout]).xpath('//p:sp|//p:pic|//p:graphicFrame', namespaces=H.NS):
        raise ValueError('Import requires a blank base layout')
    notes_master = next(t for k, t in H.relationships(parts, 'ppt/presentation.xml').values() if k == 'notesMaster')
    if parts.get('ppt/tableStyles.xml') != new_parts.get('ppt/tableStyles.xml'):
        raise ValueError('Table style parts differ; use a full resource import')
    rels = H.parse(parts['ppt/_rels/presentation.xml.rels'])
    content_types = H.parse(parts['[Content_Types].xml'])
    used_rel_ids = {r.attrib['Id'] for r in rels}
    next_number = max(int(m[1]) for p in parts if (m := re.fullmatch(r'ppt/slides/slide(\d+)\.xml', p))) + 1
    next_id = max(int(e.attrib['id']) for e in original_entries) + 1
    entries, added, imported = [], [], []
    for item in order:
        if 'base' in item:
            entries.append(deepcopy(original_entries[item['base'] - 1]))
            continue
        source = authored_order[item['authored'] - 1]
        source_rels = H.relationships(new_parts, source)
        if sorted(k for k, _ in source_rels.values()) != ['notesSlide', 'slideLayout']:
            raise ValueError('Authored slide has unsupported relationships')
        note_source = next(t for k, t in source_rels.values() if k == 'notesSlide')
        if sorted(k for k, _ in H.relationships(new_parts, note_source).values()) != ['notesMaster', 'slide']:
            raise ValueError('Authored notes have unsupported relationships')
        for part in [source, note_source]:
            if any(key.startswith(f'{{{H.R}}}') for node in H.parse(new_parts[part]).iter() for key in node.attrib):
                raise ValueError('Authored content contains relationship-bearing assets')
        while f'ppt/slides/slide{next_number}.xml' in parts or f'ppt/notesSlides/notesSlide{next_number}.xml' in parts:
            next_number += 1
        slide_part = f'ppt/slides/slide{next_number}.xml'
        note_part = f'ppt/notesSlides/notesSlide{next_number}.xml'
        additions = {
            slide_part: new_parts[source],
            H.rel_part(slide_part): H.make_rels([('slideLayout', layout), ('notesSlide', note_part)]),
            note_part: new_parts[note_source],
            H.rel_part(note_part): H.make_rels([('slide', slide_part), ('notesMaster', notes_master)]),
        }
        parts.update(additions)
        added.extend(additions)
        rel_id = f'rIdImportedSlide{next_number}'
        while rel_id in used_rel_ids:
            rel_id += 'X'
        used_rel_ids.add(rel_id)
        E.SubElement(rels, f'{{{H.PKG}}}Relationship', Id=rel_id, Type=f'{H.R}/slide', Target='/' + slide_part)
        entry = E.Element(f'{{{H.P}}}sldId', id=str(next_id))
        entry.set(f'{{{H.R}}}id', rel_id)
        entries.append(entry)
        for part, kind in [(slide_part, 'slide'), (note_part, 'notesSlide')]:
            E.SubElement(content_types, f'{{{H.CT}}}Override', PartName='/' + part, ContentType=f'application/vnd.openxmlformats-officedocument.presentationml.{kind}+xml')
        imported.append({'authored': item['authored'], 'position': len(entries), 'part': slide_part})
        next_number += 1
        next_id += 1
    for entry in list(listing):
        listing.remove(entry)
    listing.extend(entries)
    parts['ppt/presentation.xml'] = H.serialize(presentation)
    parts['ppt/_rels/presentation.xml.rels'] = H.serialize(rels)
    parts['[Content_Types].xml'] = H.serialize(content_types)
    new_order = H.slide_parts(parts)
    dividers = [i + 1 for i, p in enumerate(new_order) if H.words(parts, p) == 'APPENDIX']
    if len(dividers) != 1:
        raise ValueError('Require one word-only appendix divider')
    for position, part in enumerate(new_order, 1):
        if position != dividers[0]:
            parts[part] = H.update_counter(parts[part], position, dividers[0] - 1)
    if 'docProps/app.xml' in parts:
        app = H.parse(parts['docProps/app.xml'])
        for name in ['Slides', 'Notes']:
            element = app.find(f'{{{H.APP}}}{name}')
            if element is not None:
                element.text = str(len(new_order))
        parts['docProps/app.xml'] = H.serialize(app)
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, 'x', compression=zipfile.ZIP_DEFLATED) as z:
        for info in infos:
            z.writestr(info, parts[info.filename])
        for part in added:
            z.writestr(part, parts[part])
    report = {'total_slides': len(new_order), 'main_slides': dividers[0] - 1, 'numbering_total': dividers[0] - 1, 'divider_slide': dividers[0], 'archived_slides': len(new_order) - dividers[0], 'imported': imported, 'original_to_new': {str(i + 1): new_order.index(p) + 1 for i, p in enumerate(original_order)}, 'native_table_slides': [i + 1 for i, p in enumerate(new_order) if H.parse(parts[p]).xpath('//a:tbl', namespaces=H.NS)]}
    if report_path:
        report_path.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', required=True, type=Path)
    parser.add_argument('--authored', required=True, type=Path)
    parser.add_argument('--order', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    assemble(args.base, args.authored, args.order, args.output, args.report)
