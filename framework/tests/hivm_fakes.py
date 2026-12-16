"""Shared fake toolchain for HIVM-stage tests."""
import os
from pathlib import Path
from unittest.mock import patch

from aof import agent, cli
from aof.checkpoints import CheckpointStore

HIVM_CONTENT = b"hivm.module_core_type = 0\n@demo\n"
TTADAPTER_CONTENT = b"@demo"

FIXTURE = '''import os, json, shutil
from pathlib import Path
default = bytes([10]).join([b"hivm.module_core_type = 0", b"@demo", b""])
MODULE = os.environ.get('AOF_FAKE_MODULE', default.decode()).encode()
key = 'aaa-local' if Path('continuation.json').is_file() else 'key'
slot = Path(os.environ['TRITON_CACHE_DIR']) / key / 'demo.npubin'
group = slot.with_name('__grp__demo.json')
if not slot.is_file():
    ir = Path(os.environ['TRITON_DUMP_DIR']) / key / 'kernel.ttadapter.mlir'
    ir.parent.mkdir(parents=True)
    ir.write_bytes(b'@demo')
    handoff = ir.parent / 'bishengir-fake'
    handoff.mkdir(exist_ok=True)
    (handoff / 'module.hivm.opt.mlir').write_bytes(MODULE)
    slot.parent.mkdir(parents=True)
    slot.write_bytes(b'@demo')
    group.write_text(json.dumps({'child_paths': {'demo': str(slot)}}))
    print('Dumping intermediate results to', ir.parent)
    print('[DEBUG] cmd_list:', shutil.which('bishengir-compile'), ir, '--save-temps=' + str(ir.parent), '--target=Ascend950', '--enable-optimized-metaop=True', '--custom-aic-number=28', '--append-bisheng-options=-cce-link-aicore-ll-module /wheel/lib/libdevice.10.bc', '--enable-triton-kernel-compile=true', '-o', ir.with_suffix('.o'))
assert Path(json.loads(group.read_text())['child_paths']['demo']) == slot
assert b'@demo' in slot.read_bytes()
if os.environ.get('AOF_BENCH'):
    ms = 10.0 if slot.read_bytes() == b'@demo' else 8.0
    print('AOF_BENCH: %.4f ms/iter' % ms)
    raise SystemExit(0)
print('ran:', slot.read_bytes().decode())
'''

COMPILER = '''#!/usr/bin/env python3
import os, pathlib, sys
if sys.argv[1] == '--version':
    print('stand-in compiler')
    raise SystemExit
inp = pathlib.Path(sys.argv[1])
out = pathlib.Path(sys.argv[sys.argv.index('-o') + 1])
out.write_bytes(inp.read_bytes())
for a in sys.argv:
    if a.startswith('--save-temps='):
        default = bytes([10]).join([b"hivm.module_core_type = 0", b"@demo", b""])
        content = os.environ.get('AOF_FAKE_MODULE', default.decode()).encode()
        d = pathlib.Path(a.split('=', 1)[1]) / 'bishengir-fake'
        d.mkdir(parents=True, exist_ok=True)
        (d / 'module.hivm.opt.mlir').write_bytes(content)
'''


def hivmc_script(mismatch: bool = False, fail: bool = False) -> str:
    if fail:
        emit = "raise SystemExit(3)"
    else:
        suffix = " + b'AOF-MISMATCH'" if mismatch else ""
        emit = f"out.write_bytes(b'@demo'{suffix})"
    return f'''#!/usr/bin/env python3
import pathlib, sys
if sys.argv[1] == '--version':
    print('stand-in hivmc')
    raise SystemExit
out = pathlib.Path(sys.argv[sys.argv.index('-o') + 1])
{emit}
'''


def make_toolchain(root: Path, *, hivmc_mismatch: bool = False,
                   hivmc_failure: bool = False) -> Path:
    tools = root / "tools"
    tools.mkdir()
    for name, body in (("bishengir-compile", COMPILER),
                       ("hivmc", hivmc_script(hivmc_mismatch, hivmc_failure))):
        path = tools / name
        path.write_text(body)
        path.chmod(0o755)
    return tools


def run_prepare(root: Path, fixture: Path, tools: Path, *, stages: str = "ttadapter,hivm",
                extra: tuple = (), work_name: str = "work"):
    work = root / work_name
    env = {"PATH": str(tools) + os.pathsep + os.environ["PATH"]}
    with patch.dict(os.environ, env):
        status = cli.main(["prepare", str(fixture), "--kernel", "demo", "--work-dir", str(work),
                           "--stages", stages, *extra])
    return work, status


def mocked_edit(calls: list):
    return (
        patch.object(agent, "load_provider_config", return_value=dict(base_url="unused", api_key="unused")),
        patch.object(agent.ChatClient, "chat", return_value=({"tool_calls": calls}, {})),
    )


def read_store(work: Path) -> CheckpointStore:
    return CheckpointStore(work / "checkpoints.sqlite3")
