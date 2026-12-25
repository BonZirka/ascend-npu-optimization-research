"""Optchain tests: per-pass checkpoint chain over a synthetic pipeline."""
import hashlib
import json
import os
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from aof import cli, optchain, roundtrip
from hivm_fakes import FIXTURE, make_toolchain, run_prepare, read_store

INPUT = """module attributes {hivm.module_core_type = 0} {
  func.func @demo_kernel() {
    "useless.op"() : () -> ()
    "work.op"() : () -> ()
    return
  }
  func.func private @helper() {
    return
  }
}
"""

KERNEL_AFTER_A = INPUT.replace('    "useless.op"() : () -> ()\n', "")

KERNEL_FRAGMENT_AFTER_B = """func.func @demo_kernel() {
  "marked.op"() : () -> ()
  "work.op"() : () -> ()
  return
}
"""

STATE_AFTER_B = """module attributes {hivm.module_core_type = 0} {
func.func @demo_kernel() {
  "marked.op"() : () -> ()
  "work.op"() : () -> ()
  return
}
  func.func private @helper() {
    return
  }
}"""

STATE_AFTER_C = STATE_AFTER_B.replace(
    "module attributes {hivm.module_core_type = 0}",
    "module attributes {hivm.module_core_type = 0, final = true}")

STATS_TEXT = """
===-------------------------------------------------------------------------===
                         ... Pass statistics report ...
===-------------------------------------------------------------------------===
PassA
  (S) 1 some.stat
"""

# Canned compiler output: dump 1 = module (PassA) trailing a statistics report
# (the splitter must truncate there), dump 2 = fragment (PassB, @kernel),
# dump 3 = module (PassC).
CAPTURE_OUTPUT = (
    "// -----// IR Dump After PassA (pass-a) //----- //\n"
    + KERNEL_AFTER_A + STATS_TEXT
    + "// -----// IR Dump After PassB (pass-b) //----- //\n"
    + KERNEL_FRAGMENT_AFTER_B + "\n"
    + "// -----// IR Dump After PassC (pass-c) //----- //\n"
    + STATE_AFTER_C + "\n"
)

COMPILER_CAPTURE = '''#!/usr/bin/env python3
import os, pathlib, sys
if sys.argv[1] == '--version':
    print('stand-in compiler')
    raise SystemExit
out = pathlib.Path(sys.argv[sys.argv.index('-o') + 1])
out.write_bytes(pathlib.Path(sys.argv[1]).read_bytes())
sys.stdout.write(open(os.environ['AOF_CAPTURE_OUTPUT']).read())
'''

# The fake bishengir-opt applies the pipeline's single named transform.
OPT_SCRIPT = '''#!/usr/bin/env python3
import pathlib, sys
args = sys.argv[1:]
inp = pathlib.Path(args[0])
out = pathlib.Path(args[args.index('-o') + 1])
pipe = next(a for a in args if a.startswith('-pass-pipeline='))
text = inp.read_text()
if 'poison.op' in text:
    sys.stderr.write('poison marker rejected\\n')
    raise SystemExit(1)
if 'pass-a' in pipe:
    text = text.replace('    "useless.op"() : () -> ()\\n', '')
elif 'pass-b' in pipe:
    text = text.replace('    "work.op"() : () -> ()',
                        '  "marked.op"() : () -> ()\\n  "work.op"() : () -> ()')
elif 'pass-c' in pipe:
    text = text.replace('module attributes {hivm.module_core_type = 0}',
                        'module attributes {hivm.module_core_type = 0, final = true}')
out.write_text(text)
'''


def opt_toolchain(root: Path) -> Path:
    tools = make_toolchain(root)
    opt = tools / "bishengir-opt"
    opt.write_text(OPT_SCRIPT)
    opt.chmod(0o755)
    compiler = tools / "bishengir-compile"
    compiler.write_text(COMPILER_CAPTURE)
    compiler.chmod(0o755)
    return tools


STATE_AFTER_SPLITX_U = KERNEL_AFTER_A.replace(
    '    "work.op"() : () -> ()',
    '    "split.mark"() : () -> ()\n    "work.op"() : () -> ()')

STATE_AFTER_C_U = STATE_AFTER_SPLITX_U.replace(
    "module attributes {hivm.module_core_type = 0}",
    "module attributes {hivm.module_core_type = 0, final = true}")

CAPTURE_OUTPUT_U = (
    "// -----// IR Dump After PassA (pass-a) //----- //\n"
    + KERNEL_AFTER_A + "\n"
    + "// -----// IR Dump After SplitX (splitx) //----- //\n"
    + STATE_AFTER_SPLITX_U + "\n"
    + "// -----// IR Dump After PassC (pass-c) //----- //\n"
    + STATE_AFTER_C_U + "\n"
)

OPT_SCRIPT_U = OPT_SCRIPT.replace(
    "if 'poison.op' in text:",
    "if 'splitx' in pipe:\n"
    "    sys.stderr.write('LLVM ERROR: unsupported op to get out operands\\n')\n"
    "    raise SystemExit(1)\n"
    "if 'poison.op' in text:")


