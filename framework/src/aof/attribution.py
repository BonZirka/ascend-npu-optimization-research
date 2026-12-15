"""Per-edit attribution: reconstruct the compiled states behind a lineage."""

from typing import TypedDict


class Prefix(TypedDict):
    label: str
    index: int
    state: str
    advance_from: int | None


def lineage_prefixes(chain: dict, entries: list[dict]) -> list[Prefix]:
    """Compile-state sequence for each prefix of an agent lineage.

    The stock row uses the chain's step-000 oracle state with
    ``advance_from = 0``. Each accepted ledger entry (in boundary order)
    becomes a row whose state is the accepted candidate text and whose
    ``advance_from`` is the entry's step — ``None`` when that step is the
    hivmc-entry boundary (``len(chain["steps"]) - 1``), since nothing
    remains to advance into. Rejected entries are skipped.
    """
    boundary = len(chain["steps"]) - 1
    prefixes: list[Prefix] = [Prefix(
        label="stock", index=0, state=chain["steps"][0]["oracle_state"],
        advance_from=0,
    )]
    for entry in entries:
        if not entry.get("accepted"):
            continue
        step = entry["step"]
        prefixes.append(Prefix(
            label=f"e{len(prefixes)}", index=len(prefixes),
            state=entry["mlir"],
            advance_from=None if step == boundary else step,
        ))
    return prefixes
