"""Finite arithmetic/access checks for the PD-1972 semantic review.

This evaluates formulas transcribed from the saved MLIR. It does not interpret
MLIR, compile a kernel, execute an NPU or prove whole-program equivalence.
Run with Python 3; stdout is the complete JSON result.
"""
import json
from pathlib import Path


def extent(start, tile, limit):
    return max(0, min(tile, min(start + tile, max(start, limit)) - start))


def subblock_rows(start, limit, subblock):
    rows = extent(start, 16, limit)
    return min(rows - min(subblock * 8, rows), 8)


def a_read_addresses(pid, limit):
    # Union of A-element addresses across the four K tiles and two AIV
    # subblocks. Repeated reads in eight N iterations have the same addresses.
    start = pid * 16
    return {
        (start + subblock * 8 + row) * 128 + k + column
        for subblock in range(2)
        for row in range(subblock_rows(start, limit, subblock))
        for k in (0, 32, 64, 96)
        for column in range(32)
    }


def main():
    here = Path(__file__).resolve().parent
    accepted142 = (here.parent / 's142.after.mlir').read_text()
    accepted148 = (here.parent / 's148.after.mlir').read_text()
    ref142 = (here / 's142.genuine-reference.module.mlir').read_text()
    # Tie the key bounds discrepancy and speculation finding to stored text.
    assert '%58 = arith.maxsi %21, %c32 : index' in ref142
    assert '%58 = arith.maxsi %21, %c128 : index' in accepted142
    assert '%109 = arith.muli %arg15, %c32_i32 : i32' in accepted142
    assert '%24 = memref.load %reinterpret_cast[%c0]' in accepted148
    assert accepted148.index('%24 = memref.load %reinterpret_cast[%c0]') < accepted148.rindex('scf.for %arg12')

    n_tiles = []
    for n in range(8):
        start = 16 * n
        # s124 uses this expression without the outer clamp.
        copy_width = min(start + 16, max(start, 128)) - start
        assert copy_width == 16
        n_tiles.append({'n_tile': n, 'start': start, 'copy_width': copy_width})

    cube_tiles = []
    for n in range(8):
        for k in (0, 32, 64, 96):
            width = extent(16 * n, 16, 128)
            height = extent(k, 32, 128)
            assert (height, width) == (32, 16)
            cube_tiles.append({'n_tile': n, 'k_start': k, 'height': height,
                               'width': width, 'padding_guard': height < 32 or width < 16})

    # ND2NZ destination view is identical when its dynamic dimensions are 2,2.
    dynamic_destination = {i*256+j*128+k*8+l for i in range(2)
                           for j in range(2) for k in range(16) for l in range(8)}
    assert dynamic_destination == set(range(512))

    # AIC consumes middle K starts 32,64; the pipelined AIV preloads 64,96.
    aiv_middle = [{'iv': iv, 'k_start': iv*32, 'width': extent(iv*32, 32, 128)}
                  for iv in range(2, 4)]
    assert [v['width'] for v in aiv_middle] == [32, 32]

    fixture_rows = []
    for pid in (0, 1):
        for sb in (0, 1):
            old = subblock_rows(pid*16, 32, sb)
            new = subblock_rows(pid*16, 128, sb)
            assert old == new == 8
            fixture_rows.append({'pid': pid, 'subblock': sb, 'original': old, 'candidate': new})
        assert a_read_addresses(pid, 32) == a_read_addresses(pid, 128)

    # Concrete expanded-launch access counterexample. This is outside the
    # fixture launcher (which uses grid=2, num_progs=2), but keeps M=N=K fixed.
    original = a_read_addresses(2, 32)
    candidate = a_read_addresses(2, 128)
    assert not original
    assert len(candidate) == 16*128
    assert min(candidate) == 32*128
    assert max(candidate) == 48*128-1
    assert all(addr >= 32*128 for addr in candidate)
    assert extent(32, 16, 32) == 0  # unchanged output-row mask

    fill_destination = set(range(3744, 4256))
    copy_destination = set(range(3744, 3744 + 8*16*4))
    copy_source = set(range(3232, 3232 + 8*16*4))
    assert fill_destination == copy_destination
    assert not copy_source & copy_destination

    # Register-value idempotence only, not hardware timing or helper behavior.
    mask = (1 << 64)-1
    def ctrl(value):
        return (value & (mask ^ (1 << 60))) | (1 << 48)
    for value in (0, mask, 1 << 60, 1 << 48, 0x0123456789ABCDEF):
        assert ctrl(ctrl(value)) == ctrl(value)

    result = {
        'scope': 'Finite formula/access checks only; no MLIR execution or NPU validation.',
        's124': {'n_tile_cases': n_tiles, 'overwritten_bytes': len(fill_destination),
                 'copy_source_and_destination_disjoint': True},
        's142_aic': {'tile_cases': cube_tiles, 'destination_elements': len(dynamic_destination)},
        's142_aiv': {'middle_preload_cases': aiv_middle, 'fixture_row_cases': fixture_rows,
                    'expanded_launch_access_counterexample': {
                        'assumptions': 'M32 N128 K128; grid=(3,); num_progs=3; A allocated as 32x128; consider pid=2.',
                        'original_unique_A_reads': 0,
                        'candidate_unique_A_reads': len(candidate),
                        'first_candidate_float_index': min(candidate),
                        'last_candidate_float_index': max(candidate),
                        'allocated_float_indices': [0, 4095],
                        'unchanged_output_row_count': 0,
                        'executed_on_device': False}},
        'ctrl': {'sampled_register_value_idempotence': True,
                 'hardware_equivalence_or_timing_proof': False},
        'all_checks_passed': True,
    }
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
