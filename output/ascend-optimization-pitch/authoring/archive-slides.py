#!/usr/bin/env python3
"""Move removed main-talk slides after a word-only APPENDIX divider.

Preserve existing slide content, notes, layouts and resources. Update the slide
order and visible page counters. Import the first divider from an Artifact Tool
authored deck; reuse it for later removals. The divider must be asset-free.
"""

import argparse
from copy import deepcopy
import json
from pathlib import Path
import posixpath
import re
import zipfile
from lxml import etree as E

P = 'http://schemas.openxmlformats.org/presentationml/2006/main'
A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
PKG = 'http://schemas.openxmlformats.org/package/2006/relationships'
CT = 'http://schemas.openxmlformats.org/package/2006/content-types'
APP = 'http://schemas.openxmlformats.org/officeDocument/2006/extended-properties'
NS = {'p': P, 'a': A, 'r': R}


def parse(data):
    return E.fromstring(data, parser=E.XMLParser(resolve_entities=False, no_network=True))


def serialize(root):
    return E.tostring(root, encoding='utf-8', xml_declaration=True)


def rel_part(part):
    folder, name = posixpath.split(part)
    return posixpath.join(folder, '_rels', name + '.rels')


def relationships(parts, part):
    result = {}
    for rel in parse(parts[rel_part(part)]):
        if rel.get('TargetMode') == 'External':
            continue
        target = rel.attrib['Target']
        target = target.lstrip('/') if target.startswith('/') else posixpath.normpath(posixpath.join(posixpath.dirname(part), target))
        result[rel.attrib['Id']] = (rel.attrib['Type'].rsplit('/', 1)[-1], target)
    return result


def slide_parts(parts):
    rels = relationships(parts, 'ppt/presentation.xml')
    entries = parse(parts['ppt/presentation.xml']).find(f'{{{P}}}sldIdLst')
    return [rels[e.attrib[f'{{{R}}}id']][1] for e in entries]


def words(parts, part):
    return ' '.join(parse(parts[part]).xpath('//a:t/text()', namespaces=NS)).strip()


def make_rels(entries):
    root = E.Element(f'{{{PKG}}}Relationships', nsmap={None: PKG})
    for index, (kind, target) in enumerate(entries, 1):
        E.SubElement(root, f'{{{PKG}}}Relationship', Id=f'rId{index}', Type=f'{R}/{kind}', Target='/' + target)
    return serialize(root)


def update_counter(data, position, total):
    root = parse(data)
    counters = root.xpath('//p:sp[p:nvSpPr/p:cNvPr[@name="Slide number"]]', namespaces=NS)
    if not counters and root.xpath('//p:cNvPr[@name="Project name"]', namespaces=NS):
        return data  # The title remains included in the count, without a visible counter.
    if len(counters) != 1:
        raise ValueError(f'Expected one named slide counter, found {len(counters)}')
    texts = counters[0].xpath('.//a:t/text()', namespaces=NS)
    if len(texts) != 1 or not re.fullmatch(r'\d+ / \d+', texts[0]):
        raise ValueError(f'Unsupported counter representation: {texts}')
    old = ('>' + texts[0] + '<').encode()
    if data.count(old) != 1:
        raise ValueError('Counter text is not unique in the slide XML')
    return data.replace(old, f'>{position} / {total}<'.encode(), 1)


