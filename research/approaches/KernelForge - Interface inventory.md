# KernelForge — interface and source inventory

**Snapshot:** `40b68c4b6f5becd51919855d9e9b283fa07f4602`. **Generated:** 2026-12-02 from the public source syntax, without importing/running the GPU package. Companion explanation: [[research/approaches/KernelForge]].

This appendix indexes declarations. It does not assert that every source module was audited, that all external dependencies are installed, or that every flag is simultaneously valid in every command. Nested/shared option groups remain source declarations; this is not a substituted live `--help` dump. Defaults expressed as symbols remain symbolic. Source: AMD Hyperloom, MIT license.

## 1. CLI option declarations

Every literal `click.option(...)` call under `src/kernelforge/cli` is indexed, including module-level shared groups. Symbolic flag names and defaults are retained as source expressions; these declarations are not expanded into each consuming command.

### export_runs_command.py

[src/kernelforge/cli/export_runs_command.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/export_runs_command.py)

| Callable / group | Flag arguments / aliases | Declared default | Type | Other settings | Declaration |
| --- | --- | --- | --- | --- | --- |
| `export_runs` | `'--output', '-o'` | `implicit / unset` | `click.Path(dir_okay=False, path_type=Path)` | required=True | [L33](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/export_runs_command.py#L33) |

### forge_fuse_command.py

[src/kernelforge/cli/forge_fuse_command.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py)

| Callable / group | Flag arguments / aliases | Declared default | Type | Other settings | Declaration |
| --- | --- | --- | --- | --- | --- |
| `forge_fuse` | `'--trace', 'trace_path'` | `''` | `click.Path()` | — | [L35](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L35) |
| `forge_fuse` | `'--model-path'` | `''` | `inferred` | — | [L42](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L42) |
| `forge_fuse` | `'--framework'` | `None` | `click.Choice(['sglang', 'vllm', 'vllm-aiter'])` | — | [L43](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L43) |
| `forge_fuse` | `'--output-dir'` | `''` | `click.Path()` | — | [L49](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L49) |
| `forge_fuse` | `'--harness-noise', 'harness_noise_path'` | `''` | `inferred` | hidden=True | [L58](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L58) |
| `forge_fuse` | `'--harness-noise-repeat'` | `20` | `int` | hidden=True | [L65](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L65) |
| `forge_fuse` | `'--harness-noise-env', 'harness_noise_env'` | `implicit / unset` | `inferred` | multiple=True; hidden=True | [L72](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L72) |
| `forge_fuse` | `'--framework-root'` | `''` | `inferred` | — | [L80](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L80) |
| `forge_fuse` | `'--repo-scope/--no-repo-scope', 'repo_scope'` | `False` | `inferred` | — | [L85](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L85) |
| `forge_fuse` | `'--decode-batch'` | `16` | `int` | — | [L98](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L98) |
| `forge_fuse` | `'--decode-steps'` | `0` | `int` | — | [L99](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L99) |
| `forge_fuse` | `'--discover', 'discover_mode'` | `'patterns'` | `click.Choice(['patterns', 'llm', 'anchored'])` | — | [L109](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L109) |
| `forge_fuse` | `'--fuse-kernel', 'fuse_kernel'` | `''` | `inferred` | — | [L117](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L117) |
| `forge_fuse` | `'--fusion-hints', 'fusion_hints'` | `''` | `inferred` | — | [L124](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L124) |
| `forge_fuse` | `'--dry-run'` | `implicit / unset` | `inferred` | is_flag=True | [L135](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L135) |
| `forge_fuse` | `'--author/--no-author'` | `True` | `inferred` | — | [L140](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L140) |
| `forge_fuse` | `'--validate/--no-validate'` | `True` | `inferred` | — | [L141](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L141) |
| `forge_fuse` | `'--fuse-all-confirmed'` | `implicit / unset` | `inferred` | is_flag=True | [L142](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L142) |
| `forge_fuse` | `'--gpu'` | `'0'` | `inferred` | — | [L150](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L150) |
| `forge_fuse` | `'--agent-backend'` | `'auto'` | `click.Choice(['auto', *AGENT_BACKEND_CHOICES])` | show_default=True | [L154](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L154) |
| `forge_fuse` | `'--agent-sandbox-mode'` | `'workspace-write'` | `click.Choice(['workspace-write', 'read-only', 'bypass'])` | envvar='FORGE_AGENT_SANDBOX_MODE'; show_default=True | [L161](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L161) |
| `forge_fuse` | `'--model', 'llm_model'` | `None` | `inferred` | — | [L169](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L169) |
| `forge_fuse` | `'--max-turns'` | `100` | `int` | — | [L176](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L176) |
| `forge_fuse` | `'--max-recipes'` | `0` | `int` | — | [L178](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L178) |
| `forge_fuse` | `'--deadline-unix'` | `0.0` | `float` | — | [L184](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L184) |
| `forge_fuse` | `'--ab-isl'` | `512` | `int` | — | [L193](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L193) |
| `forge_fuse` | `'--ab-osl'` | `128` | `int` | — | [L194](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L194) |
| `forge_fuse` | `'--server-extra'` | `''` | `inferred` | — | [L195](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L195) |
| `forge_fuse` | `'--gpu-target', 'gpu_arch'` | `''` | `inferred` | — | [L205](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L205) |
| `forge_fuse` | `'--tp'` | `1` | `int` | — | [L214](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L214) |
| `forge_fuse` | `'--attn-tp', 'attn_tp_size'` | `1` | `int` | — | [L220](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L220) |
| `forge_fuse` | `'--block-size', 'block_size'` | `0` | `int` | — | [L230](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L230) |
| `forge_fuse` | `'--max-model-len', 'max_model_len'` | `0` | `int` | — | [L238](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L238) |
| `forge_fuse` | `'--verbose', '-v'` | `implicit / unset` | `inferred` | is_flag=True | [L246](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py#L246) |

### forge_loop_command.py

[src/kernelforge/cli/forge_loop_command.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py)

| Callable / group | Flag arguments / aliases | Declared default | Type | Other settings | Declaration |
| --- | --- | --- | --- | --- | --- |
| `forge_loop` | `'--kernel'` | `None` | `inferred` | — | [L51](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L51) |
| `forge_loop` | `'--driver'` | `None` | `inferred` | — | [L52](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L52) |
| `forge_loop` | `'--workspace', 'workspace_dir'` | `implicit / unset` | `inferred` | required=True | [L53](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L53) |
| `forge_loop` | `'--import-name'` | `None` | `inferred` | — | [L54](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L54) |
| `forge_loop` | `'--snr-threshold'` | `DEFAULT_SNR_THRESHOLD_DB` | `float` | — | [L66](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L66) |
| `forge_loop` | `'--max-hours'` | `1.0` | `float` | callback=_validate_max_hours | [L79](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L79) |
| `forge_loop` | `'--session-timeout-sec'` | `None` | `click.IntRange(min=1)` | — | [L86](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L86) |
| `forge_loop` | `'--deadline-unix'` | `0.0` | `float` | — | [L94](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L94) |
| `forge_loop` | `'--git-branch'` | `None` | `inferred` | — | [L101](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L101) |
| `forge_loop` | `'--kernel-backend'` | `None` | `inferred` | — | [L111](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L111) |
| `forge_loop` | `'--program-md-file'` | `None` | `inferred` | — | [L116](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L116) |
| `forge_loop` | `'--invocation-spec-file'` | `None` | `inferred` | — | [L119](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L119) |
| `forge_loop` | `'--experiments-dir'` | `None` | `inferred` | — | [L128](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L128) |
| `forge_loop` | `'--aiter-cache-max-gb'` | `4.0` | `click.FloatRange(min=0.0)` | — | [L135](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L135) |
| `forge_loop` | `'--experiment-id'` | `None` | `inferred` | — | [L144](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L144) |
| `forge_loop` | `'--experience-id'` | `''` | `inferred` | — | [L149](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L149) |
| `forge_loop` | `'--result-json'` | `None` | `inferred` | — | [L154](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L154) |
| `forge_loop` | `'--permission-mode'` | `None` | `inferred` | — | [L160](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L160) |
| `forge_loop` | `'--profile-timeout-sec'` | `ANALYSIS_TIMEOUT_SEC` | `int` | — | [L161](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L161) |
| `forge_loop` | `'--supervisor-backend'` | `''` | `inferred` | callback=_validate_optional_agent_provider | [L170](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L170) |
| `forge_loop` | `'--profiling/--no-profiling'` | `True` | `inferred` | — | [L178](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L178) |
| `forge_loop` | `'--nproc-per-node'` | `1` | `click.IntRange(min=1)` | — | [L190](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L190) |
| `forge_loop` | `'--lanes'` | `3` | `click.IntRange(min=1, max=8)` | — | [L200](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L200) |
| `forge_loop` | `'--bench-repeat'` | `1` | `click.IntRange(min=1)` | — | [L219](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L219) |
| `forge_loop` | `'--case-aggregate'` | `CaseAggregate.ARITHMETIC.value` | `click.Choice([aggregate.value for aggregate in CaseAggregate])` | — | [L228](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L228) |
| `forge_loop` | `'--commit-new-path', 'commit_new_paths'` | `implicit / unset` | `inferred` | multiple=True | [L240](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L240) |
| `forge_loop` | `'--roofline-target'` | `0.0` | `float` | — | [L263](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L263) |
| `forge_loop` | `'--prepare-task/--no-prepare-task'` | `True` | `inferred` | — | [L273](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L273) |
| `forge_loop` | `'--task-type'` | `''` | `inferred` | — | [L286](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L286) |
| `forge_loop` | `'--source-files'` | `''` | `inferred` | — | [L293](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L293) |
| `forge_loop` | `'--target-functions'` | `''` | `inferred` | — | [L300](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L300) |
| `forge_loop` | `'--framework'` | `''` | `inferred` | — | [L307](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L307) |
| `forge_loop` | `'--operator-name'` | `''` | `inferred` | — | [L316](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L316) |
| `forge_loop` | `'--experience-kb/--no-experience-kb'` | `True` | `inferred` | — | [L326](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L326) |
| `forge_loop` | `'--kb-warmstart/--no-kb-warmstart', 'kb_warmstart_enabled'` | `True` | `inferred` | — | [L333](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L333) |
| `forge_loop` | `'--producer'` | `''` | `inferred` | — | [L342](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L342) |
| `forge_loop` | `'--pr-kb/--no-pr-kb'` | `None` | `inferred` | — | [L350](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L350) |
| `forge_loop` | `'--baseline-json'` | `''` | `inferred` | — | [L358](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L358) |
| `forge_loop` | `'--resume'` | `implicit / unset` | `inferred` | is_flag=True | [L370](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py#L370) |

### forge_rewrite_command.py

[src/kernelforge/cli/forge_rewrite_command.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py)

| Callable / group | Flag arguments / aliases | Declared default | Type | Other settings | Declaration |
| --- | --- | --- | --- | --- | --- |
| `forge_rewrite` | `'--capabilities-json'` | `implicit / unset` | `inferred` | is_flag=True; is_eager=True; expose_value=False; callback=_emit_rewrite_capabilities | [L124](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L124) |
| `forge_rewrite` | `'--applyback-contract-json'` | `implicit / unset` | `inferred` | is_flag=True; is_eager=True; expose_value=False; callback=_emit_rewrite_applyback_contract | [L132](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L132) |
| `forge_rewrite` | `'--source-kernel'` | `implicit / unset` | `inferred` | required=True | [L146](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L146) |
| `forge_rewrite` | `'--driver'` | `implicit / unset` | `inferred` | required=True | [L149](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L149) |
| `forge_rewrite` | `'--prepare-driver/--no-prepare-driver'` | `True` | `inferred` | show_default=True | [L156](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L156) |
| `forge_rewrite` | `'--invocation-spec-file'` | `''` | `inferred` | — | [L162](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L162) |
| `forge_rewrite` | `'--logical-op-name', 'op_name'` | `implicit / unset` | `inferred` | required=True | [L167](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L167) |
| `forge_rewrite` | `'--workspace', 'workspace_dir'` | `implicit / unset` | `inferred` | required=True | [L180](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L180) |
| `forge_rewrite` | `'--experiments-dir'` | `implicit / unset` | `inferred` | required=True | [L181](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L181) |
| `forge_rewrite` | `'--target-functions'` | `''` | `inferred` | — | [L186](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L186) |
| `forge_rewrite` | `'--source-language'` | `''` | `inferred` | — | [L192](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L192) |
| `forge_rewrite` | `'--source-entry'` | `''` | `inferred` | — | [L201](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L201) |
| `forge_rewrite` | `'--shapes-json'` | `'[]'` | `inferred` | — | [L208](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L208) |
| `forge_rewrite` | `'--snr-threshold'` | `DEFAULT_SNR_THRESHOLD_DB` | `float` | — | [L211](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L211) |
| `forge_rewrite` | `'--flydsl-kernel-name'` | `'kernel.py'` | `inferred` | — | [L212](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L212) |
| `forge_rewrite` | `'--rewrite-kb/--no-rewrite-kb'` | `True` | `inferred` | show_default=True | [L217](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L217) |
| `forge_rewrite` | `'--model'` | `None` | `inferred` | — | [L226](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L226) |
| `forge_rewrite` | `'--permission-mode'` | `None` | `inferred` | — | [L227](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L227) |
| `forge_rewrite` | `'--max-port-attempts'` | `3` | `int` | — | [L228](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L228) |
| `forge_rewrite` | `'--applyback/--no-applyback'` | `True` | `inferred` | show_default=True | [L235](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L235) |
| `forge_rewrite` | `'--max-applyback-attempts'` | `2` | `click.IntRange(min=1)` | show_default=True | [L244](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L244) |
| `forge_rewrite` | `'--max-hours'` | `1.0` | `float` | callback=_validate_max_hours | [L255](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L255) |
| `forge_rewrite` | `'--deadline-unix'` | `0.0` | `float` | — | [L262](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L262) |
| `forge_rewrite` | `'--framework'` | `''` | `inferred` | callback=_validate_rewrite_framework | [L272](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L272) |
| `forge_rewrite` | `'--applyback-import-module', 'applyback_import_modules'` | `implicit / unset` | `inferred` | multiple=True | [L279](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L279) |
| `forge_rewrite` | `'--git-branch'` | `'forge-rewrite-optimize'` | `inferred` | — | [L290](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L290) |
| `forge_rewrite` | `'--supervisor-backend'` | `'codex'` | `inferred` | — | [L295](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L295) |
| `forge_rewrite` | `'--profile-timeout-sec'` | `3600` | `int` | — | [L300](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L300) |
| `forge_rewrite` | `'--result-json'` | `None` | `inferred` | — | [L314](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py#L314) |

### gemm_tune_command.py

[src/kernelforge/cli/gemm_tune_command.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py)

| Callable / group | Flag arguments / aliases | Declared default | Type | Other settings | Declaration |
| --- | --- | --- | --- | --- | --- |
| `run` | `'--model-path'` | `implicit / unset` | `inferred` | required=True | [L45](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L45) |
| `run` | `'--framework'` | `implicit / unset` | `click.Choice(['sglang', 'vllm', 'vllm-aiter'])` | required=True | [L49](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L49) |
| `run` | `'--precision'` | `implicit / unset` | `inferred` | required=True | [L55](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L55) |
| `run` | `'--quant-type'` | `'auto'` | `inferred` | — | [L56](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L56) |
| `run` | `'--gpu-type'` | `'auto'` | `inferred` | — | [L61](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L61) |
| `run` | `'--tp'` | `1` | `int` | — | [L68](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L68) |
| `run` | `'--conc'` | `64` | `int` | — | [L69](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L69) |
| `run` | `'--tokens'` | `''` | `inferred` | — | [L70](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L70) |
| `run` | `'--m-grid'` | `MGrid.BUCKET.value` | `click.Choice([g.value for g in MGrid])` | — | [L71](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L71) |
| `run` | `'--mp'` | `0` | `int` | — | [L78](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L78) |
| `run` | `'--output-dir'` | `implicit / unset` | `click.Path()` | required=True | [L81](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L81) |
| `run` | `'--iters'` | `80` | `int` | — | [L85](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L85) |
| `run` | `'--warmup'` | `20` | `int` | — | [L86](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L86) |
| `run` | `'--min-improvement-pct'` | `3.0` | `float` | — | [L87](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L87) |
| `run` | `'--timeout'` | `10800` | `int` | — | [L92](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L92) |
| `run` | `'--global-timeout'` | `0` | `int` | — | [L98](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L98) |
| `run` | `'--thorough'` | `implicit / unset` | `inferred` | is_flag=True | [L100](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L100) |
| `run` | `'--tuner'` | `''` | `inferred` | — | [L108](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L108) |
| `run` | `'--max-tuners'` | `0` | `int` | — | [L109](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L109) |
| `run` | `OPT_UNTUNED_CSV` | `''` | `inferred` | — | [L119](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L119) |
| `run` | `'--moe-untuned-csv'` | `''` | `inferred` | — | [L120](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L120) |
| `run` | `'--shapes-json'` | `''` | `inferred` | — | [L125](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L125) |
| `run` | `OPT_SHAPES_MANIFEST` | `''` | `inferred` | — | [L126](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L126) |
| `run` | `OPT_DEMAND, 'demand_json'` | `''` | `inferred` | — | [L131](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L131) |
| `run` | `'--tunableop-input'` | `''` | `inferred` | — | [L137](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L137) |
| `run` | `'--kernel-signature-log'` | `''` | `inferred` | — | [L138](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L138) |
| `run` | `'--gpu-ids'` | `''` | `inferred` | — | [L143](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L143) |
| `run` | `'--skip-gpu-check'` | `implicit / unset` | `inferred` | is_flag=True | [L144](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L144) |
| `run` | `'--kb-current-lib'` | `''` | `inferred` | — | [L146](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L146) |
| `run` | `'--verbose', '-v'` | `implicit / unset` | `inferred` | is_flag=True | [L147](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L147) |
| `evidence` | `'--out'` | `''` | `inferred` | — | [L166](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L166) |
| `evidence` | `'--verbose', '-v'` | `implicit / unset` | `inferred` | is_flag=True | [L167](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L167) |
| `plan` | `'--model-path'` | `implicit / unset` | `inferred` | required=True | [L198](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L198) |
| `plan` | `'--framework'` | `implicit / unset` | `click.Choice(['sglang', 'vllm', 'vllm-aiter'])` | required=True | [L202](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L202) |
| `plan` | `'--precision'` | `implicit / unset` | `inferred` | required=True | [L203](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L203) |
| `plan` | `'--quant-type'` | `'auto'` | `inferred` | — | [L204](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L204) |
| `plan` | `'--gpu-type'` | `'auto'` | `inferred` | — | [L205](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L205) |
| `plan` | `'--kernel-signature-log'` | `''` | `inferred` | — | [L212](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L212) |
| `plan` | `OPT_UNTUNED_CSV` | `''` | `inferred` | — | [L213](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L213) |
| `plan` | `'--shapes-json'` | `''` | `inferred` | — | [L214](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L214) |
| `plan` | `OPT_SHAPES_MANIFEST` | `''` | `inferred` | — | [L215](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L215) |
| `plan` | `OPT_DEMAND, 'demand_json'` | `''` | `inferred` | — | [L216](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L216) |
| `plan` | `'--tunableop-input'` | `''` | `inferred` | — | [L217](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py#L217) |

### kernel_rewrite_controller_command.py

[src/kernelforge/cli/kernel_rewrite_controller_command.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/kernel_rewrite_controller_command.py)

| Callable / group | Flag arguments / aliases | Declared default | Type | Other settings | Declaration |
| --- | --- | --- | --- | --- | --- |
| `kernel_rewrite_controller_command` | `'--handoff-dir'` | `implicit / unset` | `click.Path(exists=True, file_okay=False, dir_okay=True, readable=True, path_type=Path)` | required=True | [L16](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/kernel_rewrite_controller_command.py#L16) |
| `kernel_rewrite_controller_command` | `'--budget-minutes'` | `implicit / unset` | `click.FloatRange(min=0.0, min_open=True)` | required=True | [L26](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/kernel_rewrite_controller_command.py#L26) |
| `kernel_rewrite_controller_command` | `'--output-dir'` | `implicit / unset` | `click.Path(file_okay=False, dir_okay=True, writable=True, path_type=Path)` | required=True | [L32](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/kernel_rewrite_controller_command.py#L32) |

### options.py

[src/kernelforge/cli/options.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/options.py)

| Callable / group | Flag arguments / aliases | Declared default | Type | Other settings | Declaration |
| --- | --- | --- | --- | --- | --- |
| `_gpu_options` | `'--gpu-target'` | `None` | `inferred` | — | [L40](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/options.py#L40) |
| `_gpu_options` | `'--gpu-type'` | `None` | `inferred` | callback=_normalize_gpu_type | [L45](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/options.py#L45) |
| `_roofline_ceiling_option` | `'--roofline-ceiling', 'roofline_ceiling'` | `CEILING_OFF` | `click.Choice([CEILING_ON, CEILING_OFF], case_sensitive=False)` | — | [L63](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/options.py#L63) |
| `<module/shared>` | `'--model'` | `None` | `inferred` | — | [L116](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/options.py#L116) |
| `<module/shared>` | `'--agent-backend'` | `None` | `inferred` | callback=_validate_agent_provider | [L117](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/options.py#L117) |
| `<module/shared>` | `'--agent-cli'` | `None` | `inferred` | — | [L123](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/options.py#L123) |
| `<module/shared>` | `'--agent-timeout-sec'` | `None` | `click.IntRange(min=1)` | — | [L128](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/options.py#L128) |
| `<module/shared>` | `'--agent-reasoning-effort'` | `None` | `inferred` | — | [L134](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/options.py#L134) |
| `<module/shared>` | `'--agent-sandbox-mode'` | `None` | `inferred` | — | [L139](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/options.py#L139) |
| `<module/shared>` | `'--agent-fallback-provider'` | `None` | `inferred` | callback=_validate_fallback_provider | [L144](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/options.py#L144) |
| `<module/shared>` | `'--agent-precheck/--no-agent-precheck'` | `None` | `inferred` | — | [L151](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/options.py#L151) |
| `<module/shared>` | `'--agent-options-json', 'agent_options'` | `None` | `inferred` | callback=_parse_agent_options | [L156](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/options.py#L156) |

### roofline_ceiling_command.py

[src/kernelforge/cli/roofline_ceiling_command.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/roofline_ceiling_command.py)

| Callable / group | Flag arguments / aliases | Declared default | Type | Other settings | Declaration |
| --- | --- | --- | --- | --- | --- |
| `roofline_ceiling_command` | `'--workspace', 'workspace_dir'` | `implicit / unset` | `inferred` | required=True | [L53](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/roofline_ceiling_command.py#L53) |
| `roofline_ceiling_command` | `'--kernel', 'kernel_files'` | `implicit / unset` | `inferred` | multiple=True | [L54](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/roofline_ceiling_command.py#L54) |
| `roofline_ceiling_command` | `'--driver', 'driver_script'` | `''` | `inferred` | — | [L60](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/roofline_ceiling_command.py#L60) |
| `roofline_ceiling_command` | `'--config', 'config_path'` | `''` | `inferred` | — | [L61](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/roofline_ceiling_command.py#L61) |
| `roofline_ceiling_command` | `'--performance-command'` | `''` | `inferred` | — | [L67](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/roofline_ceiling_command.py#L67) |
| `roofline_ceiling_command` | `'--output-dir'` | `''` | `inferred` | — | [L73](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/roofline_ceiling_command.py#L73) |
| `roofline_ceiling_command` | `'--arch'` | `''` | `inferred` | — | [L74](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/roofline_ceiling_command.py#L74) |
| `roofline_ceiling_command` | `'--agent-provider'` | `''` | `inferred` | — | [L78](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/roofline_ceiling_command.py#L78) |
| `roofline_ceiling_command` | `'--agent-model'` | `''` | `inferred` | — | [L81](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/roofline_ceiling_command.py#L81) |
| `roofline_ceiling_command` | `'--agent-timeout-sec'` | `3600` | `int` | — | [L82](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/roofline_ceiling_command.py#L82) |
| `roofline_ceiling_command` | `'--agent-sandbox-mode'` | `None` | `inferred` | — | [L83](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/roofline_ceiling_command.py#L83) |
| `roofline_ceiling_command` | `'--run-timeout-sec'` | `1800` | `int` | — | [L89](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/roofline_ceiling_command.py#L89) |

**Total: 173 option declarations.**

## 2. Selected data schemas and defaults

These are inspected internal/provider contracts, not a promise of a stable public library API. Factories and environment resolution can override field defaults.

### KnowledgeConfig

[src/kernelforge/config/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/config/__init__.py#L102)

| Field | Annotation | Source default |
| --- | --- | --- |
| `mode` | `KnowledgeStoreMode` | `required` |
| `local_root` | `Path` | `required` |
| `kb_store_url` | `str` | `''` |
| `kb_store_token` | `str` | `''` |

### CeilingSwitch

[src/kernelforge/config/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/config/__init__.py#L182)

| Field | Annotation | Source default |
| --- | --- | --- |
| `roofline_ceiling` | `str` | `required` |

### Config

[src/kernelforge/config/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/config/__init__.py#L232)

| Field | Annotation | Source default |
| --- | --- | --- |
| `gpu_target` | `str` | `''` |
| `gpu_type` | `str` | `''` |
| `producer` | `str` | `''` |
| `workspace` | `str` | `''` |
| `agent_backend` | `str` | `'auto'` |
| `agent_model` | `str` | `''` |
| `agent_cli` | `str` | `''` |
| `agent_timeout_sec` | `int` | `1800` |
| `agent_reasoning_effort` | `str` | `DEFAULT_REASONING_EFFORT` |
| `agent_sandbox_mode` | `str` | `'bypass'` |
| `agent_precheck` | `bool` | `True` |
| `agent_fallback_provider` | `str` | `'claude'` |
| `agent_options` | `dict` | `field(default_factory=dict)` |
| `max_turns` | `int` | `500` |
| `project_root` | `Path` | `field(default_factory=default_project_root)` |
| `experiments_dir` | `Path` | `field(default=None)` |
| `local_knowledge_dir` | `Path` | `field(default=None)` |
| `knowledge_config` | `KnowledgeConfig \| None` | `field(default=None)` |
| `include_mori_kb` | `bool \| None` | `field(default=None)` |
| `defer_knowledge_maps` | `bool \| None` | `field(default=None)` |

### AgentCapabilities

[src/kernelforge/agent_backends/base.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/base.py#L82)

| Field | Annotation | Source default |
| --- | --- | --- |
| `writable` | `bool` | `True` |
| `resumable` | `bool` | `False` |
| `stop_hooks` | `bool` | `False` |
| `native_subagents` | `bool` | `False` |
| `workspace_guard` | `bool` | `False` |
| `mcp` | `bool` | `False` |
| `sandbox` | `bool` | `False` |
| `probe` | `bool` | `False` |
| `requires_workspace_cwd` | `bool` | `False` |
| `session_env` | `bool` | `False` |
| `session_process_mark` | `bool` | `False` |
| `shared_prompt_cache` | `bool` | `False` |

### AgentRuntimeConfig

[src/kernelforge/agent_backends/base.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/base.py#L114)

| Field | Annotation | Source default |
| --- | --- | --- |
| `provider` | `str` | `required` |
| `model` | `str` | `required` |
| `executable` | `str` | `''` |
| `timeout_sec` | `int` | `1800` |
| `reasoning_effort` | `str` | `DEFAULT_REASONING_EFFORT` |
| `sandbox_mode` | `str` | `'bypass'` |
| `precheck` | `bool` | `True` |
| `fallback_provider` | `str` | `''` |
| `options` | `dict[str, Any]` | `field(default_factory=dict)` |

### AgentRuntimeSettings

[src/kernelforge/agent_backends/base.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/base.py#L143)

| Field | Annotation | Source default |
| --- | --- | --- |
| `executable` | `str` | `''` |
| `timeout_sec` | `int` | `1800` |
| `reasoning_effort` | `str` | `DEFAULT_REASONING_EFFORT` |
| `sandbox_mode` | `str` | `'bypass'` |
| `precheck` | `bool` | `True` |
| `fallback_provider` | `str` | `''` |
| `options` | `Mapping[str, Any] \| None` | `None` |

### AgentToolPolicy

[src/kernelforge/agent_backends/base.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/base.py#L163)

| Field | Annotation | Source default |
| --- | --- | --- |
| `read` | `bool` | `True` |
| `search` | `bool` | `True` |
| `write` | `bool` | `False` |
| `shell` | `bool` | `False` |
| `max_turns` | `int \| None` | `1` |
| `permission_mode` | `str` | `''` |
| `bare` | `bool` | `True` |
| `thinking_budget_tokens` | `int` | `0` |
| `extra_tools` | `tuple[str, ...]` | `()` |

### AgentRunSpec

[src/kernelforge/agent_backends/base.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/base.py#L221)

| Field | Annotation | Source default |
| --- | --- | --- |
| `system_prompt` | `str` | `required` |
| `user_prompt` | `str` | `required` |
| `cwd` | `str` | `required` |
| `model` | `str` | `''` |
| `writable` | `bool` | `True` |
| `timeout_sec` | `int \| None` | `None` |
| `reasoning_effort` | `str` | `''` |
| `additional_directories` | `list[str]` | `field(default_factory=list)` |
| `target_files` | `list[str]` | `field(default_factory=list)` |
| `driver_script` | `str` | `''` |
| `protected_globs` | `list[str]` | `field(default_factory=list)` |
| `allow_dirty_targets` | `bool` | `False` |
| `allow_untracked` | `bool` | `False` |
| `read_only_resume` | `bool` | `False` |
| `tool_policy` | `AgentToolPolicy \| None` | `None` |
| `hooks` | `AgentHooks \| None` | `None` |
| `subagents` | `dict[str, AgentRole]` | `field(default_factory=dict)` |
| `mcp_servers` | `dict[str, StdioMcpServer]` | `field(default_factory=dict)` |
| `provider_options` | `dict[str, Any]` | `field(default_factory=dict)` |
| `progress_log` | `list[str] \| None` | `None` |
| `allow_dirty_baseline` | `bool \| None` | `None` |
| `protected_paths` | `list[str]` | `field(default_factory=list)` |
| `env` | `dict[str, str]` | `field(default_factory=dict)` |
| `ignored_untracked_globs` | `list[str]` | `field(default_factory=list)` |
| `max_reasoning_effort` | `str` | `''` |
| `role` | `str` | `''` |
| `commit_new_paths` | `list[str]` | `field(default_factory=list)` |
| `allow_tracked_changes` | `bool` | `True` |
| `protected_path_rules` | `ProtectedPathRules \| None` | `None` |
| `declared_tool_policy` | `AgentToolPolicy \| None` | `None` |
| `shared_prompt_prefix` | `str` | `''` |
| `on_response_started` | `Callable[[], None] \| None` | `None` |
| `output_schema` | `type[BaseModel] \| None` | `None` |

### CampaignConfig

[src/kernelforge/workflows/forge_loop/campaign/campaign_config.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/campaign/campaign_config.py#L48)

| Field | Annotation | Source default |
| --- | --- | --- |
| `kernel_path` | `str` | `''` |
| `driver_path` | `str` | `''` |
| `driver_sha256` | `str` | `''` |
| `source_files` | `list[str]` | `field(default_factory=list)` |
| `program_md_path` | `str` | `''` |
| `program_md_sha256` | `str` | `''` |
| `snr_threshold` | `float` | `DEFAULT_SNR_THRESHOLD_DB` |
| `gpu_target` | `str` | `''` |
| `gpu_type` | `str` | `'mi355x'` |
| `kernel_backend` | `str` | `''` |
| `task_type` | `str` | `''` |
| `target_functions` | `list[str]` | `field(default_factory=list)` |
| `git_branch` | `str` | `''` |
| `base_commit` | `str` | `''` |
| `framework` | `str` | `''` |
| `operator_name` | `str` | `''` |
| `producer` | `str` | `''` |
| `implementation_signature` | `str` | `''` |
| `implementation_identity` | `dict` | `field(default_factory=dict)` |
| `nproc_per_node` | `int` | `1` |
| `bench_repeat` | `int` | `1` |
| `case_aggregate` | `CaseAggregate` | `CaseAggregate.ARITHMETIC` |
| `commit_new_paths` | `list[str]` | `field(default_factory=list)` |
| `agent_relay` | `AgentRelayPolicy \| None` | `None` |

### BestRecord

[src/kernelforge/workflows/forge_loop/campaign/run_state.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/campaign/run_state.py#L59)

| Field | Annotation | Source default |
| --- | --- | --- |
| `iteration` | `int` | `0` |
| `wall_ms` | `float \| None` | `None` |
| `mean_case_speedup` | `float \| None` | `None` |
| `commit_hash` | `str` | `''` |
| `plan` | `str` | `''` |
| `source` | `str` | `''` |

### StallState

[src/kernelforge/workflows/forge_loop/campaign/run_state.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/campaign/run_state.py#L72)

| Field | Annotation | Source default |
| --- | --- | --- |
| `no_improvement_iters` | `int` | `0` |
| `unresolved_stall_iters` | `int` | `0` |
| `last_supervisor_iter` | `int` | `0` |
| `last_supervisor_attempt_iter` | `int` | `0` |

### RunState

[src/kernelforge/workflows/forge_loop/campaign/run_state.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/campaign/run_state.py#L103)

| Field | Annotation | Source default |
| --- | --- | --- |
| `campaign_id` | `str` | `''` |
| `session_index` | `int` | `0` |
| `session_status` | `str` | `''` |
| `last_experiment_id` | `str` | `''` |
| `kernel_path` | `str` | `''` |
| `task_fingerprint` | `str` | `''` |
| `git_branch` | `str` | `''` |
| `head_commit` | `str` | `''` |
| `iteration` | `int` | `0` |
| `next_iteration` | `int` | `1` |
| `cumulative` | `CumulativeCounters` | `field(default_factory=CumulativeCounters)` |
| `intervention_count` | `int` | `0` |
| `agent_relay` | `AgentRelayState` | `field(default_factory=AgentRelayState)` |
| `agent_availability_snapshot` | `AgentAvailabilitySnapshot` | `field(default_factory=AgentAvailabilitySnapshot)` |
| `phase` | `str` | `PHASE_EXPLORE` |
| `search_mode` | `str` | `SEARCH_MODE_EXPLOIT` |
| `search_reason_codes` | `list[str]` | `field(default_factory=list)` |
| `search_objective` | `str` | `OBJECTIVE_CANONICAL_GAIN` |
| `baseline_wall_ms` | `float \| None` | `None` |
| `pristine_baseline_wall_ms` | `float \| None` | `None` |
| `baseline_case_times` | `dict` | `field(default_factory=dict)` |
| `best_case_times` | `dict` | `field(default_factory=dict)` |
| `unscored_cases` | `list[str]` | `field(default_factory=list)` |
| `search_start_mean_case_speedup` | `float \| None` | `None` |
| `best` | `BestRecord` | `field(default_factory=BestRecord)` |
| `stall` | `StallState` | `field(default_factory=StallState)` |
| `analysis` | `AnalysisRefreshState` | `field(default_factory=AnalysisRefreshState)` |
| `campaign_sec` | `float` | `0.0` |
| `pinned_iterations` | `list[int]` | `field(default_factory=list)` |
| `ceiling_report_path` | `str` | `''` |
| `termination_reason` | `str` | `''` |

### IterationConfig

[src/kernelforge/workflows/forge_loop/iteration/iteration_types.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/iteration_types.py#L26)

| Field | Annotation | Source default |
| --- | --- | --- |
| `kernel_file` | `str` | `required` |
| `driver_script` | `str` | `required` |
| `canonical_driver_sha256` | `str` | `''` |
| `campaign_base_commit` | `str` | `''` |
| `build_command` | `list[str] \| None` | `None` |
| `build_dir` | `str \| None` | `None` |
| `target_wall_ms` | `float \| None` | `None` |
| `baseline_wall_ms` | `float \| None` | `None` |
| `baseline_case_times` | `dict` | `field(default_factory=dict)` |
| `publication_baseline_wall_ms` | `float \| None` | `None` |
| `pristine_baseline_wall_ms` | `float \| None` | `None` |
| `warm_start_wall_ms` | `float \| None` | `None` |
| `warm_start_mean_case_speedup` | `float \| None` | `None` |
| `warm_start_bench` | `dict` | `field(default_factory=dict)` |
| `preloop_baseline_unscored_cases` | `list[str]` | `field(default_factory=list)` |
| `snr_threshold` | `float` | `DEFAULT_SNR_THRESHOLD_DB` |
| `max_time_hours` | `float` | `8.0` |
| `deadline_unix` | `float \| None` | `None` |
| `budget_reserve_sec` | `int` | `1800` |
| `build_timeout_sec` | `int` | `900` |
| `validate_stage_timeout_sec` | `int` | `1800` |
| `bench_timeout_sec` | `int` | `300` |
| `git_branch` | `str` | `'kernel-agent-optimize'` |
| `workspace_dir` | `str` | `'.'` |
| `experiment_id` | `str` | `''` |
| `backend` | `str` | `''` |
| `kernel_backend` | `str` | `''` |
| `task_type` | `str` | `''` |
| `source_files` | `list[str]` | `field(default_factory=list)` |
| `target_functions` | `list[str]` | `field(default_factory=list)` |
| `supervise_after` | `int` | `SUPERVISE_AFTER_ROUNDS` |
| `supervise_cooldown` | `int` | `3` |
| `diversify_after` | `int` | `DIVERSIFY_AFTER_ROUNDS` |
| `program_md` | `str` | `''` |
| `pr_reference_labels` | `tuple[str, ...]` | `()` |
| `pr_reference_context` | `str` | `''` |
| `pr_kb_event` | `dict` | `field(default_factory=dict)` |
| `pr_kb_snapshot` | `dict` | `field(default_factory=dict)` |
| `operator_name` | `str` | `''` |
| `implementation_signature` | `str` | `''` |
| `implementation_identity` | `dict` | `field(default_factory=dict)` |
| `warm_start_commit` | `str` | `''` |
| `warm_start_solution_slug` | `str` | `''` |
| `warm_start_publication` | `dict` | `field(default_factory=dict)` |
| `bench_repeat` | `int` | `1` |
| `case_aggregate` | `CaseAggregate` | `CaseAggregate.ARITHMETIC` |
| `lanes` | `int` | `1` |
| `nproc_per_node` | `int` | `1` |
| `commit_new_paths` | `list[str]` | `field(default_factory=list)` |
| `config_coverage_min_move_ratio` | `float` | `CONFIG_COVERAGE_MIN_MOVE_RATIO` |
| `roofline_target` | `float` | `0.0` |

### IterationResult

[src/kernelforge/workflows/forge_loop/iteration/iteration_types.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/iteration_types.py#L268)

| Field | Annotation | Source default |
| --- | --- | --- |
| `iteration` | `int` | `required` |
| `duration_sec` | `float` | `required` |
| `validation_passed` | `bool` | `required` |
| `validation_summary` | `str` | `required` |
| `validation_outcome` | `str` | `''` |
| `wall_ms` | `float \| None` | `None` |
| `mean_case_speedup` | `float \| None` | `None` |
| `snr_db` | `float \| None` | `None` |
| `vgpr` | `int \| None` | `None` |
| `kept` | `bool` | `False` |
| `commit_hash` | `str` | `''` |
| `agent_rationale` | `str` | `''` |
| `error_output` | `str` | `''` |
| `crashed` | `bool` | `False` |
| `bench_detail` | `dict` | `field(default_factory=dict)` |
| `session_end_reason` | `str` | `''` |
| `turns` | `int \| None` | `None` |
| `integrity_violation` | `bool` | `False` |
| `workspace_contention` | `str` | `''` |
| `agent_profile_id` | `str` | `''` |
| `agent_provider` | `str` | `''` |
| `agent_model` | `str` | `''` |
| `blockage_epoch` | `int` | `0` |

### CandidateRecord

[src/kernelforge/workflows/forge_loop/campaign/archive.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/campaign/archive.py#L30)

| Field | Annotation | Source default |
| --- | --- | --- |
| `iteration` | `int` | `required` |
| `commit_hash` | `str` | `''` |
| `decision` | `str` | `''` |
| `kept` | `bool` | `False` |
| `validation_passed` | `bool` | `False` |
| `wall_ms` | `float \| None` | `None` |
| `mean_case_speedup` | `float \| None` | `None` |
| `bench_detail` | `dict \| None` | `None` |
| `snr_db` | `float \| None` | `None` |
| `vgpr` | `int \| None` | `None` |
| `baseline_wall_ms` | `float \| None` | `None` |
| `best_wall_ms_before` | `float \| None` | `None` |
| `best_mean_case_speedup_before` | `float \| None` | `None` |
| `plan` | `str` | `''` |
| `rationale` | `str` | `''` |
| `session_end_reason` | `str` | `''` |
| `turns` | `int \| None` | `None` |
| `agent_profile_id` | `str` | `''` |
| `agent_provider` | `str` | `''` |
| `agent_model` | `str` | `''` |
| `blockage_epoch` | `int` | `0` |
| `kernel_file` | `str` | `''` |
| `shape` | `dict \| None` | `None` |
| `kernel_source` | `str` | `''` |
| `change_diff` | `str` | `''` |
| `validation_text` | `str` | `''` |

### HandoffBundle

[src/kernelforge/workflows/rewrite_controller/contracts.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/rewrite_controller/contracts.py#L60)

| Field | Annotation | Source default |
| --- | --- | --- |
| `root` | `Path` | `required` |
| `workload` | `str` | `required` |
| `serving_context` | `str` | `required` |
| `trace_evidence` | `str` | `required` |
| `repositories` | `tuple[Path, ...]` | `required` |
| `served_trees` | `Mapping[Path, Path]` | `field(default_factory=dict)` |

### KernelRewriteTask

[src/kernelforge/workflows/rewrite_controller/contracts.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/rewrite_controller/contracts.py#L78)

| Field | Annotation | Source default |
| --- | --- | --- |
| `identity` | `KernelRecipeIdentity` | `required` |
| `operator_id` | `str` | `required` |
| `base_commit` | `str` | `required` |
| `repo_root` | `Path` | `required` |
| `kernel_path` | `str` | `required` |
| `operator_name` | `str` | `required` |
| `driver_path` | `str` | `required` |
| `priority` | `int` | `required` |
| `source_files` | `tuple[str, ...]` | `()` |
| `target_functions` | `tuple[str, ...]` | `()` |
| `gpu_pct` | `Any` | `None` |
| `shape_cases` | `Any` | `()` |
| `reason` | `str` | `''` |
| `evidence` | `tuple[Any, ...]` | `()` |
| `world_size` | `int` | `1` |

### CaseCeiling

[src/kernelforge/roofline_ceiling/contract.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/roofline_ceiling/contract.py#L34)

| Field | Annotation | Source default |
| --- | --- | --- |
| `case_id` | `str` | `required` |
| `t_ideal_ms` | `float` | `required` |

### CeilingReport

[src/kernelforge/roofline_ceiling/contract.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/roofline_ceiling/contract.py#L42)

| Field | Annotation | Source default |
| --- | --- | --- |
| `cases` | `tuple[CaseCeiling, ...]` | `required` |

### Additional measurement, assembly and tuning contracts

#### AgentRunResult

[src/kernelforge/agent_backends/base.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/base.py#L350)

| Field | Annotation | Source default |
| --- | --- | --- |
| `text` | `str` | `''` |
| `subtype` | `str` | `''` |
| `num_turns` | `int \| None` | `None` |
| `end_reason` | `str` | `'agent_stopped'` |
| `session_id` | `str` | `''` |
| `tool_calls` | `list[tuple[str, dict[str, Any]]]` | `field(default_factory=list)` |
| `file_changes` | `list[str]` | `field(default_factory=list)` |
| `usage` | `dict[str, Any]` | `field(default_factory=dict)` |
| `findings` | `list[str]` | `field(default_factory=list)` |
| `edit_count` | `int` | `0` |
| `target_edit_count` | `int \| None` | `None` |
| `stderr_tail` | `str` | `''` |
| `workspace_contention` | `str` | `''` |
| `structured_output` | `Any` | `None` |

#### AgentRole

[src/kernelforge/agent_backends/base.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/base.py#L197)

| Field | Annotation | Source default |
| --- | --- | --- |
| `description` | `str` | `required / no class default` |
| `instructions` | `str` | `required / no class default` |
| `model` | `str` | `''` |
| `reasoning_effort` | `str` | `''` |
| `writable` | `bool` | `False` |
| `tool_policy` | `AgentToolPolicy \| None` | `None` |

#### StdioMcpServer

[src/kernelforge/agent_backends/base.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/base.py#L209)

| Field | Annotation | Source default |
| --- | --- | --- |
| `command` | `str` | `required / no class default` |
| `args` | `tuple[str, ...]` | `()` |
| `env` | `dict[str, str]` | `field(default_factory=dict)` |
| `startup_timeout_sec` | `int \| None` | `None` |
| `tool_timeout_sec` | `int \| None` | `None` |
| `tools` | `tuple[str, ...]` | `()` |

#### BenchRun

[src/kernelforge/evaluation/benchmark/runner.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/benchmark/runner.py#L109)

| Field | Annotation | Source default |
| --- | --- | --- |
| `driver_script` | `str` | `required / no class default` |
| `driver_args` | `list[str] \| None` | `None` |
| `warmup_iters` | `int` | `10` |
| `bench_iters` | `int` | `30` |
| `repeat` | `int` | `1` |
| `env` | `Mapping[str, str] \| None` | `None` |

#### ReferenceCases

[src/kernelforge/evaluation/benchmark/baseline.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/benchmark/baseline.py#L32)

| Field | Annotation | Source default |
| --- | --- | --- |
| `case_times` | `dict[str, float]` | `required / no class default` |
| `unusable_entries` | `tuple[str, ...]` | `required / no class default` |
| `unreadable_reason` | `str` | `''` |

#### BaselineReferenceCheck

[src/kernelforge/evaluation/benchmark/baseline.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/benchmark/baseline.py#L41)

| Field | Annotation | Source default |
| --- | --- | --- |
| `compared_case_count` | `int` | `0` |
| `measured_case_count` | `int` | `0` |
| `reference_case_count` | `int` | `0` |
| `unusable_entries` | `tuple[str, ...]` | `()` |
| `drift_tolerance` | `float` | `BASELINE_DRIFT_TOLERANCE` |
| `tolerance_overridden` | `bool` | `False` |
| `unverified_reason` | `str` | `''` |

#### ValidationResult

[src/kernelforge/evaluation/correctness/pipeline.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/correctness/pipeline.py#L15)

| Field | Annotation | Source default |
| --- | --- | --- |
| `stage` | `int` | `required / no class default` |
| `stage_name` | `str` | `required / no class default` |
| `passed` | `bool` | `required / no class default` |
| `details` | `str` | `required / no class default` |
| `outcome` | `str` | `''` |
| `snr_db` | `float \| None` | `None` |
| `output` | `str` | `''` |

#### ValidationReport

[src/kernelforge/evaluation/correctness/pipeline.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/correctness/pipeline.py#L42)

| Field | Annotation | Source default |
| --- | --- | --- |
| `results` | `list[ValidationResult]` | `field(default_factory=list)` |

#### CanonicalCorrectnessResult

[src/kernelforge/evaluation/correctness/canonical.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/correctness/canonical.py#L32)

| Field | Annotation | Source default |
| --- | --- | --- |
| `passed` | `bool` | `required / no class default` |
| `detail` | `str` | `required / no class default` |
| `output` | `str` | `''` |
| `unverified_reason` | `str` | `''` |
| `outcome` | `str` | `''` |
| `numerical_evidence` | `dict \| None` | `None` |

#### RegisterInfo

[src/kernelforge/evaluation/profiling/compiler_output.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/profiling/compiler_output.py#L15)

| Field | Annotation | Source default |
| --- | --- | --- |
| `vgpr` | `int` | `0` |
| `agpr` | `int` | `0` |
| `sgpr` | `int` | `0` |
| `lds_bytes` | `int` | `0` |
| `spill_bytes` | `int` | `0` |
| `occupancy` | `int` | `0` |
| `occupancy_rule` | `OccupancyRule` | `CDNA_OCCUPANCY` |

#### TritonAssembly

[src/kernelforge/kernel_backends/assembly/triton.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/triton.py#L103)

| Field | Annotation | Source default |
| --- | --- | --- |

#### FlyDSLAssembly

[src/kernelforge/kernel_backends/assembly/capture.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/capture.py#L132)

| Field | Annotation | Source default |
| --- | --- | --- |

#### HIPAssembly

[src/kernelforge/kernel_backends/assembly/hip_source.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/hip_source.py#L86)

| Field | Annotation | Source default |
| --- | --- | --- |

#### AssemblyTask

[src/kernelforge/kernel_backends/assembly/prepare.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/prepare.py#L41)

| Field | Annotation | Source default |
| --- | --- | --- |
| `kernel` | `str` | `required / no class default` |
| `driver` | `str` | `required / no class default` |
| `sources` | `list[str]` | `required / no class default` |
| `threshold` | `float` | `required / no class default` |

#### ServingWorkload

[src/kernelforge/workflows/gemm_tune/pipeline.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/pipeline.py#L573)

| Field | Annotation | Source default |
| --- | --- | --- |
| `tp` | `int` | `required / no class default` |
| `conc` | `int` | `required / no class default` |
| `tokens` | `str` | `required / no class default` |
| `m_grid` | `str` | `required / no class default` |

#### ShapeSources

[src/kernelforge/workflows/gemm_tune/pipeline.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/pipeline.py#L608)

| Field | Annotation | Source default |
| --- | --- | --- |
| `untuned_csv` | `str` | `required / no class default` |
| `moe_untuned_csv` | `str` | `required / no class default` |
| `shapes_json` | `str` | `required / no class default` |
| `shapes_manifest` | `str` | `required / no class default` |
| `demand_json` | `str` | `required / no class default` |
| `tunableop_input` | `str` | `required / no class default` |
| `kernel_signature_log` | `str` | `required / no class default` |

#### GpuSelection

[src/kernelforge/workflows/gemm_tune/pipeline.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/pipeline.py#L621)

| Field | Annotation | Source default |
| --- | --- | --- |
| `gpu_ids` | `str` | `required / no class default` |
| `skip_gpu_check` | `bool` | `required / no class default` |

#### BenchSettings

[src/kernelforge/workflows/gemm_tune/pipeline.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/pipeline.py#L583)

| Field | Annotation | Source default |
| --- | --- | --- |
| `iters` | `int` | `required / no class default` |
| `warmup` | `int` | `required / no class default` |
| `min_improvement_pct` | `float` | `required / no class default` |

#### TuneTimeouts

[src/kernelforge/workflows/gemm_tune/pipeline.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/pipeline.py#L592)

| Field | Annotation | Source default |
| --- | --- | --- |
| `timeout` | `int` | `required / no class default` |
| `global_timeout` | `int` | `required / no class default` |

#### TunerChoice

[src/kernelforge/workflows/gemm_tune/pipeline.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/pipeline.py#L600)

| Field | Annotation | Source default |
| --- | --- | --- |
| `tuner` | `str` | `required / no class default` |
| `max_tuners` | `int` | `required / no class default` |

#### TuneRequest

[src/kernelforge/workflows/gemm_tune/pipeline.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/pipeline.py#L629)

| Field | Annotation | Source default |
| --- | --- | --- |
| `model_path` | `str` | `required / no class default` |
| `target` | `RoutingTarget` | `required / no class default` |
| `workload` | `ServingWorkload` | `required / no class default` |
| `mp` | `int` | `required / no class default` |
| `output_dir` | `str` | `required / no class default` |
| `bench` | `BenchSettings` | `required / no class default` |
| `timeouts` | `TuneTimeouts` | `required / no class default` |
| `thorough` | `bool` | `required / no class default` |
| `choice` | `TunerChoice` | `required / no class default` |
| `sources` | `ShapeSources` | `required / no class default` |
| `gpus` | `GpuSelection` | `required / no class default` |
| `kb_current_lib` | `str` | `required / no class default` |
| `verbose` | `bool` | `required / no class default` |

#### CaseAttainment

[src/kernelforge/roofline_ceiling/attainment.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/roofline_ceiling/attainment.py#L46)

| Field | Annotation | Source default |
| --- | --- | --- |
| `case_id` | `str` | `required / no class default` |
| `t_ideal_ms` | `float` | `required / no class default` |
| `t_current_ms` | `float` | `required / no class default` |
| `attainment` | `float` | `required / no class default` |

#### Attainment

[src/kernelforge/roofline_ceiling/attainment.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/roofline_ceiling/attainment.py#L61)

| Field | Annotation | Source default |
| --- | --- | --- |
| `mean` | `float \| None` | `required / no class default` |
| `cases` | `tuple[CaseAttainment, ...]` | `required / no class default` |
| `excluded` | `dict[str, str]` | `required / no class default` |

## 3. Literal environment-variable names

Names below are statically found in core Python configuration/runtime calls. No process environment or credentials were read. Dynamic names, shell scripts and indirect helper resolution are not an exhaustive environment specification.

| Variable name | Source declaration / read |
| --- | --- |
| `AITER_CONFIG_FMOE` | [dispatch.py:L317](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tier3/dispatch.py#L317) |
| `AITER_JIT_DIR` | [aiter_cache.py:L554](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/utils/aiter_cache.py#L554) |
| `AITER_LOG_TUNED_CONFIG` | [pipeline.py:L85](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/pipeline.py#L85) |
| `AITER_ROOT_DIR` | [aiter_cache.py:L553](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/utils/aiter_cache.py#L553); [aiter_script_map.py:L40](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/aiter_script_map.py#L40) |
| `ANTHROPIC_BASE_URL` | [claude.py:L342](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/claude.py#L342); [gateway.py:L89](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/gateway.py#L89); [gateway.py:L133](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/gateway.py#L133) |
| `ANTHROPIC_CUSTOM_HEADERS` | [gateway.py:L91](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/gateway.py#L91); [gateway.py:L135](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/gateway.py#L135) |
| `CLAUDE_MODEL` | [__init__.py:L51](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/config/__init__.py#L51) |
| `CODEX_MODEL` | [__init__.py:L49](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/config/__init__.py#L49) |
| `CUDA_VISIBLE_DEVICES` | [aiter_splitk_validate.py:L37](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/aiter_splitk_validate.py#L37) |
| `FORGE_AGENT_BACKEND` | [__init__.py:L350](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/config/__init__.py#L350) |
| `FORGE_AGENT_CLI` | [claude.py:L212](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/claude.py#L212); [codex.py:L400](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/codex.py#L400); [__init__.py:L361](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/config/__init__.py#L361) |
| `FORGE_AGENT_FALLBACK_PROVIDER` | [__init__.py:L383](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/config/__init__.py#L383) |
| `FORGE_AGENT_PRECHECK` | [__init__.py:L380](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/config/__init__.py#L380) |
| `FORGE_AGENT_SANDBOX_MODE` | [__init__.py:L378](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/config/__init__.py#L378); [agent_selection.py:L72](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/agent_selection.py#L72) |
| `FORGE_AGENT_TIMEOUT_SEC` | [__init__.py:L365](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/config/__init__.py#L365) |
| `FORGE_AITER_CACHE_OWNER_PID` | [aiter_cache.py:L552](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/utils/aiter_cache.py#L552) |
| `FORGE_AITER_CACHE_ROOT` | [aiter_cache.py:L280](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/utils/aiter_cache.py#L280); [aiter_cache.py:L542](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/utils/aiter_cache.py#L542) |
| `FORGE_AITER_WARM_JIT_DIR` | [aiter_cache.py:L337](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/utils/aiter_cache.py#L337) |
| `FORGE_EXTERNAL_IGNORE_DIRS` | [external_artifacts.py:L31](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/preparation/external_artifacts.py#L31) |
| `FORGE_FAULTED_BLOCKLIST` | [tune_robustness.py:L59](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tune_robustness.py#L59) |
| `FORGE_FINALIZE_RESERVE_SEC` | [run_context.py:L44](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/bootstrap/run_context.py#L44) |
| `FORGE_FUSION_AGENT_TIMEOUT_SEC` | [agent_selection.py:L87](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/agent_selection.py#L87) |
| `FORGE_FUSION_SERVING_CHECK` | [serving_gate.py:L166](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/serving_gate.py#L166) |
| `FORGE_FUSION_VENDOR` | [locate.py:L205](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/locate.py#L205) |
| `FORGE_HARNESS_ALIGN_ATTEMPTS` | [harness_authoring.py:L112](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/harness_authoring.py#L112) |
| `FORGE_LOCAL_KNOWLEDGE` | [discover.py:L313](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/discover.py#L313) |
| `FORGE_MAX_FUSIONS` | [discover.py:L92](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/discover.py#L92) |
| `FORGE_MAX_SPLITK` | [_aiter_dense_common.py:L313](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tuners/_aiter_dense_common.py#L313) |
| `FORGE_PERMISSION_MODE` | [claude.py:L692](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/claude.py#L692); [flydsl_rewrite_driver_preparation.py:L366](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/flydsl_rewrite/flydsl_rewrite_driver_preparation.py#L366); [task_preparer.py:L301](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/preparation/task_preparer.py#L301); [opportunity_agent.py:L680](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/rewrite_controller/opportunity_agent.py#L680) |
| `FORGE_PREFLIGHT_BENCH_TIMEOUT` | [task_preflight.py:L226](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/preparation/task_preflight.py#L226) |
| `FORGE_PREFLIGHT_CORRECTNESS_TIMEOUT` | [task_preflight.py:L225](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/preparation/task_preflight.py#L225) |
| `FORGE_PREFLIGHT_DIAG_CHARS` | [task_preflight.py:L233](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/preparation/task_preflight.py#L233) |
| `FORGE_PREFLIGHT_GRAPH_TIMEOUT` | [task_preflight.py:L229](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/preparation/task_preflight.py#L229) |
| `FORGE_PREPARE_ATTEMPT_CAP` | [task_preparer.py:L68](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/preparation/task_preparer.py#L68) |
| `FORGE_PREPARE_MAX_ATTEMPTS` | [task_preparer.py:L63](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/preparation/task_preparer.py#L63) |
| `FORGE_PREPARE_MAX_WALL` | [task_preparer.py:L64](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/preparation/task_preparer.py#L64) |
| `FORGE_PREPARE_MIN_RETRY` | [task_preparer.py:L71](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/preparation/task_preparer.py#L71) |
| `FORGE_PROFILE_TIMEOUT_SEC` | [run.py:L588](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/bootstrap/run.py#L588) |
| `FORGE_SALVAGE_RESERVE` | [task_preparer.py:L73](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/preparation/task_preparer.py#L73) |
| `FORGE_SCRIPT_PROBE_CACHE` | [script_probe.py:L72](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/script_probe.py#L72) |
| `FORGE_SPLITK_TRIAL` | [_aiter_dense_common.py:L289](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tuners/_aiter_dense_common.py#L289); [_aiter_dense_common.py:L303](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tuners/_aiter_dense_common.py#L303); [_graph_retime.py:L76](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tuners/_graph_retime.py#L76) |
| `FORGE_TUNE_TASK_TIMEOUT` | [tune_robustness.py:L46](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tune_robustness.py#L46) |
| `GPU_TARGET` | [__init__.py:L355](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/config/__init__.py#L355); [campaign_config.py:L324](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/campaign/campaign_config.py#L324) |
| `HIP_VISIBLE_DEVICES` | [author.py:L506](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/author.py#L506); [aiter_splitk_validate.py:L36](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/aiter_splitk_validate.py#L36) |
| `KERNELFORGE_DEFER_KNOWLEDGE_MAPS` | [__init__.py:L340](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/config/__init__.py#L340) |
| `KERNELFORGE_INCLUDE_MORI_KB` | [__init__.py:L336](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/config/__init__.py#L336) |
| `KERNELFORGE_PROJECT_ROOT` | [resources.py:L74](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/config/resources.py#L74) |
| `KERNEL_WORKSPACE` | [__init__.py:L358](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/config/__init__.py#L358) |
| `LOCAL_RANK` | [dist_harness.py:L353](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/preparation/dist_harness.py#L353) |
| `OPENAI_API_KEY` | [gateway.py:L147](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/gateway.py#L147) |
| `OPENAI_BASE_URL` | [gateway.py:L146](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/gateway.py#L146) |
| `OPENAI_CUSTOM_HEADERS` | [gateway.py:L130](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/gateway.py#L130) |
| `PR_KB_BUDGET_SEC` | [client.py:L109](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/pr_knowledge/client.py#L109) |
| `PR_KB_ENABLE` | [pr_references.py:L33](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/bootstrap/pr_references.py#L33) |
| `PR_KB_FALLBACK_MIN_WORTH` | [search.py:L335](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/pr_knowledge/search.py#L335) |
| `PR_KB_MAX_BYTES` | [references.py:L143](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/pr_knowledge/references.py#L143) |
| `PR_KB_MIN_WORTH` | [search.py:L334](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/pr_knowledge/search.py#L334) |
| `PR_KB_REPO` | [mcp_server.py:L131](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/pr_knowledge/mcp_server.py#L131) |
| `PR_KB_TIMEOUT_SEC` | [client.py:L108](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/pr_knowledge/client.py#L108) |
| `PR_KB_TOP_K` | [references.py:L606](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/pr_knowledge/references.py#L606) |
| `PYTHONPATH` | [import_root.py:L39](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/utils/import_root.py#L39); [attempt.py:L64](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/flydsl_rewrite/attempt.py#L64); [lanes.py:L185](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/bootstrap/lanes.py#L185); [run.py:L460](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/bootstrap/run.py#L460); [task_preflight.py:L486](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/preparation/task_preflight.py#L486); [vllm_dense_tunableop.py:L134](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tuners/vllm_dense_tunableop.py#L134) |
| `ROCM_PATH` | [capture.py:L189](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/capture.py#L189); [hip_source.py:L79](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/hip_source.py#L79); [hip_source.py:L106](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/hip_source.py#L106); [triton.py:L158](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/triton.py#L158) |
| `ROCR_VISIBLE_DEVICES` | [aiter_splitk_validate.py:L38](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/aiter_splitk_validate.py#L38) |
| `USER_DATA_PATH` | [resources.py:L77](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/config/resources.py#L77); [serving_smoke.py:L63](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/serving_smoke.py#L63); [source_snapshot.py:L189](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/source_snapshot.py#L189) |
| `WORLD_SIZE` | [dist_harness.py:L139](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/preparation/dist_harness.py#L139) |
| `XDG_CACHE_HOME` | [script_probe.py:L75](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/script_probe.py#L75) |

## 4. Python source-file index

Indexed 388 Python files / 91,726 lines under `src/kernelforge`, excluding tests. Bundled example/resource scripts are included. Source-tree presence is not installed toolchain coverage.

| Source file | Lines |
| --- | --- |
| [__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/__init__.py) | 4 |
| [agent_backends/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/__init__.py) | 62 |
| [agent_backends/base.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/base.py) | 396 |
| [agent_backends/claude.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/claude.py) | 934 |
| [agent_backends/codex.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/codex.py) | 845 |
| [agent_backends/deepseek.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/deepseek.py) | 425 |
| [agent_backends/gateway.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/gateway.py) | 189 |
| [agent_backends/registry.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/registry.py) | 467 |
| [agent_backends/runtime.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/runtime.py) | 55 |
| [agent_backends/session_resume.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/session_resume.py) | 407 |
| [agent_backends/structured_output.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/structured_output.py) | 91 |
| [agent_backends/usage.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/usage.py) | 207 |
| [agent_backends/usage_ledger.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/usage_ledger.py) | 121 |
| [agent_backends/workspace_guard.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/agent_backends/workspace_guard.py) | 802 |
| [cli/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/__init__.py) | 31 |
| [cli/__main__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/__main__.py) | 9 |
| [cli/export_runs_command.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/export_runs_command.py) | 59 |
| [cli/forge_fuse_command.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_fuse_command.py) | 276 |
| [cli/forge_loop_command.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_loop_command.py) | 386 |
| [cli/forge_rewrite_command.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/forge_rewrite_command.py) | 382 |
| [cli/gemm_tune_command.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/gemm_tune_command.py) | 246 |
| [cli/kernel_rewrite_controller_command.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/kernel_rewrite_controller_command.py) | 55 |
| [cli/option_groups.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/option_groups.py) | 29 |
| [cli/options.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/options.py) | 163 |
| [cli/roofline_ceiling_command.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/cli/roofline_ceiling_command.py) | 113 |
| [config/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/config/__init__.py) | 392 |
| [config/edit_policy.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/config/edit_policy.py) | 62 |
| [config/resources.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/config/resources.py) | 106 |
| [evaluation/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/__init__.py) | 4 |
| [evaluation/benchmark/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/benchmark/__init__.py) | 4 |
| [evaluation/benchmark/baseline.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/benchmark/baseline.py) | 197 |
| [evaluation/benchmark/runner.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/benchmark/runner.py) | 763 |
| [evaluation/correctness/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/correctness/__init__.py) | 4 |
| [evaluation/correctness/canonical.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/correctness/canonical.py) | 290 |
| [evaluation/correctness/driver.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/correctness/driver.py) | 101 |
| [evaluation/correctness/numerical.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/correctness/numerical.py) | 180 |
| [evaluation/correctness/pipeline.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/correctness/pipeline.py) | 108 |
| [evaluation/jit_rebuild.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/jit_rebuild.py) | 75 |
| [evaluation/profiling/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/profiling/__init__.py) | 4 |
| [evaluation/profiling/compiler_output.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/profiling/compiler_output.py) | 114 |
| [evaluation/profiling/registers.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/profiling/registers.py) | 72 |
| [evaluation/scoring.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/evaluation/scoring.py) | 317 |
| [examples/aiter-allreduce-forge-loop/driver.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/aiter-allreduce-forge-loop/driver.py) | 812 |
| [examples/flydsl-softmax-forge-loop/driver.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/flydsl-softmax-forge-loop/driver.py) | 167 |
| [examples/flydsl-softmax-forge-loop/graph_harness.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/flydsl-softmax-forge-loop/graph_harness.py) | 89 |
| [examples/flydsl-softmax-forge-loop/softmax_kernel.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/flydsl-softmax-forge-loop/softmax_kernel.py) | 300 |
| [examples/flydsl_gemma_rmsnorm/driver.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/flydsl_gemma_rmsnorm/driver.py) | 151 |
| [examples/flydsl_gemma_rmsnorm/graph_harness.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/flydsl_gemma_rmsnorm/graph_harness.py) | 89 |
| [examples/flydsl_gemma_rmsnorm/rmsnorm_kernel.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/flydsl_gemma_rmsnorm/rmsnorm_kernel.py) | 22 |
| [examples/gluon-softmax-forge-loop/driver.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/gluon-softmax-forge-loop/driver.py) | 153 |
| [examples/gluon-softmax-forge-loop/graph_harness.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/gluon-softmax-forge-loop/graph_harness.py) | 89 |
| [examples/gluon-softmax-forge-loop/softmax_kernel.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/gluon-softmax-forge-loop/softmax_kernel.py) | 88 |
| [examples/hip_gemma_fused_add_rmsnorm/driver.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/hip_gemma_fused_add_rmsnorm/driver.py) | 164 |
| [examples/hip_gemma_fused_add_rmsnorm/fused_add_rmsnorm_kernel.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/hip_gemma_fused_add_rmsnorm/fused_add_rmsnorm_kernel.py) | 23 |
| [examples/hip_gemma_fused_add_rmsnorm/graph_harness.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/hip_gemma_fused_add_rmsnorm/graph_harness.py) | 89 |
| [examples/mori_ep_dispatch_combine/driver.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/mori_ep_dispatch_combine/driver.py) | 551 |
| [examples/mori_ep_dispatch_combine/mori_ep_config.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/mori_ep_dispatch_combine/mori_ep_config.py) | 15 |
| [examples/triton-softmax-forge-loop/driver.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/triton-softmax-forge-loop/driver.py) | 153 |
| [examples/triton-softmax-forge-loop/graph_harness.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/triton-softmax-forge-loop/graph_harness.py) | 89 |
| [examples/triton-softmax-forge-loop/softmax_kernel.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/triton-softmax-forge-loop/softmax_kernel.py) | 57 |
| [examples/triton2flydsl-mxfp8-grouped-gemm/driver.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/triton2flydsl-mxfp8-grouped-gemm/driver.py) | 386 |
| [examples/triton2flydsl-mxfp8-grouped-gemm/graph_harness.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/triton2flydsl-mxfp8-grouped-gemm/graph_harness.py) | 80 |
| [examples/triton2flydsl-mxfp8-grouped-gemm/mxfp8_grouped_gemm.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/triton2flydsl-mxfp8-grouped-gemm/mxfp8_grouped_gemm.py) | 179 |
| [examples/triton2flydsl-softmax-flydsl-rewrite/driver.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/triton2flydsl-softmax-flydsl-rewrite/driver.py) | 208 |
| [examples/triton2flydsl-softmax-flydsl-rewrite/graph_harness.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/triton2flydsl-softmax-flydsl-rewrite/graph_harness.py) | 89 |
| [examples/triton2flydsl-softmax-flydsl-rewrite/softmax.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/triton2flydsl-softmax-flydsl-rewrite/softmax.py) | 54 |
| [examples/triton_mixtral_dynamic_quant/driver.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/triton_mixtral_dynamic_quant/driver.py) | 161 |
| [examples/triton_mixtral_dynamic_quant/graph_harness.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/triton_mixtral_dynamic_quant/graph_harness.py) | 89 |
| [examples/triton_mixtral_dynamic_quant/quant_kernel.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/examples/triton_mixtral_dynamic_quant/quant_kernel.py) | 18 |
| [kernel_backends/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/__init__.py) | 4 |
| [kernel_backends/aiter/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/aiter/__init__.py) | 4 |
| [kernel_backends/aiter/prompts.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/aiter/prompts.py) | 129 |
| [kernel_backends/assembly/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/__init__.py) | 11 |
| [kernel_backends/assembly/__main__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/__main__.py) | 42 |
| [kernel_backends/assembly/capture.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/capture.py) | 201 |
| [kernel_backends/assembly/compiler.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/compiler.py) | 149 |
| [kernel_backends/assembly/flydsl.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/flydsl.py) | 116 |
| [kernel_backends/assembly/hip.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/hip.py) | 147 |
| [kernel_backends/assembly/hip_source.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/hip_source.py) | 128 |
| [kernel_backends/assembly/prepare.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/prepare.py) | 479 |
| [kernel_backends/assembly/prompts.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/prompts.py) | 49 |
| [kernel_backends/assembly/triton.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/assembly/triton.py) | 188 |
| [kernel_backends/ave/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/ave/__init__.py) | 4 |
| [kernel_backends/ave/prompts.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/ave/prompts.py) | 27 |
| [kernel_backends/base.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/base.py) | 74 |
| [kernel_backends/ck/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/ck/__init__.py) | 4 |
| [kernel_backends/ck/prompts.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/ck/prompts.py) | 90 |
| [kernel_backends/constants.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/constants.py) | 40 |
| [kernel_backends/flydsl/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/flydsl/__init__.py) | 4 |
| [kernel_backends/flydsl/prompts.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/flydsl/prompts.py) | 82 |
| [kernel_backends/fusion/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/fusion/__init__.py) | 4 |
| [kernel_backends/fusion/prompts.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/fusion/prompts.py) | 144 |
| [kernel_backends/gluon/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/gluon/__init__.py) | 4 |
| [kernel_backends/gluon/prompts.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/gluon/prompts.py) | 152 |
| [kernel_backends/hip/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/hip/__init__.py) | 4 |
| [kernel_backends/hip/prompts.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/hip/prompts.py) | 124 |
| [kernel_backends/hipblaslt/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/hipblaslt/__init__.py) | 4 |
| [kernel_backends/hipblaslt/prompts.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/hipblaslt/prompts.py) | 226 |
| [kernel_backends/prompt_utils.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/prompt_utils.py) | 70 |
| [kernel_backends/triton/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/triton/__init__.py) | 4 |
| [kernel_backends/triton/prompts.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/kernel_backends/triton/prompts.py) | 136 |
| [knowledge/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/__init__.py) | 19 |
| [knowledge/experience/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/experience/__init__.py) | 4 |
| [knowledge/experience/distillation.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/experience/distillation.py) | 69 |
| [knowledge/kb_store/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/kb_store/__init__.py) | 4 |
| [knowledge/kb_store/config.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/kb_store/config.py) | 20 |
| [knowledge/kb_store/errors.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/kb_store/errors.py) | 43 |
| [knowledge/kb_store/identity/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/kb_store/identity/__init__.py) | 4 |
| [knowledge/kb_store/identity/implementation.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/kb_store/identity/implementation.py) | 353 |
| [knowledge/kb_store/identity/kernel_names.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/kb_store/identity/kernel_names.py) | 44 |
| [knowledge/kb_store/identity/kernel_recipe.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/kb_store/identity/kernel_recipe.py) | 103 |
| [knowledge/kb_store/identity/normalization.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/kb_store/identity/normalization.py) | 35 |
| [knowledge/kb_store/identity/run.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/kb_store/identity/run.py) | 90 |
| [knowledge/kb_store/identity/source_resolution.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/kb_store/identity/source_resolution.py) | 170 |
| [knowledge/kb_store/identity/warmstart_rank.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/kb_store/identity/warmstart_rank.py) | 154 |
| [knowledge/kb_store/reader.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/kb_store/reader.py) | 295 |
| [knowledge/kb_store/recipe.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/kb_store/recipe.py) | 291 |
| [knowledge/kb_store/record_store.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/kb_store/record_store.py) | 841 |
| [knowledge/kb_store/run_summary.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/kb_store/run_summary.py) | 117 |
| [knowledge/kb_store/warmstart_policy.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/kb_store/warmstart_policy.py) | 69 |
| [knowledge/kb_store/writer.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/kb_store/writer.py) | 399 |
| [knowledge/local_wiki/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/local_wiki/__init__.py) | 8 |
| [knowledge/local_wiki/index.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/local_wiki/index.py) | 349 |
| [knowledge/local_wiki/resources/common_methodology/profiling/rocpc_profile.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/local_wiki/resources/common_methodology/profiling/rocpc_profile.py) | 353 |
| [knowledge/local_wiki/resources/languages/flydsl/API_docs/examples/01-vectorAdd.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/local_wiki/resources/languages/flydsl/API_docs/examples/01-vectorAdd.py) | 93 |
| [knowledge/local_wiki/resources/languages/flydsl/API_docs/examples/02-tiledCopy.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/local_wiki/resources/languages/flydsl/API_docs/examples/02-tiledCopy.py) | 68 |
| [knowledge/local_wiki/resources/languages/flydsl/API_docs/examples/03-tiledMma.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/local_wiki/resources/languages/flydsl/API_docs/examples/03-tiledMma.py) | 94 |
| [knowledge/local_wiki/resources/languages/flydsl/API_docs/examples/04-preshuffle_gemm.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/local_wiki/resources/languages/flydsl/API_docs/examples/04-preshuffle_gemm.py) | 210 |
| [knowledge/local_wiki/resources/languages/flydsl/skills/profile/kernel-trace-analysis/scripts/hotspot_analyzer.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/local_wiki/resources/languages/flydsl/skills/profile/kernel-trace-analysis/scripts/hotspot_analyzer.py) | 522 |
| [knowledge/local_wiki/resources/languages/flydsl/skills/profile/kernel-trace-analysis/scripts/pmc_l2_analyzer.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/local_wiki/resources/languages/flydsl/skills/profile/kernel-trace-analysis/scripts/pmc_l2_analyzer.py) | 86 |
| [knowledge/pr_knowledge/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/pr_knowledge/__init__.py) | 4 |
| [knowledge/pr_knowledge/agent_tools.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/pr_knowledge/agent_tools.py) | 10 |
| [knowledge/pr_knowledge/client.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/pr_knowledge/client.py) | 279 |
| [knowledge/pr_knowledge/context.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/pr_knowledge/context.py) | 285 |
| [knowledge/pr_knowledge/inclusion.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/pr_knowledge/inclusion.py) | 180 |
| [knowledge/pr_knowledge/mcp_server.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/pr_knowledge/mcp_server.py) | 315 |
| [knowledge/pr_knowledge/references.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/pr_knowledge/references.py) | 617 |
| [knowledge/pr_knowledge/search.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/knowledge/pr_knowledge/search.py) | 519 |
| [roofline_ceiling/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/roofline_ceiling/__init__.py) | 53 |
| [roofline_ceiling/analyst.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/roofline_ceiling/analyst.py) | 391 |
| [roofline_ceiling/attainment.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/roofline_ceiling/attainment.py) | 168 |
| [roofline_ceiling/contract.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/roofline_ceiling/contract.py) | 114 |
| [roofline_ceiling/device_profile.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/roofline_ceiling/device_profile.py) | 100 |
| [roofline_ceiling/estimate.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/roofline_ceiling/estimate.py) | 113 |
| [roofline_ceiling/evidence.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/roofline_ceiling/evidence.py) | 283 |
| [roofline_ceiling/report.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/roofline_ceiling/report.py) | 127 |
| [roofline_ceiling/standalone.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/roofline_ceiling/standalone.py) | 245 |
| [utils/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/utils/__init__.py) | 16 |
| [utils/aiter_cache.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/utils/aiter_cache.py) | 589 |
| [utils/device_queue.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/utils/device_queue.py) | 259 |
| [utils/editable_repo.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/utils/editable_repo.py) | 274 |
| [utils/file_lock.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/utils/file_lock.py) | 59 |
| [utils/git.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/utils/git.py) | 222 |
| [utils/gpu_arch.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/utils/gpu_arch.py) | 222 |
| [utils/import_root.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/utils/import_root.py) | 43 |
| [utils/mcp_stdio.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/utils/mcp_stdio.py) | 117 |
| [utils/new_path_allowlist.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/utils/new_path_allowlist.py) | 49 |
| [utils/process_group.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/utils/process_group.py) | 44 |
| [utils/process_reaping.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/utils/process_reaping.py) | 740 |
| [utils/protected_paths.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/utils/protected_paths.py) | 129 |
| [utils/session_kill.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/utils/session_kill.py) | 65 |
| [workflows/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/__init__.py) | 4 |
| [workflows/flydsl_rewrite/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/flydsl_rewrite/__init__.py) | 8 |
| [workflows/flydsl_rewrite/applyback.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/flydsl_rewrite/applyback.py) | 891 |
| [workflows/flydsl_rewrite/attempt.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/flydsl_rewrite/attempt.py) | 68 |
| [workflows/flydsl_rewrite/budget.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/flydsl_rewrite/budget.py) | 87 |
| [workflows/flydsl_rewrite/driver_contract.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/flydsl_rewrite/driver_contract.py) | 444 |
| [workflows/flydsl_rewrite/flydsl_rewrite_driver_preparation.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/flydsl_rewrite/flydsl_rewrite_driver_preparation.py) | 728 |
| [workflows/flydsl_rewrite/identity.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/flydsl_rewrite/identity.py) | 64 |
| [workflows/flydsl_rewrite/ingest.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/flydsl_rewrite/ingest.py) | 178 |
| [workflows/flydsl_rewrite/kb.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/flydsl_rewrite/kb.py) | 469 |
| [workflows/flydsl_rewrite/measurement.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/flydsl_rewrite/measurement.py) | 23 |
| [workflows/flydsl_rewrite/optimize.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/flydsl_rewrite/optimize.py) | 586 |
| [workflows/flydsl_rewrite/port_loop.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/flydsl_rewrite/port_loop.py) | 291 |
| [workflows/flydsl_rewrite/prompts.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/flydsl_rewrite/prompts.py) | 85 |
| [workflows/flydsl_rewrite/protocol.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/flydsl_rewrite/protocol.py) | 288 |
| [workflows/flydsl_rewrite/report.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/flydsl_rewrite/report.py) | 175 |
| [workflows/flydsl_rewrite/request.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/flydsl_rewrite/request.py) | 63 |
| [workflows/flydsl_rewrite/runner.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/flydsl_rewrite/runner.py) | 640 |
| [workflows/flydsl_rewrite/seed.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/flydsl_rewrite/seed.py) | 50 |
| [workflows/flydsl_rewrite/spec.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/flydsl_rewrite/spec.py) | 71 |
| [workflows/forge_fusion/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/__init__.py) | 10 |
| [workflows/forge_fusion/agent_selection.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/agent_selection.py) | 121 |
| [workflows/forge_fusion/anchor.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/anchor.py) | 405 |
| [workflows/forge_fusion/author.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/author.py) | 623 |
| [workflows/forge_fusion/author_guard.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/author_guard.py) | 620 |
| [workflows/forge_fusion/author_hooks.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/author_hooks.py) | 60 |
| [workflows/forge_fusion/calibration.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/calibration.py) | 94 |
| [workflows/forge_fusion/campaign.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/campaign.py) | 622 |
| [workflows/forge_fusion/compile_pass_claim.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/compile_pass_claim.py) | 220 |
| [workflows/forge_fusion/diagnose.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/diagnose.py) | 334 |
| [workflows/forge_fusion/discover.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/discover.py) | 753 |
| [workflows/forge_fusion/discovery_prompt.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/discovery_prompt.py) | 429 |
| [workflows/forge_fusion/discovery_response.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/discovery_response.py) | 375 |
| [workflows/forge_fusion/discovery_stage.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/discovery_stage.py) | 250 |
| [workflows/forge_fusion/driver_shim.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/driver_shim.py) | 217 |
| [workflows/forge_fusion/emit.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/emit.py) | 329 |
| [workflows/forge_fusion/errors.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/errors.py) | 17 |
| [workflows/forge_fusion/harness_authoring.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/harness_authoring.py) | 272 |
| [workflows/forge_fusion/harness_contract.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/harness_contract.py) | 179 |
| [workflows/forge_fusion/harness_noise.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/harness_noise.py) | 86 |
| [workflows/forge_fusion/llm_failure.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/llm_failure.py) | 174 |
| [workflows/forge_fusion/locate.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/locate.py) | 637 |
| [workflows/forge_fusion/loop.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/loop.py) | 424 |
| [workflows/forge_fusion/models.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/models.py) | 243 |
| [workflows/forge_fusion/patterns.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/patterns.py) | 204 |
| [workflows/forge_fusion/pipeline.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/pipeline.py) | 1170 |
| [workflows/forge_fusion/report.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/report.py) | 113 |
| [workflows/forge_fusion/request.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/request.py) | 98 |
| [workflows/forge_fusion/serving_gate.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/serving_gate.py) | 214 |
| [workflows/forge_fusion/serving_smoke.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/serving_smoke.py) | 755 |
| [workflows/forge_fusion/shadow_repo.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/shadow_repo.py) | 247 |
| [workflows/forge_fusion/shapes.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/shapes.py) | 177 |
| [workflows/forge_fusion/source_snapshot.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/source_snapshot.py) | 200 |
| [workflows/forge_fusion/validate.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/validate.py) | 731 |
| [workflows/forge_fusion/vllm_passes.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_fusion/vllm_passes.py) | 315 |
| [workflows/forge_loop/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/__init__.py) | 4 |
| [workflows/forge_loop/api.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/api.py) | 107 |
| [workflows/forge_loop/bootstrap/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/bootstrap/__init__.py) | 4 |
| [workflows/forge_loop/bootstrap/errors.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/bootstrap/errors.py) | 39 |
| [workflows/forge_loop/bootstrap/lanes.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/bootstrap/lanes.py) | 241 |
| [workflows/forge_loop/bootstrap/pr_references.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/bootstrap/pr_references.py) | 174 |
| [workflows/forge_loop/bootstrap/preparation.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/bootstrap/preparation.py) | 241 |
| [workflows/forge_loop/bootstrap/publication.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/bootstrap/publication.py) | 105 |
| [workflows/forge_loop/bootstrap/relay.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/bootstrap/relay.py) | 475 |
| [workflows/forge_loop/bootstrap/reporter.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/bootstrap/reporter.py) | 330 |
| [workflows/forge_loop/bootstrap/request.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/bootstrap/request.py) | 155 |
| [workflows/forge_loop/bootstrap/run.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/bootstrap/run.py) | 866 |
| [workflows/forge_loop/bootstrap/run_context.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/bootstrap/run_context.py) | 87 |
| [workflows/forge_loop/bootstrap/session_budget.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/bootstrap/session_budget.py) | 32 |
| [workflows/forge_loop/bootstrap/warm_start.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/bootstrap/warm_start.py) | 168 |
| [workflows/forge_loop/campaign/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/campaign/__init__.py) | 4 |
| [workflows/forge_loop/campaign/archive.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/campaign/archive.py) | 668 |
| [workflows/forge_loop/campaign/campaign_config.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/campaign/campaign_config.py) | 612 |
| [workflows/forge_loop/campaign/campaign_setup.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/campaign/campaign_setup.py) | 108 |
| [workflows/forge_loop/campaign/decision_labels.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/campaign/decision_labels.py) | 32 |
| [workflows/forge_loop/campaign/experiment.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/campaign/experiment.py) | 235 |
| [workflows/forge_loop/campaign/experiments_layout.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/campaign/experiments_layout.py) | 106 |
| [workflows/forge_loop/campaign/loop_log.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/campaign/loop_log.py) | 47 |
| [workflows/forge_loop/campaign/path_ownership.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/campaign/path_ownership.py) | 64 |
| [workflows/forge_loop/campaign/recovery.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/campaign/recovery.py) | 297 |
| [workflows/forge_loop/campaign/reporting.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/campaign/reporting.py) | 539 |
| [workflows/forge_loop/campaign/run_state.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/campaign/run_state.py) | 633 |
| [workflows/forge_loop/campaign/schema.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/campaign/schema.py) | 129 |
| [workflows/forge_loop/campaign/workspace_files.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/campaign/workspace_files.py) | 51 |
| [workflows/forge_loop/export/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/export/__init__.py) | 4 |
| [workflows/forge_loop/export/archive.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/export/archive.py) | 135 |
| [workflows/forge_loop/export/document.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/export/document.py) | 38 |
| [workflows/forge_loop/export/files.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/export/files.py) | 63 |
| [workflows/forge_loop/export/forge_loop.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/export/forge_loop.py) | 245 |
| [workflows/forge_loop/export/units.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/export/units.py) | 40 |
| [workflows/forge_loop/gate/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/gate/__init__.py) | 4 |
| [workflows/forge_loop/gate/gate_settings.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/gate/gate_settings.py) | 65 |
| [workflows/forge_loop/gate/gate_tag.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/gate/gate_tag.py) | 32 |
| [workflows/forge_loop/gate/insession_gate.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/gate/insession_gate.py) | 974 |
| [workflows/forge_loop/gate/insession_scope.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/gate/insession_scope.py) | 546 |
| [workflows/forge_loop/iteration/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/__init__.py) | 26 |
| [workflows/forge_loop/iteration/analysis_runtime.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/analysis_runtime.py) | 238 |
| [workflows/forge_loop/iteration/attempt_verdict.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/attempt_verdict.py) | 354 |
| [workflows/forge_loop/iteration/best_publication.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/best_publication.py) | 230 |
| [workflows/forge_loop/iteration/campaign_report.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/campaign_report.py) | 313 |
| [workflows/forge_loop/iteration/campaign_runtime.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/campaign_runtime.py) | 449 |
| [workflows/forge_loop/iteration/case_coverage.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/case_coverage.py) | 277 |
| [workflows/forge_loop/iteration/case_gains.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/case_gains.py) | 45 |
| [workflows/forge_loop/iteration/ceiling_runtime.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/ceiling_runtime.py) | 277 |
| [workflows/forge_loop/iteration/device_hazard.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/device_hazard.py) | 152 |
| [workflows/forge_loop/iteration/fanout.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/fanout.py) | 331 |
| [workflows/forge_loop/iteration/handoffs.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/handoffs.py) | 150 |
| [workflows/forge_loop/iteration/iteration_phases.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/iteration_phases.py) | 478 |
| [workflows/forge_loop/iteration/iteration_types.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/iteration_types.py) | 352 |
| [workflows/forge_loop/iteration/keep_checkpoint.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/keep_checkpoint.py) | 437 |
| [workflows/forge_loop/iteration/lane_runtime.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/lane_runtime.py) | 351 |
| [workflows/forge_loop/iteration/locked_run.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/locked_run.py) | 203 |
| [workflows/forge_loop/iteration/outcome_runtime.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/outcome_runtime.py) | 717 |
| [workflows/forge_loop/iteration/relay_runtime.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/relay_runtime.py) | 253 |
| [workflows/forge_loop/iteration/resume_recovery.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/resume_recovery.py) | 382 |
| [workflows/forge_loop/iteration/round_admission.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/round_admission.py) | 174 |
| [workflows/forge_loop/iteration/runner.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/runner.py) | 195 |
| [workflows/forge_loop/iteration/scoring_runtime.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/scoring_runtime.py) | 573 |
| [workflows/forge_loop/iteration/supervisor_review.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/supervisor_review.py) | 110 |
| [workflows/forge_loop/iteration/workspace_git.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/iteration/workspace_git.py) | 450 |
| [workflows/forge_loop/memory/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/memory/__init__.py) | 4 |
| [workflows/forge_loop/memory/experience.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/memory/experience.py) | 197 |
| [workflows/forge_loop/memory/insights.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/memory/insights.py) | 125 |
| [workflows/forge_loop/memory/kb_warmstart.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/memory/kb_warmstart.py) | 785 |
| [workflows/forge_loop/memory/knowledge_integration.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/memory/knowledge_integration.py) | 666 |
| [workflows/forge_loop/memory/lessons.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/memory/lessons.py) | 1070 |
| [workflows/forge_loop/memory/measured_negatives.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/memory/measured_negatives.py) | 86 |
| [workflows/forge_loop/policy/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/policy/__init__.py) | 4 |
| [workflows/forge_loop/policy/analysis_refresh_policy.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/policy/analysis_refresh_policy.py) | 94 |
| [workflows/forge_loop/policy/round_budget.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/policy/round_budget.py) | 43 |
| [workflows/forge_loop/preparation/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/preparation/__init__.py) | 4 |
| [workflows/forge_loop/preparation/dist_harness.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/preparation/dist_harness.py) | 372 |
| [workflows/forge_loop/preparation/external_artifacts.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/preparation/external_artifacts.py) | 480 |
| [workflows/forge_loop/preparation/loaded_sources.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/preparation/loaded_sources.py) | 41 |
| [workflows/forge_loop/preparation/task_preflight.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/preparation/task_preflight.py) | 814 |
| [workflows/forge_loop/preparation/task_preparer.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/preparation/task_preparer.py) | 1159 |
| [workflows/forge_loop/preparation/task_preparer_audit.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/preparation/task_preparer_audit.py) | 74 |
| [workflows/forge_loop/preparation/task_preparer_prompts.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/preparation/task_preparer_prompts.py) | 588 |
| [workflows/forge_loop/preparation/task_scaffold.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/preparation/task_scaffold.py) | 314 |
| [workflows/forge_loop/roles/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/roles/__init__.py) | 4 |
| [workflows/forge_loop/roles/agent.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/roles/agent.py) | 1100 |
| [workflows/forge_loop/roles/agent_extras.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/roles/agent_extras.py) | 29 |
| [workflows/forge_loop/roles/analysis.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/roles/analysis.py) | 988 |
| [workflows/forge_loop/roles/analysis_bundle.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/roles/analysis_bundle.py) | 604 |
| [workflows/forge_loop/roles/analysis_catalog.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/roles/analysis_catalog.py) | 242 |
| [workflows/forge_loop/roles/analysis_evidence.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/roles/analysis_evidence.py) | 656 |
| [workflows/forge_loop/roles/analysis_prompts.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/roles/analysis_prompts.py) | 257 |
| [workflows/forge_loop/roles/analysis_protection.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/roles/analysis_protection.py) | 162 |
| [workflows/forge_loop/roles/analysis_session.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/roles/analysis_session.py) | 221 |
| [workflows/forge_loop/roles/contracts.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/roles/contracts.py) | 358 |
| [workflows/forge_loop/roles/implementer_method.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/roles/implementer_method.py) | 194 |
| [workflows/forge_loop/roles/prompt_view.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/roles/prompt_view.py) | 187 |
| [workflows/forge_loop/roles/supervisor.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/roles/supervisor.py) | 335 |
| [workflows/forge_loop/search/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/search/__init__.py) | 4 |
| [workflows/forge_loop/search/agent_relay.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/search/agent_relay.py) | 531 |
| [workflows/forge_loop/search/search_actors.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/search/search_actors.py) | 72 |
| [workflows/forge_loop/search/search_policy.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/search/search_policy.py) | 111 |
| [workflows/forge_loop/search/supervisor.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/forge_loop/search/supervisor.py) | 42 |
| [workflows/gemm_tune/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/__init__.py) | 34 |
| [workflows/gemm_tune/aiter_graph_retime.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/aiter_graph_retime.py) | 283 |
| [workflows/gemm_tune/aiter_preflight.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/aiter_preflight.py) | 98 |
| [workflows/gemm_tune/aiter_script_map.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/aiter_script_map.py) | 64 |
| [workflows/gemm_tune/aiter_splitk_validate.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/aiter_splitk_validate.py) | 218 |
| [workflows/gemm_tune/artifact_manifest.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/artifact_manifest.py) | 143 |
| [workflows/gemm_tune/candidates.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/candidates.py) | 94 |
| [workflows/gemm_tune/dense_shapes.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/dense_shapes.py) | 179 |
| [workflows/gemm_tune/evidence.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/evidence.py) | 762 |
| [workflows/gemm_tune/model_analyzer.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/model_analyzer.py) | 271 |
| [workflows/gemm_tune/pipeline.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/pipeline.py) | 841 |
| [workflows/gemm_tune/profiler_env.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/profiler_env.py) | 52 |
| [workflows/gemm_tune/report.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/report.py) | 159 |
| [workflows/gemm_tune/router.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/router.py) | 667 |
| [workflows/gemm_tune/script_discovery.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/script_discovery.py) | 84 |
| [workflows/gemm_tune/script_probe.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/script_probe.py) | 232 |
| [workflows/gemm_tune/shape_manifest.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/shape_manifest.py) | 124 |
| [workflows/gemm_tune/shapes.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/shapes.py) | 44 |
| [workflows/gemm_tune/tier3/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tier3/__init__.py) | 36 |
| [workflows/gemm_tune/tier3/contract.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tier3/contract.py) | 153 |
| [workflows/gemm_tune/tier3/coverage.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tier3/coverage.py) | 168 |
| [workflows/gemm_tune/tier3/dispatch.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tier3/dispatch.py) | 1056 |
| [workflows/gemm_tune/tier3/gate.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tier3/gate.py) | 97 |
| [workflows/gemm_tune/tier3/generate.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tier3/generate.py) | 228 |
| [workflows/gemm_tune/tier3/ledger.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tier3/ledger.py) | 137 |
| [workflows/gemm_tune/tier3/mandate.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tier3/mandate.py) | 256 |
| [workflows/gemm_tune/tier3/referee.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tier3/referee.py) | 178 |
| [workflows/gemm_tune/tier3/runner.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tier3/runner.py) | 237 |
| [workflows/gemm_tune/tier3/sandbox.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tier3/sandbox.py) | 161 |
| [workflows/gemm_tune/tune_robustness.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tune_robustness.py) | 396 |
| [workflows/gemm_tune/tuners/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tuners/__init__.py) | 4 |
| [workflows/gemm_tune/tuners/_aiter_dense_common.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tuners/_aiter_dense_common.py) | 798 |
| [workflows/gemm_tune/tuners/_aiter_dense_inputs.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tuners/_aiter_dense_inputs.py) | 462 |
| [workflows/gemm_tune/tuners/_chunks.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tuners/_chunks.py) | 209 |
| [workflows/gemm_tune/tuners/_decode_groups.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tuners/_decode_groups.py) | 60 |
| [workflows/gemm_tune/tuners/_dense_args.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tuners/_dense_args.py) | 30 |
| [workflows/gemm_tune/tuners/_dense_chunks.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tuners/_dense_chunks.py) | 119 |
| [workflows/gemm_tune/tuners/_graph_retime.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tuners/_graph_retime.py) | 229 |
| [workflows/gemm_tune/tuners/_row_accuracy.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tuners/_row_accuracy.py) | 214 |
| [workflows/gemm_tune/tuners/_serve_safe.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tuners/_serve_safe.py) | 134 |
| [workflows/gemm_tune/tuners/_timings.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tuners/_timings.py) | 47 |
| [workflows/gemm_tune/tuners/a4w4_blockscale.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tuners/a4w4_blockscale.py) | 31 |
| [workflows/gemm_tune/tuners/a8w8.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tuners/a8w8.py) | 31 |
| [workflows/gemm_tune/tuners/a8w8_blockscale.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tuners/a8w8_blockscale.py) | 37 |
| [workflows/gemm_tune/tuners/a8w8_blockscale_bpreshuffle.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tuners/a8w8_blockscale_bpreshuffle.py) | 41 |
| [workflows/gemm_tune/tuners/a8w8_bpreshuffle.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tuners/a8w8_bpreshuffle.py) | 31 |
| [workflows/gemm_tune/tuners/base.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tuners/base.py) | 224 |
| [workflows/gemm_tune/tuners/fmoe_ck.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tuners/fmoe_ck.py) | 352 |
| [workflows/gemm_tune/tuners/sglang_dense_bf16.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tuners/sglang_dense_bf16.py) | 627 |
| [workflows/gemm_tune/tuners/vllm_dense_tunableop.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tuners/vllm_dense_tunableop.py) | 456 |
| [workflows/gemm_tune/tuners/vllm_moe_triton.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/tuners/vllm_moe_triton.py) | 596 |
| [workflows/gemm_tune/utils.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/gemm_tune/utils.py) | 287 |
| [workflows/rewrite_controller/__init__.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/rewrite_controller/__init__.py) | 126 |
| [workflows/rewrite_controller/_collective_names.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/rewrite_controller/_collective_names.py) | 123 |
| [workflows/rewrite_controller/contracts.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/rewrite_controller/contracts.py) | 186 |
| [workflows/rewrite_controller/controller.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/rewrite_controller/controller.py) | 427 |
| [workflows/rewrite_controller/dispatcher.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/rewrite_controller/dispatcher.py) | 309 |
| [workflows/rewrite_controller/forge_runner.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/rewrite_controller/forge_runner.py) | 266 |
| [workflows/rewrite_controller/handoff.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/rewrite_controller/handoff.py) | 71 |
| [workflows/rewrite_controller/opportunity_agent.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/rewrite_controller/opportunity_agent.py) | 768 |
| [workflows/rewrite_controller/paths.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/rewrite_controller/paths.py) | 181 |
| [workflows/rewrite_controller/publisher.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/rewrite_controller/publisher.py) | 241 |
| [workflows/rewrite_controller/recovery.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/rewrite_controller/recovery.py) | 301 |
| [workflows/rewrite_controller/scheduler.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/rewrite_controller/scheduler.py) | 192 |
| [workflows/rewrite_controller/served_package.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/rewrite_controller/served_package.py) | 49 |
| [workflows/rewrite_controller/state.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/rewrite_controller/state.py) | 150 |
| [workflows/rewrite_controller/task.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/rewrite_controller/task.py) | 329 |
| [workflows/rewrite_controller/task_publisher.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/rewrite_controller/task_publisher.py) | 379 |
| [workflows/rewrite_controller/worktree.py](https://github.com/AMD-AGI/Hyperloom/blob/40b68c4b6f5becd51919855d9e9b283fa07f4602/src/kernelforge/workflows/rewrite_controller/worktree.py) | 699 |