class OptchainUnreplayableTest(unittest.TestCase):
    def _prepare(self, root: Path) -> Path:
        fixture = root / "launch.py"
        fixture.write_text(FIXTURE)
        tools = opt_toolchain(root)
        (tools / "bishengir-opt").write_text(OPT_SCRIPT_U)
        work, status = run_prepare(root, fixture, tools)
        self.assertEqual(status, 0)
        (work / "prepare" / "kernel.ttadapter.mlir").write_text(INPUT)
        capture_file = root / "capture-output.txt"
        capture_file.write_text(CAPTURE_OUTPUT_U)
        os.environ["AOF_CAPTURE_OUTPUT"] = str(capture_file)
        self.addCleanup(os.environ.pop, "AOF_CAPTURE_OUTPUT", None)
        return work

    def test_capture_marks_unreplayable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = self._prepare(root)
            self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
            store = read_store(work)
            chain = store.read_any("optchain/chain")
            self.assertEqual([m["arg"] for m in chain["steps"]],
                             ["pass-a", "splitx", "pass-c"])
            mid = chain["steps"][1]
            self.assertTrue(mid["unreplayable"])
            self.assertEqual(mid["oracle_state"].strip(), STATE_AFTER_SPLITX_U.strip())
            self.assertFalse(chain["steps"][0]["unreplayable"])

    def test_advance_crosses_via_oracle(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = self._prepare(root)
            self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
            store = read_store(work)
            chain = store.read_any("optchain/chain")
            edited = INPUT.replace('"work.op"', '"edited.op"')
            state, failed = optchain.advance_chain(
                chain["steps"], edited, 0, 3, Path(root) / "tools" / "bishengir-opt",
                work / "adv-u")
            self.assertIsNone(failed)
            self.assertEqual(state.strip(), STATE_AFTER_C_U.strip())

    def test_finish_refuses_to_cross_unreplayable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = self._prepare(root)
            self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
            store = read_store(work)
            chain = store.read_any("optchain/chain")
            tools = root / "tools"
            stock_sha = hashlib.sha256(store.read_any("prepare/kernel.npubin")).hexdigest()
            verdict = optchain.finish_chain(
                chain["steps"], INPUT, 0, chain.get("module_attrs"),
                tools / "bishengir-opt", [str(tools / "hivmc"), "in", "-o", "out.o"],
                stock_sha, work / "fin-u")
            self.assertEqual(verdict["verdict"], "invalid")
            self.assertIn("unreplayable", verdict["error"])

    def test_finish_after_unreplayable_works(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = self._prepare(root)
            self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
            store = read_store(work)
            chain = store.read_any("optchain/chain")
            tools = root / "tools"
            stock_sha = hashlib.sha256(store.read_any("prepare/kernel.npubin")).hexdigest()
            verdict = optchain.finish_chain(
                chain["steps"], STATE_AFTER_SPLITX_U, 2, chain.get("module_attrs"),
                tools / "bishengir-opt", [str(tools / "hivmc"), "in", "-o", "out.o"],
                stock_sha, work / "fin-u2")
            self.assertEqual(verdict["verdict"], "identity")

    def test_sequence_guard(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = self._prepare(root)
            self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
            with self.assertRaises(SystemExit):
                cli.main(["optchain-sequence", str(work), "--boundaries", "2"])


class OptchainTest(unittest.TestCase):
    def _prepare(self, root: Path) -> Path:
        fixture = root / "launch.py"
        fixture.write_text(FIXTURE)
        tools = opt_toolchain(root)
        work, status = run_prepare(root, fixture, tools)
        self.assertEqual(status, 0)
        # the synthetic chain input: the canned dumps are derived from it
        (work / "prepare" / "kernel.ttadapter.mlir").write_text(INPUT)
        capture_file = root / "capture-output.txt"
        capture_file.write_text(CAPTURE_OUTPUT)
        os.environ["AOF_CAPTURE_OUTPUT"] = str(capture_file)
        self.addCleanup(os.environ.pop, "AOF_CAPTURE_OUTPUT", None)
        return work

    def test_split_collapse_and_states(self):
        dumps = optchain.split_dumps(CAPTURE_OUTPUT)
        self.assertEqual([d["arg"] for d in dumps], ["pass-a", "pass-b", "pass-c"])
        self.assertTrue(dumps[0]["text"].startswith("module"))
        self.assertNotIn("Pass statistics", dumps[0]["text"])
        invocations = optchain.collapse(dumps)
        self.assertEqual([i["arg"] for i in invocations], ["pass-a", "pass-b", "pass-c"])
        self.assertEqual([i["level"] for i in invocations], [1, 2, 1])

    def test_expansion_inserts_device_spec_stage(self):
        invs = [{"arg": "convert-hfusion-to-hivm", "level": 1, "dumps": []},
                {"arg": "cse", "level": 1, "dumps": []}]
        command = ["bishengir-compile", "in.mlir", "--target=Ascend950",
                   "--custom-aic-number=28", "--custom-aiv-number=56",
                   "--enable-triton-kernel-compile=true"]
        expanded = optchain._expand_invocations(invs, command)
        self.assertEqual([i["arg"] for i in expanded],
                         ["hacc-append-device-spec", "convert-hfusion-to-hivm", "cse"])
        spec = expanded[0]
        self.assertTrue(spec["inserted"])
        self.assertEqual(spec["opts"],
                         "target=Ascend950 custom-aic-number=28 custom-aiv-number=56")
        # the conversion carries the driver's macro-instr map mode as a hint
        self.assertEqual(expanded[1]["opts"], "mm-map-mode=macro_instr")
        # and the hint participates in candidate probing, first
        cands = optchain.candidates_for("convert-hfusion-to-hivm",
                                        hint=expanded[1]["opts"])
        self.assertEqual(cands[0], "mm-map-mode=macro_instr")

    def test_expansion_noop_without_target_flag(self):
        invs = [{"arg": "convert-hfusion-to-hivm", "level": 1, "dumps": []}]
        expanded = optchain._expand_invocations(invs, ["bishengir-compile", "in.mlir"])
        self.assertEqual([i["arg"] for i in expanded], ["convert-hfusion-to-hivm"])
        self.assertNotIn("opts", expanded[0])

    def test_expansion_hints_bind_workspace_sub_workspace(self):
        """The driver's hivmWorkspacePipeline constructs
        hivm-bind-workspace-arg with enableSubWorkspace=true (the
        sub-workspace argument insertion the dumps show); the pass default
        is false, so a bare replay inserts nothing and diverges."""
        invs = [{"arg": "hivm-bind-workspace-arg", "level": 2, "dumps": []}]
        expanded = optchain._expand_invocations(invs, ["bishengir-compile", "in.mlir"])
        self.assertEqual(expanded[0]["opts"], "enable-sub-workspace=true")

    def test_expansion_hints_vector_to_hivmave_triton_compile(self):
        """The AVE pipeline wires
        ConvertVectorToHIVMAVEOptions.enableTritonCompile =
        hivmAVEPipelineOptions.enableTritonKernelCompile
        (HIVMAVEPipelines.cpp); the pass default is false, and the flag
        changes the RMW-reduction conversion (step 137: our form emitted a
        vload <BRC_B32> + cast chain feeding the reduction, the driver's a
        direct reduction + masked_store <ONEPT_B32>)."""
        invs = [{"arg": "convert-vector-to-hivmave", "level": 1, "dumps": []}]
        command = ["bishengir-compile", "in.mlir",
                   "--enable-triton-kernel-compile=true"]
        expanded = optchain._expand_invocations(invs, command)
        self.assertEqual(expanded[0]["opts"], "enable-triton-compile=true")

    def test_expansion_hints_insert_anchors_cleanup_on_second_occurrence(self):
        """The driver runs hivm-insert-anchors-and-backup twice: the first
        occurrence stamps anchors and creates the backup, the second runs
        in the self-inverse cleanup mode that strips both artifacts before
        lowering (InsertAnchorsAndBackup.cpp).  A bare replay of the second
        occurrence re-inserts anchors instead of erasing them."""
        invs = [{"arg": "hivm-insert-anchors-and-backup", "level": 1, "dumps": []},
                {"arg": "hivm-mark-real-core-type", "level": 2, "dumps": []},
                {"arg": "hivm-insert-anchors-and-backup", "level": 1, "dumps": []}]
        expanded = optchain._expand_invocations(invs, ["bishengir-compile", "in.mlir"])
        self.assertNotIn("opts", expanded[0])
        self.assertEqual(expanded[2]["opts"], "cleanup=true")

    def test_expansion_hints_aggregated_decompose_phase_per_occurrence(self):
        """The driver's post-bufferization pipeline runs
        hivm-aggregated-decompose-op once per DecomposePhase
        (HIVMPipelines.cpp); each op carries its own phase and only the
        matching occurrence decomposes it (ND2NZOp =
        after-infer-hivm-data-layout).  A bare replay runs NO_CONSTRAINT,
        which decomposes only no-constraint ops — the nd2nz init_condition
        extraction never happens.  Only the dump-bearing occurrences are
        visible in the stream; this kernel's mapping is [before-hivm-align,
        after-infer-hivm-data-layout]."""
        invs = [{"arg": "hivm-aggregated-decompose-op", "level": 2, "dumps": []},
                {"arg": "cse", "level": 1, "dumps": []},
                {"arg": "hivm-aggregated-decompose-op", "level": 2, "dumps": []}]
        expanded = optchain._expand_invocations(invs, ["bishengir-compile", "in.mlir"])
        self.assertEqual(expanded[0]["opts"],
                         "decompose-phase=before-hivm-align")
        self.assertEqual(expanded[2]["opts"],
                         "decompose-phase=after-infer-hivm-data-layout")

    def test_expansion_hints_tensor_copy_insertion_from_pipeline(self):
        """The driver's bufferization pipeline constructs
        OneShotBufferizationOptions with allowReturnAllocsFromLoops,
        allowUnknownOps, bufferizeFunctionBoundaries = true and
        AnalysisHeuristic::TopDown (HIVMBufferizationPipeline.cpp); the
        pass defaults differ (false/false/false/bottom-up), which moves
        where RaW-conflict copies land."""
        invs = [{"arg": "tensor-copy-insertion", "level": 1, "dumps": []}]
        expanded = optchain._expand_invocations(invs, ["bishengir-compile", "in.mlir"])
        opts = expanded[0]["opts"]
        self.assertIn("allow-return-allocs-from-loops=true", opts)
        self.assertIn("allow-unknown-ops=true", opts)
        self.assertIn("bufferize-function-boundaries=true", opts)
        self.assertIn("analysis-heuristic=top-down", opts)
        # the same options object feeds bufferize-module-op: its
        # setFunctionBoundaryTypeConversion(IdentityLayoutMap) maps to the
        # CLI spelling; the pass default is infer-layout-map, which
        # manufactures dynamic layout maps at function boundaries
        invs = [{"arg": "bufferize-module-op", "level": 1, "dumps": []}]
        expanded = optchain._expand_invocations(invs, ["bishengir-compile", "in.mlir"])
        self.assertEqual(expanded[0]["opts"],
                         "function-boundary-type-conversion=identity-layout-map")

    MODULE_TWO_FUNCS = (
        'module {\n'
        '  func.func @f_a() {\n'
        '    return\n'
        '  }\n'
        '  func.func @f_b() {\n'
        '    return\n'
        '  }\n'
        '}\n'
    )

    # fake pass: appends a marker op after EVERY `return` — models a
    # module-wide replay of a func-level pass
    MARKER_OPT = (
        '#!/usr/bin/env python3\n'
        'import sys\n'
        'inp = out = None\n'
        'args = sys.argv[1:]\n'
        'for i, a in enumerate(args):\n'
        '    if a == "-o":\n'
        '        out = args[i + 1]\n'
        '    elif not a.startswith("-") and a.endswith(".mlir"):\n'
        '        inp = inp or a\n'
        'res = []\n'
        'for line in open(inp).read().splitlines():\n'
        '    res.append(line)\n'
        '    if line.strip() == "return":\n'
        '        res.append(\'  "marker.op"() : () -> ()\')\n'
        'open(out, "w").write("\\n".join(res) + "\\n")\n'
    )

    def test_standalone_reverts_untouched_funcs(self):
        """The driver runs func-level passes op-major: one function per
        occurrence, and print-ir-after-change dumps exactly the functions
        the occurrence changed.  A module-wide replay rewrites every
        function, so the replay must revert the bodies of functions the
        occurrence did not process — order-sensitive downstream passes
        (normalize-to-tensor copies feeding bufferization) otherwise see
        IR the driver never had at that point."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            opt = make_toolchain(root) / "bishengir-opt"
            opt.write_text(self.MARKER_OPT)
            opt.chmod(0o755)
            inp = root / "in.mlir"
            inp.write_text(self.MODULE_TWO_FUNCS)
            out = root / "out.mlir"
            dump_a = (
                'func.func @f_a() {\n'
                '  return\n'
                '  "marker.op"() : () -> ()\n'
                '}\n'
            )
            inv = {"arg": "some-pass", "level": 2,
                   "dumps": [{"text": dump_a}]}
            best, error = optchain._replay_standalone(
                opt, inp, inv, None, 0, out, None)
            self.assertIsNotNone(best, error)
            our_text = best[2]
            self.assertIn("marker.op", optchain.extract_func(our_text, "f_a"))
            self.assertNotIn(
                "marker.op", optchain.extract_func(our_text, "f_b"),
                "the replay rewrote a function the occurrence never processed")

    MODULE_READY_UNREADY = (
        'module {\n'
        '  func.func @f_ready() {\n'
        '    return\n'
        '  }\n'
        '  func.func @f_unready() {\n'
        '    "poison.op"() : () -> ()\n'
        '    return\n'
        '  }\n'
        '}\n'
    )

    # fake pass: aborts when it sees the not-yet-ready function's op, else
    # appends a marker after every return — models a func-level pass whose
    # module-wide run fails on IR the driver only feeds it at a LATER
    # occurrence (op-major pipelines)
    POISON_OPT = (
        '#!/usr/bin/env python3\n'
        'import sys\n'
        'inp = out = None\n'
        'args = sys.argv[1:]\n'
        'for i, a in enumerate(args):\n'
        '    if a == "-o":\n'
        '        out = args[i + 1]\n'
        '    elif not a.startswith("-") and a.endswith(".mlir"):\n'
        '        inp = inp or a\n'
        'text = open(inp).read()\n'
        'if "poison.op" in text:\n'
        '    sys.stderr.write("unhandled poison op\\n")\n'
        '    sys.exit(1)\n'
        'res = []\n'
        'for line in text.splitlines():\n'
        '    res.append(line)\n'
        '    if line.strip() == "return":\n'
        '        res.append(\'  "marker.op"() : () -> ()\')\n'
        'open(out, "w").write("\\n".join(res) + "\\n")\n'
    )

    MODULE_DECL_BETWEEN = (
        'module {\n'
        '  func.func @f_a() {\n'
        '    return\n'
        '  }\n'
        '  func.func private @f_decl(f32, memref<?xf32>) attributes {hacc.always_inline}\n'
        '  func.func @f_b() {\n'
        '    return\n'
        '  }\n'
        '}\n'
    )

    def test_revert_skips_function_declarations(self):
        """Bodyless declarations (no `{`) must not participate in the
        op-major revert: func_block scans to the NEXT same-indent `}`,
        so extract_func on a declaration returns the following function's
        body and the restore splice clobbers a dumped function's changes
        (observed: hoist-vstas's hoisted constant reverted by the
        @nd2nz_float declaration's bogus block)."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            opt = make_toolchain(root) / "bishengir-opt"
            opt.write_text(self.MARKER_OPT)
            opt.chmod(0o755)
            inp = root / "in.mlir"
            inp.write_text(self.MODULE_DECL_BETWEEN)
            out = root / "out.mlir"
            dump_b = (
                'func.func @f_b() {\n'
                '  return\n'
                '  "marker.op"() : () -> ()\n'
                '}\n'
            )
            inv = {"arg": "some-pass", "level": 2,
                   "dumps": [{"text": dump_b}]}
            best, error = optchain._replay_standalone(
                opt, inp, inv, None, 0, out, None)
            self.assertIsNotNone(best, error)
            our_text = best[2]
            self.assertIn(
                "marker.op", optchain.extract_func(our_text, "f_b"),
                "the declaration's bogus revert block undid the dumped "
                "function's change")

    def test_standalone_stubs_unprocessed_crashy_funcs(self):
        """The op-major occurrence only ever sees the functions its dumps
        name: the replay must stub every other function's body for the run
        (restoring it afterwards), or a func-level pass fails on IR the
        driver only feeds it at a later occurrence."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            opt = make_toolchain(root) / "bishengir-opt"
            opt.write_text(self.POISON_OPT)
            opt.chmod(0o755)
            inp = root / "in.mlir"
            inp.write_text(self.MODULE_READY_UNREADY)
            out = root / "out.mlir"
            dump_ready = (
                'func.func @f_ready() {\n'
                '  return\n'
                '  "marker.op"() : () -> ()\n'
                '}\n'
            )
            inv = {"arg": "some-pass", "level": 2,
                   "dumps": [{"text": dump_ready}]}
            best, error = optchain._replay_standalone(
                opt, inp, inv, None, 0, out, None)
            self.assertIsNotNone(best, error)
            our_text = best[2]
            self.assertIn("marker.op", optchain.extract_func(our_text, "f_ready"))
            # the unprocessed function is back, untouched
            self.assertIn("poison.op", optchain.extract_func(our_text, "f_unready"))
            self.assertNotIn(
                "marker.op", optchain.extract_func(our_text, "f_unready"))

    def test_expansion_hints_mark_multi_buffer_from_command(self):
        invs = [{"arg": "hivm-mark-multi-buffer", "level": 2, "dumps": []}]
        command = ["bishengir-compile", "in.mlir", "--enable-auto-multi-buffer=True",
                   "--limit-auto-multi-buffer-of-local-buffer=no-limit"]
        expanded = optchain._expand_invocations(invs, command)
        self.assertEqual(expanded[0]["opts"],
                         "enable-auto=true limit-auto-multi-buffer-of-local-buffer=no-limit "
                         "limit-mix-auto-multi-buffer-buffer=no-limit set-workspace-multibuffer=2 "
                         "enable-preload=true")
        self.assertIn("enable-auto=true", expanded[0]["opts"])
        # no relevant flags in the command -> regbase defaults still hinted
        expanded = optchain._expand_invocations(invs, ["bishengir-compile", "in.mlir"])
        self.assertIn("set-workspace-multibuffer=2", expanded[0]["opts"])
        self.assertIn("enable-preload=true", expanded[0]["opts"])
        self.assertNotIn("enable-auto=", expanded[0]["opts"])

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = self._prepare(root)
            store = read_store(work)
            command = store.read_any("prepare/command")
            opt_bin = Path(command[0]).parent / "bishengir-opt"
            chain = optchain.capture_chain(
                work, command, (work / "prepare" / "kernel.ttadapter.mlir").read_bytes(),
                opt_bin)
            self.assertEqual([s["arg"] for s in chain["steps"]],
                             ["pass-a", "pass-b", "pass-c"])
            self.assertEqual(chain["snapshot_step"], 3)
            for meta in chain["steps"]:
                self.assertEqual(meta["score"], 0, meta)

    def test_capture_store_and_validation_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = self._prepare(root)
            self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
            store = read_store(work)
            chain = store.read_any("optchain/chain")
            self.assertEqual(len(chain["steps"]), 3)
            self.assertEqual(store.read_any("optchain/step-000.mlir").decode(), INPUT)
            self.assertEqual(store.read_any("optchain/step-002.mlir"),
                             store.read_any("optchain/step-002.genuine.mlir"))

            self.assertEqual(cli.main(["optchain-validate", str(work)]), 0)
            verdict = store.read_any("optchain/step-000.validate")
            self.assertEqual(verdict["verdict"], "identity")
            self.assertEqual(verdict["sha256"], hashlib.sha256(b"@demo").hexdigest())

    def test_edit_then_accept_restores_genuine(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = self._prepare(root)
            self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
            store = read_store(work)
            edited = root / "edited.mlir"
            edited.write_text(STATE_AFTER_B.replace(
                '"marked.op"() : () -> ()', '"fused.op"() : () -> ()'))
            self.assertEqual(
                cli.main(["optchain-edit", str(work), "--step", "2", "--file", str(edited)]), 0)
            chain = store.read_any("optchain/chain")
            self.assertEqual(chain["steps"][1]["status"], "edited")
            self.assertEqual(
                store.read_any("optchain/step-002.validate")["verdict"], "identity")
            self.assertEqual(store.read_any("optchain/step-002.mlir"),
                             edited.read_bytes())

            self.assertEqual(cli.main(["optchain-accept", str(work), "--step", "2"]), 0)
            chain = store.read_any("optchain/chain")
            self.assertEqual(chain["steps"][1]["status"], "accepted")
            self.assertEqual(store.read_any("optchain/step-002.mlir"),
                             store.read_any("optchain/step-002.genuine.mlir"))

            self.assertEqual(
                cli.main(["optchain-accept", str(work), "--step", "3", "--review"]), 0)
            chain = store.read_any("optchain/chain")
            self.assertEqual(chain["steps"][2]["status"], "review")

    def test_status_lists_steps(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = self._prepare(root)
            self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
            self.assertEqual(cli.main(["optchain-status", str(work)]), 0)

    def test_capture_refused_when_prepare_failed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work = self._prepare(root)
            case = json.loads((work / "case.json").read_text())
            case["prepare_failed"] = "broken"
            (work / "case.json").write_text(json.dumps(case))
            with self.assertRaises(SystemExit):
                cli.main(["optchain-capture", str(work)])


class HivmcBackEndEnvTest(unittest.TestCase):
    """hivmc_back_end_env derives the vendor toolchain vars from ASCEND_HOME_PATH."""

    def test_sets_three_vars_from_ascend_home_path(self):
        install = "/cann/x86_64-linux/ccec_compiler"
        env = roundtrip.hivmc_back_end_env({"ASCEND_HOME_PATH": "/cann", "PATH": "/usr/bin"})
        self.assertEqual(env["BISHENG_INSTALL_PATH"], install)
        self.assertEqual(env["BISHENG_LLC_LIBRARY"], install + "/lib/libbisheng-llc.so")
        self.assertEqual(env["PATH"], install + "/bin:/usr/bin")

    def test_passthrough_when_bisheng_install_path_already_set(self):
        env = {"BISHENG_INSTALL_PATH": "/vendor/bisheng", "ASCEND_HOME_PATH": "/cann",
               "PATH": "/usr/bin"}
        self.assertEqual(roundtrip.hivmc_back_end_env(env), env)

    def test_unchanged_when_neither_variable_is_present(self):
        env = {"PATH": "/usr/bin"}
        self.assertEqual(roundtrip.hivmc_back_end_env(env), env)


class HivmcBitcodeArgsTest(unittest.TestCase):
    """hivmc_bitcode_args links the CANN c310 O2 bitcodes into attr-less handoffs."""

    def test_one_comma_joined_arg_for_module_without_attrs(self):
        module = b"module attributes {hivm.module_core_type = 0} {}\n"
        with patch.dict(os.environ, {"ASCEND_HOME_PATH": "/cann"}):
            args = roundtrip.hivmc_bitcode_args(module)
        self.assertEqual(args, ["--link-aicore-bitcode="
                                "/cann/tools/bishengir/lib/meta_op.aic.c310.O2.bc,"
                                "/cann/tools/bishengir/lib/meta_op.aiv.c310.O2.bc"])

    def test_empty_when_module_carries_the_attributes(self):
        module = b"module attributes {#hivm.aic_bitcode = \"a.bc\", #hivm.aiv_bitcode = \"v.bc\"}\n"
        with patch.dict(os.environ, {"ASCEND_HOME_PATH": "/cann"}):
            self.assertEqual(roundtrip.hivmc_bitcode_args(module), [])

    def test_empty_when_ascend_home_path_is_unset(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(roundtrip.hivmc_bitcode_args(b"hivm.module_core_type = 0\n"), [])


if __name__ == "__main__":
    unittest.main()



# ---- group-replay fixtures: grouppass fails standalone, succeeds in the
# comma-group with pass-a (the analyze-vector-layout class) ----
STATE_AFTER_GROUP = KERNEL_AFTER_A.replace(
    '    "work.op"() : () -> ()',
    '    "group.mark"() : () -> ()\n    "work.op"() : () -> ()')

STATE_AFTER_C_G = STATE_AFTER_GROUP.replace(
    "module attributes {hivm.module_core_type = 0}",
    "module attributes {hivm.module_core_type = 0, final = true}")

CAPTURE_OUTPUT_G = (
    "// -----// IR Dump After PassA (pass-a) //----- //\n"
    + KERNEL_AFTER_A + "\n"
    + "// -----// IR Dump After GroupPass (grouppass) //----- //\n"
    + STATE_AFTER_GROUP + "\n"
    + "// -----// IR Dump After PassC (pass-c) //----- //\n"
    + STATE_AFTER_C_G + "\n"
)

OPT_SCRIPT_G = OPT_SCRIPT.replace(
    "if 'poison.op' in text:",
    "if 'grouppass' in pipe and 'pass-a' not in pipe:\n"
    "    sys.stderr.write('layout constraints unsupported bitwidth\\n')\n"
    "    raise SystemExit(1)\n"
    "if 'grouppass' in pipe and 'pass-a' in pipe:\n"
    "    text = text.replace('    \"work.op\"() : () -> ()',\n"
    "                        '    \"group.mark\"() : () -> ()\\n    \"work.op\"() : () -> ()')\n"
    "if 'poison.op' in text:")


class GroupReplayTest(unittest.TestCase):
    def _prepare(self, root: Path) -> Path:
        fixture = root / "launch.py"
        fixture.write_text(FIXTURE)
        tools = opt_toolchain(root)
        (tools / "bishengir-opt").write_text(OPT_SCRIPT_G)
        work, status = run_prepare(root, fixture, tools)
        self.assertEqual(status, 0)
        (work / "prepare" / "kernel.ttadapter.mlir").write_text(INPUT)
        capture_file = root / "capture-output.txt"
        capture_file.write_text(CAPTURE_OUTPUT_G)
        os.environ["AOF_CAPTURE_OUTPUT"] = str(capture_file)
        self.addCleanup(os.environ.pop, "AOF_CAPTURE_OUTPUT", None)
        return work

    def _capture(self, root: Path) -> tuple:
        work = self._prepare(root)
        self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
        store = read_store(work)
        chain = store.read_any("optchain/chain")
        return work, store, chain, root / "tools"

    def test_capture_replays_via_group(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work, store, chain, tools = self._capture(root)
            self.assertEqual([m["arg"] for m in chain["steps"]],
                             ["pass-a", "grouppass", "pass-c"])
            mid = chain["steps"][1]
            self.assertFalse(mid["unreplayable"])
            self.assertEqual(mid["replay_group"], [1, 2])
            self.assertEqual(mid["score"], 0)

    def test_advance_reanchor_takes_oracle(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work, store, chain, tools = self._capture(root)
            state, failed = optchain.advance_chain(
                chain["steps"], INPUT, 0, 3, tools / "bishengir-opt",
                work / "adv-g", None, True)
            self.assertIsNone(failed)
            self.assertEqual(state.strip(), STATE_AFTER_C_G.strip())

    def test_advance_edited_chains_through_group(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work, store, chain, tools = self._capture(root)
            edited = INPUT.replace('"work.op"', '"edited.op"')
            state, failed = optchain.advance_chain(
                chain["steps"], edited, 0, 3, tools / "bishengir-opt",
                work / "adv-ge", None, False)
            self.assertIsNone(failed)
            self.assertIn('"edited.op"', state)
            self.assertIn("final = true", state)

    def test_finish_from_before_group_is_not_invalid(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work, store, chain, tools = self._capture(root)
            stock_sha = hashlib.sha256(
                store.read_any("prepare/kernel.npubin")).hexdigest()
            verdict = optchain.finish_chain(
                chain["steps"], INPUT, 0, chain.get("module_attrs"),
                tools / "bishengir-opt",
                [str(tools / "hivmc"), "in", "-o", "out.o"],
                stock_sha, work / "fin-g")
            self.assertEqual(verdict["verdict"], "identity")

    def test_sequence_boundaries_before_group_allowed(self):
        # the group step is replayable, so boundaries before it are legal
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work, store, chain, tools = self._capture(root)
            guard = 0
            try:
                cli.main(["optchain-sequence", str(work), "--boundaries", "1"])
            except SystemExit:
                guard = 1
                raise AssertionError("boundary before the group step must be allowed")
            except SystemExit as e:
                raise
            self.assertEqual(guard, 0)

class SyncGateTest(unittest.TestCase):
    BASE = (
        "module attributes {} {\n"
        "  hivm.hir.sync_block_set[<VECTOR>, <PIPE_V>] flag = 0\n"
        "  hivm.hir.sync_block_wait[<VECTOR>, <PIPE_V>] flag = 0\n"
        "  hivm.hir.pipe_barrier[<PIPE_MTE2>]\n"
        "}"
    )

    def test_hold_on_identical(self):
        self.assertEqual(optchain.sync_gate(self.BASE, self.BASE)["verdict"], "hold")

    def test_removed_on_wait_removal(self):
        cand = self.BASE.replace("  hivm.hir.sync_block_wait[<VECTOR>, <PIPE_V>] flag = 0\n", "")
        self.assertEqual(optchain.sync_gate(self.BASE, cand)["verdict"], "removed")

    def test_removed_on_barrier_removal(self):
        cand = self.BASE.replace("  hivm.hir.pipe_barrier[<PIPE_MTE2>]\n", "")
        self.assertEqual(optchain.sync_gate(self.BASE, cand)["verdict"], "removed")

    def test_stall_on_orphan_wait(self):
        cand = self.BASE + "  hivm.hir.sync_block_wait[<VECTOR>, <PIPE_V>] flag = 1\n"
        self.assertEqual(optchain.sync_gate(self.BASE, cand)["verdict"], "stall")

    def test_intrinsics_event_pairing(self):
        base = (
            "\"hivm.intr.hivm.SET.INTRA.BLOCKI.mode\"() <{event_id = 0 : i64, "
            "set_pipe = 3 : i64, wait_pipe = 4 : i64}> : () -> ()\n"
            "\"hivm.intr.hivm.WAIT.INTRA.BLOCKI.mode\"() <{event_id = 0 : i64, "
            "set_pipe = 3 : i64, wait_pipe = 4 : i64}> : () -> ()\n"
        )
        self.assertEqual(optchain.sync_gate(base, base)["verdict"], "hold")
        cand = base.replace(
            "\"hivm.intr.hivm.WAIT.INTRA.BLOCKI.mode\"() <{event_id = 0 : i64, "
            "set_pipe = 3 : i64, wait_pipe = 4 : i64}> : () -> ()\n", "")
        self.assertEqual(optchain.sync_gate(base, cand)["verdict"], "removed")

class SyncGateCouplingTest(unittest.TestCase):
    def test_coupled_barrier_removal_allowed(self):
        base = (
            "  hivm.hir.vbrc ins(%cst : f32) outs(%b : memref<512xf32, cbuf>)\n"
            "  hivm.hir.pipe_barrier[<PIPE_MTE2>]\n"
            "  hivm.hir.nd2nz ins(%g) outs(%b2)\n"
        )
        cand = "  hivm.hir.nd2nz ins(%g) outs(%b2)\n"
        v = optchain.sync_gate(base, cand)
        self.assertEqual(v["verdict"], "coupled")
        self.assertEqual(v["removed"], [])
        self.assertEqual(v["coupled"][0]["guarded_ops"], ["vbrc"])

    def test_naked_barrier_removal_rejected(self):
        base = (
            "  hivm.hir.vbrc ins(%cst : f32) outs(%b : memref<512xf32, cbuf>)\n"
            "  hivm.hir.pipe_barrier[<PIPE_MTE2>]\n"
        )
        cand = "  hivm.hir.vbrc ins(%cst : f32) outs(%b : memref<512xf32, cbuf>)\n"
        v = optchain.sync_gate(base, cand)
        self.assertEqual(v["verdict"], "removed")

    def test_coupled_flag_pair_removal(self):
        base = (
            "  hivm.hir.set_flag[<PIPE_MTE1>, <PIPE_MTE2>, <EVENT_ID0>]\n"
            "  hivm.hir.wait_flag[<PIPE_MTE1>, <PIPE_MTE2>, %22]\n"
            "  hivm.hir.vbrc ins(%cst : f32) outs(%b : memref<512xf32, cbuf>)\n"
            "  hivm.hir.pipe_barrier[<PIPE_MTE2>]\n"
        )
        cand = "  hivm.hir.nd2nz ins(%g) outs(%b2)\n"
        v = optchain.sync_gate(base, cand)
        self.assertEqual(v["verdict"], "coupled")

    def test_stall_wins_over_coupling(self):
        base = (
            "  hivm.hir.vbrc ins(%cst) outs(%b)\n"
            "  hivm.hir.pipe_barrier[<PIPE_MTE2>]\n"
            "  hivm.hir.sync_block_set[<CUBE>, <PIPE_MTE1>, <PIPE_MTE3>] flag = 1\n"
        )
        cand = "  hivm.hir.sync_block_wait[<CUBE>, <PIPE_MTE1>, <PIPE_MTE3>] flag = 1\n"
        self.assertEqual(optchain.sync_gate(base, cand)["verdict"], "stall")

    def test_partial_coupling_still_rejected(self):
        base = (
            "  hivm.hir.vbrc ins(%cst) outs(%b)\n"
            "  hivm.hir.pipe_barrier[<PIPE_MTE2>]\n"
        )
        cand = (
            "  hivm.hir.vbrc ins(%cst) outs(%b)\n"
            "  hivm.hir.vbrc ins(%cst) outs(%b2)\n"
        )
        v = optchain.sync_gate(base, cand)
        self.assertEqual(v["verdict"], "removed")

    def test_ssa_rename_no_false_positive(self):
        base = (
            "  hivm.hir.set_flag[<PIPE_MTE1>, <PIPE_MTE2>, <EVENT_ID0>]\n"
            "  hivm.hir.wait_flag[<PIPE_MTE1>, <PIPE_MTE2>, %22]\n"
            "  hivm.hir.vbrc ins(%cst) outs(%b)\n"
        )
        cand = (
            "  hivm.hir.set_flag[<PIPE_MTE1>, <PIPE_MTE2>, <EVENT_ID0>]\n"
            "  hivm.hir.wait_flag[<PIPE_MTE1>, <PIPE_MTE2>, %54]\n"
            "  hivm.hir.vbrc ins(%cst) outs(%b)\n"
        )
        v = optchain.sync_gate(base, cand)
        self.assertEqual(v["verdict"], "hold")

class SyncGateCallWrapperTest(unittest.TestCase):
    """Late-pipeline states outline device ops into always_inline helpers;
    the real base156->s156 case removed the barriers around the outlined
    broadcast call (func.call @set_l1_2d_float)."""

    BASE = (
        "  hivm.hir.wait_flag[<PIPE_MTE1>, <PIPE_MTE2>, <EVENT_ID0>]\n"
        "  %cast = memref.cast %x : memref<512xf32, cbuf> to memref<?xf32, cbuf>\n"
        "  func.call @set_l1_2d_float(%13, %cast) : (f32, memref<?xf32, cbuf>) -> ()\n"
        "  hivm.hir.pipe_barrier[<PIPE_MTE2>]\n"
        "} {hivm.unlikely_condition}\n"
    )

    def test_coupled_call_wrapped_removal_allowed(self):
        cand = "  hivm.hir.nd2nz ins(%g) outs(%b2)\n"
        v = optchain.sync_gate(self.BASE, cand)
        self.assertEqual(v["verdict"], "coupled")
        self.assertEqual(v["removed"], [])
        self.assertEqual(v["coupled"][0]["guarded_ops"], ["call:set_l1_2d_float"])

    def test_naked_removal_when_call_survives(self):
        cand = (
            "  %cast = memref.cast %x : memref<512xf32, cbuf> to memref<?xf32, cbuf>\n"
            "  func.call @set_l1_2d_float(%13, %cast) : (f32, memref<?xf32, cbuf>) -> ()\n"
        )
        v = optchain.sync_gate(self.BASE, cand)
        self.assertEqual(v["verdict"], "removed")

    def test_declaration_alone_is_not_a_device_op(self):
        cand = (
            "  func.func private @set_l1_2d_float(f32, memref<?xf32, cbuf>) "
            "attributes {hacc.always_inline}\n"
        )
        v = optchain.sync_gate(self.BASE, cand)
        self.assertEqual(v["verdict"], "coupled")


# ---- group-WINDOW fixtures: wpass fails standalone AND in a pair with pass-b,
# succeeds only as the triple [pass-a, pass-b, wpass] ----
STATE_AFTER_B_W = KERNEL_AFTER_A.replace(
    '    "work.op"() : () -> ()',
    '  "marked.op"() : () -> ()\n    "work.op"() : () -> ()')

STATE_AFTER_WPASS = STATE_AFTER_B_W.replace(
    '    "work.op"() : () -> ()',
    '    "window.mark"() : () -> ()\n    "work.op"() : () -> ()')

STATE_AFTER_C_W = STATE_AFTER_WPASS.replace(
    "module attributes {hivm.module_core_type = 0}",
    "module attributes {hivm.module_core_type = 0, final = true}")

CAPTURE_OUTPUT_W = (
    "// -----// IR Dump After PassA (pass-a) //----- //\n"
    + KERNEL_AFTER_A + "\n"
    + "// -----// IR Dump After PassB (pass-b) //----- //\n"
    + STATE_AFTER_B_W + "\n"
    + "// -----// IR Dump After WindowPass (wpass) //----- //\n"
    + STATE_AFTER_WPASS + "\n"
    + "// -----// IR Dump After PassC (pass-c) //----- //\n"
    + STATE_AFTER_C_W + "\n"
)

OPT_SCRIPT_W = '''#!/usr/bin/env python3
import pathlib, sys
args = sys.argv[1:]
inp = pathlib.Path(args[0])
out = pathlib.Path(args[args.index('-o') + 1])
pipe = next(a for a in args if a.startswith('-pass-pipeline='))
text = inp.read_text()
if 'wpass' in pipe and not ('pass-a' in pipe and 'pass-b' in pipe):
    sys.stderr.write('window pass needs its full group\\n')
    raise SystemExit(1)
# independent ifs: a GROUP pipeline applies every member pass
if 'pass-a' in pipe:
    text = text.replace('    "useless.op"() : () -> ()\\n', '')
if 'pass-b' in pipe:
    text = text.replace('    "work.op"() : () -> ()',
                        '  "marked.op"() : () -> ()\\n    "work.op"() : () -> ()')
if 'wpass' in pipe and 'pass-a' in pipe and 'pass-b' in pipe:
    text = text.replace('    "work.op"() : () -> ()',
                        '    "window.mark"() : () -> ()\\n    "work.op"() : () -> ()')
if 'pass-c' in pipe:
    text = text.replace('module attributes {hivm.module_core_type = 0}',
                        'module attributes {hivm.module_core_type = 0, final = true}')
out.write_text(text)
'''


class GroupWindowTest(unittest.TestCase):
    def _capture(self, root: Path) -> tuple:
        fixture = root / "launch.py"
        fixture.write_text(FIXTURE)
        tools = opt_toolchain(root)
        (tools / "bishengir-opt").write_text(OPT_SCRIPT_W)
        work, status = run_prepare(root, fixture, tools)
        self.assertEqual(status, 0)
        (work / "prepare" / "kernel.ttadapter.mlir").write_text(INPUT)
        capture_file = root / "capture-output.txt"
        capture_file.write_text(CAPTURE_OUTPUT_W)
        os.environ["AOF_CAPTURE_OUTPUT"] = str(capture_file)
        self.addCleanup(os.environ.pop, "AOF_CAPTURE_OUTPUT", None)
        self.assertEqual(cli.main(["optchain-capture", str(work)]), 0)
        store = read_store(work)
        chain = store.read_any("optchain/chain")
        return work, store, chain, root / "tools"

    def test_capture_replays_via_triple_window(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work, store, chain, tools = self._capture(root)
            self.assertEqual([m["arg"] for m in chain["steps"]],
                             ["pass-a", "pass-b", "wpass", "pass-c"])
            w = chain["steps"][2]
            self.assertEqual(w["replay_group"], [1, 2, 3])
            self.assertEqual(w["score"], 0)
            self.assertEqual(w["via"], "group[1-3]")
            self.assertFalse(w["unreplayable"])

    def test_edited_lineage_chains_through_the_window(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work, store, chain, tools = self._capture(root)
            edited = INPUT.replace('"work.op"', '"edited.op"')
            state, failed = optchain.advance_chain(
                chain["steps"], edited, 0, 4, tools / "bishengir-opt",
                work / "adv-w", None, False)
            self.assertIsNone(failed)
            self.assertIn('"edited.op"', state)
            self.assertIn("final = true", state)
            # reaching a final state at all proves the WINDOW form ran:
            # standalone wpass refuses any pipeline without pass-a+pass-b
            self.assertNotIn('"useless.op"', state)

    def test_finish_from_before_the_window_compiles(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            work, store, chain, tools = self._capture(root)
            stock_sha = hashlib.sha256(
                store.read_any("prepare/kernel.npubin")).hexdigest()
            verdict = optchain.finish_chain(
                chain["steps"], INPUT, 0, chain.get("module_attrs"),
                tools / "bishengir-opt",
                [str(tools / "hivmc"), "in", "-o", "out.o"],
                stock_sha, work / "fin-w")
            self.assertIn(verdict["verdict"], ("identity", "divergent"))


# A bishengir-opt whose failure mode depends on the nesting: the func.func
# form assembles and fails ON THE IR; the module form cannot assemble at all.
RUN_OPT_IR_ERROR = "error: function result type ('memref<4x8x8xf32>') rejected"
RUN_OPT_NEST_ERROR = ("error: Can't add pass 'FakePass' restricted to "
                      "'func.func' on a PassManager intended to run on "
                      "'builtin.module', did you intend to nest?")
OPT_SCRIPT_NESTING = '''#!/usr/bin/env python3
import pathlib, sys
args = sys.argv[1:]
inp = pathlib.Path(args[0])
out = pathlib.Path(args[args.index('-o') + 1])
pipe = next(a for a in args if a.startswith('-pass-pipeline='))
if 'func.func(' not in pipe:
    sys.stderr.write(''' + repr(RUN_OPT_NEST_ERROR) + ''')
    raise SystemExit(1)
if 'poison.op' in inp.read_text():
    sys.stderr.write(''' + repr(RUN_OPT_IR_ERROR) + ''')
    raise SystemExit(1)
out.write_text(inp.read_text())
'''


class RunOptErrorReportingTest(unittest.TestCase):
    """run_opt must surface the informative IR error, never the futile
    alternate nesting's construction noise."""

    def _opt(self, root: Path, script: str) -> Path:
        opt = make_toolchain(root) / "bishengir-opt"
        opt.write_text(script)
        opt.chmod(0o755)
        return opt

    def _run(self, opt: Path, level: int, text: str = "no poison here"):
        with tempfile.TemporaryDirectory() as tmp:
            inp = Path(tmp) / "in.mlir"
            inp.write_text(text)
            return optchain.run_opt(
                opt, inp, "fake-pass", "", level, Path(tmp) / "out.mlir", None)

    def test_ir_error_reported_not_nesting_noise(self):
        # level=2: the func.func form runs and rejects the IR; the module
        # alternate cannot assemble.  The IR error must win.
        opt = self._opt(Path(self.enterContext(tempfile.TemporaryDirectory()))
                        .resolve(), OPT_SCRIPT_NESTING)
        ok, error = self._run(opt, 2, "poison.op here")
        self.assertFalse(ok)
        self.assertEqual(error, RUN_OPT_IR_ERROR)

    def test_module_ir_error_reported_when_func_form_cannot_assemble(self):
        # Mirror case: level=1 (module form) fails on the IR; the func.func
        # alternate cannot assemble for a module-restricted pass.
        script = OPT_SCRIPT_NESTING.replace(
            "if 'func.func(' not in pipe:", "if 'func.func(' in pipe:")
        opt = self._opt(Path(self.enterContext(tempfile.TemporaryDirectory()))
                        .resolve(), script)
        ok, error = self._run(opt, 1, "poison.op here")
        self.assertFalse(ok)
        self.assertEqual(error, RUN_OPT_IR_ERROR)

    def test_alternate_nesting_still_used_on_success(self):
        # Wrong recorded level: the primary cannot assemble, the alternate
        # succeeds — run_opt must still find the working form.
        opt = self._opt(Path(self.enterContext(tempfile.TemporaryDirectory()))
                        .resolve(), OPT_SCRIPT_NESTING)
        ok, _ = self._run(opt, 1)
        self.assertTrue(ok)

    def test_both_nestings_fail_construction_reports_both(self):
        # A pass that cannot be added at EITHER nesting (the standalone-
        # unreplayable signature) names both attempts honestly.
        script = '''#!/usr/bin/env python3
import sys
sys.stderr.write(''' + repr(RUN_OPT_NEST_ERROR) + ''')
raise SystemExit(1)
'''
        opt = self._opt(Path(self.enterContext(tempfile.TemporaryDirectory()))
                        .resolve(), script)
        ok, error = self._run(opt, 2)
        self.assertFalse(ok)
        self.assertIn(RUN_OPT_NEST_ERROR, error)
        self.assertEqual(error.count("could not be assembled"), 2)

    def test_silent_crash_reported_as_crash(self):
        script = '''#!/usr/bin/env python3
import sys
raise SystemExit(1)
'''
        opt = self._opt(Path(self.enterContext(tempfile.TemporaryDirectory()))
                        .resolve(), script)
        ok, error = self._run(opt, 2)
        self.assertFalse(ok)
        self.assertIn("no diagnostic output (likely a crash)", error)


class FilterPassesStubTest(unittest.TestCase):
    """Replay must model the driver's annotation.filter_passes skip: backup
    functions are frozen with bare memrefs and only the listed passes may
    rewrite them — bishengir-opt has no filtering handler and crashes on
    them otherwise."""

    BACKUP = (
        'func.func @kernel_backup(%arg0: memref<?xi8>) attributes {\n'
        '    hivm.backup_function,\n'
        '    annotation.filter_passes = #annotation.filter_passes<'
        '"hivm-insert-anchors-and-backup,hivm-delayed-cross-core-gss">} {\n'
        '  hivm.hir.load ins(%arg0 : memref<?xi8>) : () -> ()\n'
        '  return\n'
        '}\n'
    )
    NORMAL = (
        'func.func @kernel_main(%arg0: memref<?xf32>) {\n'
        '  return\n'
        '}\n'
    )

    def test_backup_stubbed_for_unlisted_pass(self):
        text = self.NORMAL + self.BACKUP
        stubbed, blocks = optchain.stubbed_view(text, ["hivm-mark-stride-align"])
        self.assertIn("func.func @kernel_main", stubbed)
        self.assertIn("func.func @kernel_backup", stubbed)
        self.assertNotIn("hir.load", stubbed)
        self.assertEqual(len(blocks), 1)
        body = list(blocks.values())[0]
        self.assertIn("hir.load", body)

    def test_backup_untouched_for_listed_pass(self):
        text = self.BACKUP
        stubbed, blocks = optchain.stubbed_view(
            text, ["hivm-delayed-cross-core-gss"])
        self.assertIn("hir.load", stubbed)
        self.assertEqual(blocks, {})

    def test_void_detection_without_explicit_arrow(self):
        # The backup's signature has no `-> ()` (MLIR omits void returns).
        stubbed, blocks = optchain.stubbed_view(self.BACKUP, ["some-pass"])
        self.assertEqual(len(blocks), 1)

    def test_nonvoid_filtered_function_left_alone(self):
        text = self.BACKUP.replace("memref<?xi8>) attributes",
                                   "memref<?xi8>) -> i32 attributes")
        stubbed, blocks = optchain.stubbed_view(text, ["some-pass"])
        self.assertIn("hir.load", stubbed)
        self.assertEqual(blocks, {})

    def test_restore_puts_original_body_back(self):
        text = self.NORMAL + self.BACKUP
        stubbed, blocks = optchain.stubbed_view(text, ["hivm-mark-stride-align"])
        self.assertNotIn("hir.load", stubbed)
        out = optchain.restore_functions(stubbed, text, blocks)
        self.assertIn("hir.load", out)
        self.assertEqual(out.strip(), text.strip())

    def test_run_opt_stubs_and_restores(self):
        """run_opt replays over the stub and restores original bodies in the
        output, so the chained lineage keeps the frozen backup intact."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            opt = make_toolchain(root) / "bishengir-opt"
            # fake pass: echo the input through (records what it saw)
            script = ('#!/bin/sh\n'
                      'while [ $# -gt 0 ]; do\n'
                      '  if [ "$1" = "-o" ]; then cp "$IN" "$2"; fi\n'
                      '  case "$1" in *in.mlir) IN="$1";; esac\n'
                      '  shift\ndone\n'
                      'exit 0\n')
            opt.write_text(script)
            opt.chmod(0o755)
            inp = root / "in.mlir"
            inp.write_text(self.NORMAL + self.BACKUP)
            out = root / "out.mlir"
            ok, error = optchain.run_opt(
                opt, inp, "hivm-mark-stride-align", "", 1, out, None)
            self.assertTrue(ok, error)
            self.assertIn("hir.load", out.read_text())
            # the tool never saw the backup's body
            seen = (root / "out.mlir.stubbed-in.mlir").read_text()
            self.assertNotIn("hir.load", seen)

    ALIASED_INPUT = (
        '#map = affine_map<()[s0] -> (s0 + 32)>\n'
        '#map1 = affine_map<()[s0, s1] -> (s0 - s1)>\n'
        'module {\n'
        '  func.func @kernel_main(%arg0: index) {\n'
        '    %0 = affine.apply #map1()[%arg0, %arg0]\n'
        '    return\n'
        '  }\n'
        '  func.func @kernel_backup(%arg0: index) attributes {\n'
        '    hivm.backup_function,\n'
        '    annotation.filter_passes = #annotation.filter_passes<'
        '"hivm-insert-anchors-and-backup,hivm-delayed-cross-core-gss">} {\n'
        '    %1 = affine.apply #map()[%arg0]\n'
        '    %2 = affine.apply #map1()[%arg0, %arg0]\n'
        '    return\n'
        '  }\n'
        '}\n'
    )

    # A fake "printer" that renumbers top-level aliases by first-use order of
    # the bodies it actually prints (mirrors mlir's AsmPrinter): with the
    # backup's body stubbed away, its map def drops and the remaining defs
    # renumber — a naive restore then binds the spliced body's #mapN refs to
    # the WRONG definitions.
    RENUMBER_OPT = (
        '#!/usr/bin/env python3\n'
        'import re, sys\n'
        'inp = out = None\n'
        'args = sys.argv[1:]\n'
        'for i, a in enumerate(args):\n'
        '    if a == "-o":\n'
        '        out = args[i + 1]\n'
        '    elif not a.startswith("-") and a.endswith(".mlir"):\n'
        '        inp = inp or a\n'
        'lines = open(inp).read().splitlines()\n'
        'defs, body = {}, []\n'
        'for line in lines:\n'
        '    m = re.match(r"^(#\\w+) = (.*)$", line)\n'
        '    if m and not body:\n'
        '        defs[m.group(1)] = m.group(2)\n'
        '    else:\n'
        '        body.append(line)\n'
        'order, used = [], set()\n'
        'for line in body:\n'
        '    for m in re.finditer(r"#(\\w+)", line):\n'
        '        name = "#" + m.group(1)\n'
        '        if name in defs and name not in used:\n'
        '            used.add(name)\n'
        '            order.append(name)\n'
        'new_names = {name: "#map" if i == 0 else "#map%d" % i\n'
        '             for i, name in enumerate(order)}\n'
        'out_lines = [f"{new_names[n]} = {defs[n]}" for n in order]\n'
        'for line in body:\n'
        '    for name in order:\n'
        '        line = re.sub(r"{}(?![\\w])".format(re.escape(name)),\n'
        '                      new_names[name], line)\n'
        '    out_lines.append(line)\n'
        'open(out, "w").write("\\n".join(out_lines) + "\\n")\n'
    )

    def test_restore_rebinds_map_aliases_by_content(self):
        """The restored body's alias references must follow the replayed
        output's numbering, rebound by content: the output renumbers
        top-level aliases by first use (the stubbed body no longer pins the
        old order, and defs it alone used drop entirely).  A naive splice
        leaves the body pointing at the WRONG definition."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            opt = make_toolchain(root) / "bishengir-opt"
            opt.write_text(self.RENUMBER_OPT)
            opt.chmod(0o755)
            inp = root / "in.mlir"
            inp.write_text(self.ALIASED_INPUT)
            out = root / "out.mlir"
            ok, error = optchain.run_opt(
                opt, inp, "hivm-mark-stride-align", "", 1, out, None)
            self.assertTrue(ok, error)
            text = out.read_text()
            # the s0+32 map the backup uses is defined SOMEWHERE in the
            # output header, under whatever name the renumbering left free
            header = [l for l in text.splitlines()
                      if l.startswith("#") and " = " in l]
            defs = dict(l.split(" = ", 1) for l in header)
            by_content = {content: name for name, content in defs.items()}
            backup_map = by_content.get("affine_map<()[s0] -> (s0 + 32)>")
            self.assertIsNotNone(
                backup_map,
                "output header lost the backup's map definition: %r" % (header,))
            # ... and the restored backup body references exactly that name
            backup = optchain.extract_func(text, "kernel_backup")
            # both refs rebound by content: the s0+32 map under whatever
            # fresh name the restore allocated, the s0-s1 map under the
            # renumbered name.  Sequential per-name substitution would
            # cascade #map1 -> #map -> #map1 and rebind %2 wrong.
            s0s1_map = by_content.get("affine_map<()[s0, s1] -> (s0 - s1)>")
            self.assertIn("affine.apply " + backup_map + "()[%arg0]", backup)
            self.assertIn("affine.apply " + s0s1_map + "()[%arg0, %arg0]", backup)
            # every alias the restored body references is defined in the
            # header (a dangling ref means the module is corrupt)
            for ref in set(re.findall(r"#\w+(?=\()", backup)):
                self.assertIn(ref, defs,
                              "dangling alias %s in restored backup" % ref)


class PipelineOptionsTest(unittest.TestCase):
    """--bishengir-print-pass-pipeline consumer: the driver's assembled
    per-stage pipelines (RetriablePassManager::runOnce, bishengir >=
    52f73b0ea) drive the replay's option candidates kernel-agnostically."""

    PIPELINE_SAMPLE = (
        "[bishengir-pass-pipeline] BiShengHIR: builtin.module("
        "hacc-append-device-spec{custom-aic-number=-1 custom-aiv-number=-1},"
        "func.func(canonicalize{region-simplify=normal top-down=true}),"
        "hivm-bind-workspace-arg{enable-sub-workspace=false},"
        "hivm-aggregated-decompose-op{decompose-phase=no-constraint},"
        "hivm-aggregated-decompose-op{decompose-phase=before-hivm-align},"
        "hivm-insert-anchors-and-backup{cleanup=false})\n"
        "[bishengir-pass-pipeline] buildFinalHIVMPipelines: builtin.module("
        "tensor-copy-insertion{allow-return-allocs-from-loops=false},"
        "bufferize-module-op{function-boundary-type-conversion=infer-layout-map},"
        "hivm-aggregated-decompose-op{decompose-phase=after-infer-hivm-data-layout},"
        "hivm-insert-anchors-and-backup{cleanup=true})\n")

    def test_parse_stage_pipelines_ordered(self):
        stages = optchain.parse_stage_pipelines(self.PIPELINE_SAMPLE)
        self.assertEqual(list(stages), ["BiShengHIR", "buildFinalHIVMPipelines"])
        hir = stages["BiShengHIR"]
        # nested func.func(...) is flattened into the ordered walk
        self.assertEqual([e["arg"] for e in hir], [
            "hacc-append-device-spec", "canonicalize",
            "hivm-bind-workspace-arg", "hivm-aggregated-decompose-op",
            "hivm-aggregated-decompose-op", "hivm-insert-anchors-and-backup"])
        self.assertEqual(hir[1]["opts"], "region-simplify=normal top-down=true")
        self.assertEqual(hir[2]["opts"], "enable-sub-workspace=false")
        final = stages["buildFinalHIVMPipelines"]
        self.assertEqual([e["arg"] for e in final], [
            "tensor-copy-insertion", "bufferize-module-op",
            "hivm-aggregated-decompose-op", "hivm-insert-anchors-and-backup"])
        self.assertEqual(final[2]["opts"],
                         "decompose-phase=after-infer-hivm-data-layout")

    def test_parse_stage_pipelines_noop_without_flag(self):
        self.assertEqual(optchain.parse_stage_pipelines("plain IR dump text\n"),
                         {})

    def test_split_dumps_skips_pipeline_lines(self):
        sample = ("// -----// IR Dump After Foo (hivm-bind-workspace-arg) "
                  "//----- //\n"
                  "IR LINE\n" + self.PIPELINE_SAMPLE)
        dumps = optchain.split_dumps(sample)
        self.assertEqual(len(dumps), 1)
        self.assertEqual(dumps[0]["text"], "IR LINE")

    def test_pipeline_options_table_excludes_caveat_passes(self):
        """CAVEAT_CXX_OPTION_PASSES print CLI defaults, not effective
        values (C++ options structs not mirrored into the tblgen CLI
        members) — their variants must not become replay candidates."""
        stages = optchain.parse_stage_pipelines(self.PIPELINE_SAMPLE)
        table = optchain.pipeline_options_table(stages)
        self.assertNotIn("tensor-copy-insertion", table)
        self.assertNotIn("bufferize-module-op", table)
        self.assertNotIn("hacc-append-device-spec", table)
        self.assertEqual(table["hivm-bind-workspace-arg"],
                         ["enable-sub-workspace=false"])
        self.assertEqual(table["hivm-aggregated-decompose-op"], [
            "decompose-phase=no-constraint",
            "decompose-phase=before-hivm-align",
            "decompose-phase=after-infer-hivm-data-layout"])
        self.assertEqual(table["hivm-insert-anchors-and-backup"],
                         ["cleanup=false", "cleanup=true"])

    def test_candidates_for_tries_all_table_variants(self):
        """Pipeline occurrences are a SUPERSET of the dump-bearing ones, so
        the occurrence index alone cannot pick a variant (the
        enable-sub-workspace=false occurrence is invisible at step 99
        while the visible one runs true) — every variant must be offered
        to the scoring probe."""
        table = {"hivm-bind-workspace-arg":
                 ["enable-sub-workspace=false", "enable-sub-workspace=true"]}
        cands = optchain.candidates_for("hivm-bind-workspace-arg", table, 0)
        # no hint: bare leads (the original probe order), the
        # occurrence-indexed variant next, then every remaining variant
        self.assertEqual(cands[0], "")
        self.assertEqual(cands[1], "enable-sub-workspace=false")
        self.assertIn("enable-sub-workspace=true", cands)
        # and every variant again on a later occurrence
        cands = optchain.candidates_for("hivm-bind-workspace-arg", table, 1)
        self.assertEqual(cands[1], "enable-sub-workspace=true")
        self.assertIn("enable-sub-workspace=false", cands)
        # no table → bare first, the semantic repairs ride along
        self.assertEqual(
            optchain.candidates_for("canonicalize", None, 3)[0], "")

    def test_expand_invocations_pipeline_driven_skips_legacy_hints(self):
        """Under a capture WITH pipeline prints the hand hints stay off —
        the candidates come from the assembled pipelines at replay time."""
        invs = [{"arg": arg, "level": 1, "dumps": []} for arg in (
            "hivm-bind-workspace-arg", "hivm-aggregated-decompose-op",
            "hivm-insert-anchors-and-backup", "convert-vector-to-hivmave",
            "hivm-mark-multi-buffer")]
        stages = optchain.parse_stage_pipelines(self.PIPELINE_SAMPLE)
        expanded = optchain._expand_invocations(
            invs, ["bishengir-compile", "in.mlir"], stages)
        for inv in expanded:
            self.assertNotIn("opts", inv,
                             "%s still carries a legacy hint" % inv["arg"])

    def test_expand_invocations_keeps_caveat_hints(self):
        """The caveat passes' printed options are CLI defaults — their hand
        hints must survive pipeline-driven mode."""
        invs = [{"arg": "tensor-copy-insertion", "level": 1, "dumps": []},
                {"arg": "bufferize-module-op", "level": 1, "dumps": []}]
        stages = optchain.parse_stage_pipelines(self.PIPELINE_SAMPLE)
        expanded = optchain._expand_invocations(
            invs, ["bishengir-compile", "in.mlir"], stages)
        self.assertEqual(expanded[0]["opts"],
                         "allow-return-allocs-from-loops=true "
                         "allow-unknown-ops=true "
                         "bufferize-function-boundaries=true "
                         "analysis-heuristic=top-down")
        self.assertEqual(expanded[1]["opts"],
                         "function-boundary-type-conversion=identity-layout-map")

    def test_insertion_gated_on_invisible_pipeline_occurrences(self):
        """The structural insertions exist to reproduce the driver's
        INVISIBLE pass occurrences (no dump banner).  With pipeline data
        the rules fire only when the pipelines run the pass more often
        than the dumps show; legacy captures keep the unconditional
        behavior."""
        # the m1024 shape: infer-func-core-type runs twice invisibly (the
        # INSERT_BEFORE rule fires), device-spec runs exactly once and its
        # dump exists (the re-append rule must NOT fire)
        dumps = [{"arg": "hacc-append-device-spec", "level": 1, "dumps": []},
                 {"arg": "convert-to-hivm-op", "level": 1, "dumps": []},
                 {"arg": "convert-hfusion-to-hivm", "level": 1, "dumps": []}]
        pipelines = {"BiShengHIR": [
            {"arg": "hacc-append-device-spec", "opts": "target=X"},
            {"arg": "convert-tensor-to-hivm", "opts": ""},
            {"arg": "convert-to-hivm-op", "opts": ""},
            {"arg": "hivm-infer-func-core-type", "opts": ""},
            {"arg": "auto-blockify-parallel-loop", "opts": ""},
            {"arg": "hivm-infer-func-core-type", "opts": ""},
            {"arg": "convert-hfusion-to-hivm", "opts": "mm-map-mode=macro_instr"},
        ]}
        command = ["bishengir-compile", "in.mlir", "--target=Ascend950",
                   "--custom-aic-number=28", "--custom-aiv-number=56",
                   "--enable-triton-kernel-compile=true"]
        expanded = optchain._expand_invocations(dumps, command, pipelines)
        # INSERT_BEFORE fires before convert-to-hivm-op; the device-spec
        # re-append does NOT fire (pipeline count == dump count)
        self.assertEqual([e["arg"] for e in expanded],
                         ["hacc-append-device-spec",
                          "hivm-infer-func-core-type", "convert-to-hivm-op",
                          "convert-hfusion-to-hivm"])
        self.assertTrue(expanded[1].get("inserted"))
        self.assertFalse(expanded[3].get("inserted"))
        self.assertNotIn("mm-map-mode", expanded[3].get("opts", ""))
        # the genuine device-spec occurrence still carries the resolved opts
        self.assertEqual(expanded[0]["opts"], "target=Ascend950 "
                         "custom-aic-number=28 custom-aiv-number=56")
        # an invisible re-append (pipelines exceed dumps) turns both on
        pipelines["BiShengHIR"].insert(5, {"arg": "hacc-append-device-spec",
                                           "opts": "target=X"})
        expanded = optchain._expand_invocations(dumps, command, pipelines)
        self.assertTrue(expanded[-2].get("inserted"))
        self.assertEqual(expanded[-1]["opts"], "mm-map-mode=macro_instr")
