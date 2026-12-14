#!/usr/bin/env python3
"""Integrate the native PoC insert without re-exporting unaffected slides.

This assembles already-authored OOXML content. Artifact Tool remains the source
of the editable slide bodies and the final import/validation check.
"""
import argparse
from copy import deepcopy
import hashlib
import importlib.util
import json
from pathlib import Path
import posixpath
import re
import zipfile


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_package(path):
    with zipfile.ZipFile(path) as z:
        return z.infolist(), {i.filename: z.read(i.filename) for i in z.infolist()}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('base', 'evidence', 'plan', 'output', 'report', 'helper'):
        p.add_argument('--' + name, type=Path, required=True)
    args = p.parse_args()
    if args.output.exists() or args.output.resolve() in (args.base.resolve(), args.evidence.resolve()):
        raise ValueError('Use a new output file')
    spec = importlib.util.spec_from_file_location('archive_slides', args.helper)
    H = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(H)
    E = H.E
    infos, parts = read_package(args.base)
    _, donor = read_package(args.evidence)
    original = dict(parts)
    plan = json.loads(args.plan.read_text())
    assert digest(args.base.read_bytes()) == plan['base_sha256'], 'Base deck changed'
    assert digest(args.evidence.read_bytes()) == plan['evidence_sha256'], 'Evidence insert changed'
    order = plan['order']
    base_order, donor_order = H.slide_parts(parts), H.slide_parts(donor)
    assert sorted(i['base'] for i in order if 'base' in i) == list(range(1, len(base_order) + 1))
    assert sorted(i['evidence'] for i in order if 'evidence' in i) == [1, 2]
    assert H.parse(parts['ppt/presentation.xml']).find(f'{{{H.P}}}sldSz').attrib == H.parse(donor['ppt/presentation.xml']).find(f'{{{H.P}}}sldSz').attrib
    layout = next(t for k, t in H.relationships(parts, base_order[0]).values() if k == 'slideLayout')
    assert not H.parse(parts[layout]).xpath('//p:sp|//p:pic|//p:graphicFrame', namespaces=H.NS), 'Base layout must be blank'
    master = next(t for k, t in H.relationships(parts, 'ppt/presentation.xml').values() if k == 'notesMaster')
    assert parts.get('ppt/tableStyles.xml') == donor.get('ppt/tableStyles.xml'), 'Table styles differ'
    content_types = H.parse(parts['[Content_Types].xml'])
    donor_ct = H.parse(donor['[Content_Types].xml'])
    overrides = {e.get('PartName').lstrip('/'): e.get('ContentType') for e in donor_ct if E.QName(e).localname == 'Override'}
    defaults = {e.get('Extension'): e.get('ContentType') for e in donor_ct if E.QName(e).localname == 'Default'}
    new_parts = []
    mapping = {}
    next_slide = max(int(re.fullmatch(r'ppt/slides/slide(\d+)\.xml', n)[1]) for n in parts if re.fullmatch(r'ppt/slides/slide(\d+)\.xml', n)) + 1
    for n, source in enumerate(donor_order, next_slide):
        mapping[source] = f'ppt/slides/slide{n}.xml'
        note = next(t for k, t in H.relationships(donor, source).values() if k == 'notesSlide')
        mapping[note] = f'ppt/notesSlides/notesSlide{n}.xml'
    shared = {}
    for source in donor_order:
        for kind, target in H.relationships(donor, source).values():
            if kind == 'slideLayout':
                shared[target] = layout
            if kind == 'notesSlide':
                shared.update({t: master for k, t in H.relationships(donor, target).values() if k == 'notesMaster'})
    imported = set()
    allowed = {'slide', 'notesSlide', 'slideLayout', 'notesMaster', 'chart', 'package'}

    def allocate(source):
        if source not in mapping:
            folder, basename = posixpath.split(source)
            target = posixpath.join(folder, 'poc-' + basename)
            i = 1
            while target in parts or target in mapping.values():
                i += 1
                target = posixpath.join(folder, f'poc-{i}-' + basename)
            mapping[source] = target
        return mapping[source]

    def add_content_type(source, target):
        ctype = overrides.get(source) or defaults.get(posixpath.splitext(source)[1].lstrip('.'))
        if not ctype:
            raise ValueError('Missing source content type: ' + source)
        E.SubElement(content_types, f'{{{H.CT}}}Override', PartName='/' + target, ContentType=ctype)

    def copy_part(source):
        if source in shared:
            return shared[source]
        target = allocate(source)
        if source in imported:
            return target
        imported.add(source)  # Register before following the notes-to-slide cycle.
        if target in parts:
            raise ValueError('Part collision: ' + target)
        parts[target] = donor[source]
        new_parts.append(target)
        add_content_type(source, target)
        rel_source = H.rel_part(source)
        if rel_source in donor:
            rels = H.parse(donor[rel_source])
            for rel in rels:
                kind = rel.get('Type').rsplit('/', 1)[-1]
                if kind not in allowed:
                    raise ValueError('Unexpected donor relationship: ' + kind)
                if rel.get('TargetMode') == 'External':
                    continue
                old_target = rel.get('Target')
                resolved = old_target.lstrip('/') if old_target.startswith('/') else posixpath.normpath(posixpath.join(posixpath.dirname(source), old_target))
                new_target = copy_part(resolved)
                rel.set('Target', '/' + new_target)
            rel_target = H.rel_part(target)
            parts[rel_target] = H.serialize(rels)
            new_parts.append(rel_target)
        return target

    for source in donor_order:
        copy_part(source)

    presentation = H.parse(parts['ppt/presentation.xml'])
    listing = presentation.find(f'{{{H.P}}}sldIdLst')
    base_entries = list(listing)
    rels = H.parse(parts['ppt/_rels/presentation.xml.rels'])
    next_id = max(int(e.get('id')) for e in base_entries) + 1
    used_ids = {e.get('Id') for e in rels}
    evidence_entries = {}
    for index, source in enumerate(donor_order, 1):
        rid = f'rIdPoCEvidence{index}'
        assert rid not in used_ids
        E.SubElement(rels, f'{{{H.PKG}}}Relationship', Id=rid, Type=f'{H.R}/slide', Target='/' + mapping[source])
        entry = E.Element(f'{{{H.P}}}sldId', id=str(next_id))
        entry.set(f'{{{H.R}}}id', rid)
        evidence_entries[index] = entry
        next_id += 1
    for entry in list(listing):
        listing.remove(entry)
    listing.extend(deepcopy(base_entries[item['base'] - 1] if 'base' in item else evidence_entries[item['evidence']]) for item in order)
    parts['ppt/presentation.xml'] = H.serialize(presentation)
    parts['ppt/_rels/presentation.xml.rels'] = H.serialize(rels)
    parts['[Content_Types].xml'] = H.serialize(content_types)
    new_order = H.slide_parts(parts)
    dividers = [i + 1 for i, part in enumerate(new_order) if H.words(parts, part) == 'APPENDIX']
    assert len(dividers) == 1
    total = dividers[0] - 1
    for position, part in enumerate(new_order, 1):
        if position != dividers[0]:
            parts[part] = H.update_counter(parts[part], position, total)
    edited_parts = set()
    for amend in plan.get('text_amendments', []):
        part = base_order[amend['base_slide'] - 1]
        if amend.get('notes'):
            part = next(t for k, t in H.relationships(parts, part).values() if k == 'notesSlide')
        root = H.parse(parts[part])
        matches = root.xpath('//a:t[text()=$old]', namespaces=H.NS, old=amend['old'])
        assert len(matches) == 1, amend
        matches[0].text = amend['new']
        parts[part] = H.serialize(root)
        edited_parts.add(part)
    if 'docProps/app.xml' in parts:
        app = H.parse(parts['docProps/app.xml'])
        for name in ('Slides', 'Notes'):
            e = app.find(f'{{{H.APP}}}{name}')
            if e is not None:
                e.text = str(len(new_order))
        parts['docProps/app.xml'] = H.serialize(app)

    # Strong preservation check: every existing non-order/non-amended part is
    # byte-identical. On reordered slides only the named counter may differ.
    package_edits = {'ppt/presentation.xml', 'ppt/_rels/presentation.xml.rels', '[Content_Types].xml', 'docProps/app.xml'} | edited_parts
    for part, data in original.items():
        if part in package_edits:
            continue
        expected = H.update_counter(data, new_order.index(part) + 1, total) if part in base_order and H.words(original, part) != 'APPENDIX' else data
        assert parts[part] == expected, 'Unexpected change to existing package part: ' + part
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.output, 'x', compression=zipfile.ZIP_DEFLATED) as z:
        for info in infos:
            z.writestr(info, parts[info.filename])
        for part in new_parts:
            z.writestr(part, parts[part])
    report = {
        'base_sha256': digest(args.base.read_bytes()), 'evidence_sha256': digest(args.evidence.read_bytes()),
        'candidate_sha256': digest(args.output.read_bytes()),
        'total_slides': len(new_order), 'numbering_total': total, 'divider_slide': dividers[0],
        'original_to_new': {str(i + 1): new_order.index(part) + 1 for i, part in enumerate(base_order)},
        'native_table_slides': [i+1 for i, part in enumerate(new_order) if H.parse(parts[part]).xpath('//a:tbl', namespaces=H.NS)],
        'native_chart_slides': [i+1 for i, part in enumerate(new_order) if H.parse(parts[part]).xpath('//*[local-name()="chart"]')],
        'new_resource_mapping': mapping,
        'explicitly_amended_parts': sorted(edited_parts),
        'unchanged_parts_verified': True,
        'slides': [{'position': i + 1, 'title': ' '.join(H.parse(parts[part]).xpath('//p:sp[p:nvSpPr/p:cNvPr[@name="Title" or @name="Appendix divider"]]//a:t/text()', namespaces=H.NS)), 'part': part} for i, part in enumerate(new_order)],
    }
    args.report.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ('total_slides', 'numbering_total', 'divider_slide', 'native_table_slides', 'native_chart_slides', 'unchanged_parts_verified')}))


if __name__ == '__main__':
    main()