def archive(base, removed_positions, divider_source, output, report_path=None):
    if output.resolve() == base.resolve() or (divider_source and output.resolve() == divider_source.resolve()):
        raise ValueError('Use a new output path')
    with zipfile.ZipFile(base) as archive_file:
        infos = archive_file.infolist()
        parts = {info.filename: archive_file.read(info.filename) for info in infos}
    presentation = parse(parts['ppt/presentation.xml'])
    listing = presentation.find(f'{{{P}}}sldIdLst')
    entries = list(listing)
    original_order = slide_parts(parts)
    divider_indices = [i for i, part in enumerate(original_order) if words(parts, part).upper() == 'APPENDIX']
    if len(divider_indices) > 1:
        raise ValueError('More than one appendix divider')
    split = divider_indices[0] if divider_indices else len(entries)
    selected = sorted(set(removed_positions))
    if not selected or any(i < 1 or i > split for i in selected):
        raise ValueError('Only slides in the main talk can be archived')
    main = [e for i, e in enumerate(entries[:split], 1) if i not in selected]
    removed = [entries[i - 1] for i in selected]
    prior_archive = entries[split + 1:] if divider_indices else []
    added_parts = []

    if divider_indices:
        divider_entry = entries[split]
        divider_part = original_order[split]
    else:
        if not divider_source:
            raise ValueError('An authored divider source is required for the first removal')
        with zipfile.ZipFile(divider_source) as authored:
            authored_parts = {name: authored.read(name) for name in authored.namelist()}
        authored_dividers = [part for part in slide_parts(authored_parts) if words(authored_parts, part).upper() == 'APPENDIX']
        if len(authored_dividers) != 1:
            raise ValueError('Authored source needs one word-only APPENDIX slide')
        authored_slide = authored_dividers[0]
        authored_note = next(target for kind, target in relationships(authored_parts, authored_slide).values() if kind == 'notesSlide')
        for part in [authored_slide, authored_note]:
            if any(key.startswith(f'{{{R}}}') for node in parse(authored_parts[part]).iter() for key in node.attrib):
                raise ValueError('Divider contains relationship-bearing assets')
        layout = next(target for kind, target in relationships(parts, original_order[0]).values() if kind == 'slideLayout')
        if parse(parts[layout]).xpath('//p:sp|//p:pic|//p:graphicFrame', namespaces=NS):
            raise ValueError('Base divider layout must be blank')
        note_master = next(target for kind, target in relationships(parts, 'ppt/presentation.xml').values() if kind == 'notesMaster')
        number = max(int(m.group(1)) for name in parts if (m := re.fullmatch(r'ppt/slides/slide(\d+)\.xml', name))) + 1
        while f'ppt/notesSlides/notesSlide{number}.xml' in parts:
            number += 1
        divider_part = f'ppt/slides/slide{number}.xml'
        note_part = f'ppt/notesSlides/notesSlide{number}.xml'
        additions = {
            divider_part: authored_parts[authored_slide],
            rel_part(divider_part): make_rels([('slideLayout', layout), ('notesSlide', note_part)]),
            note_part: authored_parts[authored_note],
            rel_part(note_part): make_rels([('slide', divider_part), ('notesMaster', note_master)]),
        }
        parts.update(additions)
        added_parts = list(additions)
        rels_root = parse(parts['ppt/_rels/presentation.xml.rels'])
        used_ids = {rel.attrib['Id'] for rel in rels_root}
        rel_id = 'rIdAppendixDivider'
        while rel_id in used_ids:
            rel_id += 'X'
        E.SubElement(rels_root, f'{{{PKG}}}Relationship', Id=rel_id, Type=f'{R}/slide', Target='/' + divider_part)
        parts['ppt/_rels/presentation.xml.rels'] = serialize(rels_root)
        divider_entry = E.Element(f'{{{P}}}sldId', id=str(max(int(e.attrib['id']) for e in entries) + 1))
        divider_entry.set(f'{{{R}}}id', rel_id)
        content_types = parse(parts['[Content_Types].xml'])
        for part, kind in [(divider_part, 'slide'), (note_part, 'notesSlide')]:
            E.SubElement(content_types, f'{{{CT}}}Override', PartName='/' + part, ContentType=f'application/vnd.openxmlformats-officedocument.presentationml.{kind}+xml')
        parts['[Content_Types].xml'] = serialize(content_types)

    new_entries = main + [divider_entry] + prior_archive + removed
    for entry in list(listing):
        listing.remove(entry)
    for entry in new_entries:
        listing.append(deepcopy(entry))
    parts['ppt/presentation.xml'] = serialize(presentation)
    new_order = slide_parts(parts)
    for position, part in enumerate(new_order, 1):
        if part == divider_part:
            if words(parts, part).upper() != 'APPENDIX':
                raise ValueError('Divider must contain only APPENDIX')
            continue
        parts[part] = update_counter(parts[part], position, len(main))
    if 'docProps/app.xml' in parts:
        app = parse(parts['docProps/app.xml'])
        for name, value in [('Slides', len(new_order)), ('Notes', sum(bool(re.fullmatch(r'ppt/notesSlides/notesSlide\d+\.xml', p)) for p in parts))]:
            element = app.find(f'{{{APP}}}{name}')
            if element is not None:
                element.text = str(value)
        parts['docProps/app.xml'] = serialize(app)
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, 'x', compression=zipfile.ZIP_DEFLATED) as final:
        for info in infos:
            final.writestr(info, parts[info.filename])
        for part in added_parts:
            final.writestr(part, parts[part])
    report = {
        'total_slides': len(new_order),
        'main_slides': len(main),
        'numbering_total': len(main),
        'divider_slide': len(main) + 1,
        'archived_slides': len(prior_archive) + len(removed),
        'moved': [{'from': old, 'to': new_order.index(original_order[old - 1]) + 1, 'part': original_order[old - 1]} for old in selected],
        'original_to_new': {str(i + 1): new_order.index(part) + 1 for i, part in enumerate(original_order)},
        'native_table_slides': [i + 1 for i, part in enumerate(new_order) if parse(parts[part]).xpath('//a:tbl', namespaces=NS)],
    }
    if report_path:
        report_path.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, required=True)
    parser.add_argument('--slide', type=int, action='append', required=True)
    parser.add_argument('--divider-source', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    archive(args.base, args.slide, args.divider_source, args.output, args.report)


if __name__ == '__main__':
    main()
