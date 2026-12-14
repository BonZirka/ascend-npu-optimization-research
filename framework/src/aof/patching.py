"""Unified-diff applier for LLM-generated patches.

    apply_unified_diff(base_text, patch_text) applies a unified diff to a
    state file and returns (result, None) on success or (None, message) on
    any failure.  The message is user-facing (fed back to the editing agent
    verbatim), so every refusal names the hunk and, where matching failed,
    the base line responsible.

The applier is deliberately strict: every hunk must be a well-formed
unified-diff hunk (``@@ -a[,n] +b[,m] @@`` followed by `` ``/``-``/``+``
body lines counted by the header); ``diff``/``index``/``---``/``+++`` file
headers are skipped.  `` `` and ``-`` lines must match the base — context
drift is recovered by searching the whole remaining base for the hunk's old
block (first match wins) — and any other mismatch is an explicit refusal.
Patches that do not end with a newline and ``\\ No newline at end of file``
markers are refused (state files always end with a newline), as is any patch
that would leave the file empty or whitespace-only.
"""
import re

_HUNK_HEADER = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")

_HEADER_PREFIXES = ("diff ", "index ", "--- ", "+++")


class _Hunk:
    __slots__ = ("number", "old_start", "old_count", "new_start", "new_count", "body")

    def __init__(self, number, old_start, old_count, new_start, new_count, body):
        self.number = number
        self.old_start = old_start
        self.old_count = old_count
        self.new_start = new_start
        self.new_count = new_count
        self.body = body  # list of (tag, text) with tag in {" ", "-", "+"}


def _parse_patch(patch_text):
    """Split a patch into hunks: (hunks, None) or (None, refusal message)."""
    lines = patch_text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    hunks = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("@@"):
            match = _HUNK_HEADER.match(line)
            if match is None:
                return None, ("hunk %d: malformed hunk header: %r"
                              % (len(hunks) + 1, line))
            old_start = int(match.group(1))
            old_count = int(match.group(2)) if match.group(2) is not None else 1
            new_start = int(match.group(3))
            new_count = int(match.group(4)) if match.group(4) is not None else 1
            if (old_count < 0 or new_count < 0
                    or (old_count > 0 and old_start < 1) or new_start < 0):
                return None, ("hunk %d: invalid hunk header counts: %r"
                              % (len(hunks) + 1, line))
            number = len(hunks) + 1
            body = []
            old_left, new_left = old_count, new_count
            i += 1
            while old_left > 0 or new_left > 0:
                if i >= len(lines):
                    return None, ("hunk %d: truncated hunk body (header promises "
                                  "%d old and %d new lines)"
                                  % (number, old_count, new_count))
                body_line = lines[i]
                if body_line.startswith("\\"):
                    return None, ("hunk %d: %r is not supported — state files "
                                  "always end with a newline"
                                  % (number, body_line))
                if body_line.startswith(" "):
                    old_left -= 1
                    new_left -= 1
                    body.append((" ", body_line[1:]))
                elif body_line.startswith("-"):
                    old_left -= 1
                    body.append(("-", body_line[1:]))
                elif body_line.startswith("+"):
                    new_left -= 1
                    body.append(("+", body_line[1:]))
                else:
                    return None, ("hunk %d: malformed hunk body line (expected "
                                  "a ' ', '-' or '+' prefix): %r"
                                  % (number, body_line))
                if old_left < 0 or new_left < 0:
                    return None, ("hunk %d: hunk body has more lines than the "
                                  "header claims" % number)
                i += 1
            if i < len(lines) and lines[i].startswith("\\"):
                return None, ("hunk %d: %r is not supported — state files always "
                              "end with a newline" % (number, lines[i]))
            hunks.append(_Hunk(number, old_start, old_count,
                               new_start, new_count, body))
        elif line.startswith(_HEADER_PREFIXES):
            i += 1
        else:
            return None, "unexpected line outside any hunk: %r" % line
    if not hunks:
        return None, "patch contains no hunks"
    return hunks, None


def _old_block(hunk):
    """The ' ' and '-' texts of a hunk, in order: what must match the base."""
    return [text for tag, text in hunk.body if tag != "+"]


def _new_block(hunk):
    """The ' ' and '+' texts of a hunk, in order: what replaces them."""
    return [text for tag, text in hunk.body if tag != "-"]


def _first_mismatch(base_lines, pos, block):
    """Index of the first line where block fails to match base_lines at pos."""
    for j, text in enumerate(block):
        if base_lines[pos + j] != text:
            return j
    return None


def apply_unified_diff(base_text: str, patch_text: str) -> tuple[str, None] | tuple[None, str]:
    """Apply a unified diff to base_text.

    Returns (result_text, None) on success, or (None, message) where the
    message is user-facing (fed back to the agent verbatim) and names the
    hunk and the base line where matching failed.
    """
    if patch_text and not patch_text.endswith("\n"):
        return None, ("patch does not end with a newline — the patch looks "
                      "truncated; state files always end with a newline")
    hunks, message = _parse_patch(patch_text)
    if hunks is None:
        return None, message

    had_trailing_newline = base_text.endswith("\n")
    base_lines = base_text.split("\n")
    if had_trailing_newline:
        base_lines.pop()
    if base_lines == [""] and not had_trailing_newline:
        base_lines = []

    result = []
    cursor = 0  # 0-based index into base_lines; everything before is emitted
    for hunk in hunks:
        old_block = _old_block(hunk)
        new_block = _new_block(hunk)
        if hunk.old_count > 0:
            pos, reason = _locate_hunk(hunk, base_lines, cursor, old_block)
            if pos is None:
                return None, ("hunk %d: %s; no matching context was found in "
                              "the remaining base" % (hunk.number, reason))
        else:
            # Pure insertion: the hunk goes right after old line old_start.
            pos = hunk.old_start
            if not cursor <= pos <= len(base_lines):
                return None, ("hunk %d: insertion point (after base line %d) is "
                              "outside the remaining base (at base line %d of %d)"
                              % (hunk.number, hunk.old_start, cursor + 1,
                                 len(base_lines)))
        result.extend(base_lines[cursor:pos])
        result.extend(new_block)
        cursor = pos + len(old_block)

    result.extend(base_lines[cursor:])
    result_text = "\n".join(result)
    if result and had_trailing_newline:
        result_text += "\n"
    if not result_text.strip():
        return None, ("refusing to apply: the patch would leave the file empty "
                      "(or containing only whitespace)")
    return result_text, None


def _locate_hunk(hunk, base_lines, cursor, old_block):
    """Find where a hunk's old block matches the base.

    Tries the claimed old-start first; on mismatch, searches the whole
    remaining base for the old block (first match wins).  Returns
    (pos, None) on success or (None, reason) describing the claimed-position
    failure.
    """
    claimed = hunk.old_start - 1
    if claimed < cursor:
        reason = ("claimed base line %d precedes content already applied "
                  "(now at base line %d)" % (hunk.old_start, cursor + 1))
    elif claimed + len(old_block) > len(base_lines):
        reason = ("claimed base line %d is beyond the end of the base (%d lines)"
                  % (hunk.old_start, len(base_lines)))
    else:
        j = _first_mismatch(base_lines, claimed, old_block)
        if j is None:
            return claimed, None
        reason = ("context mismatch at base line %d: expected %r but base has %r"
                  % (claimed + j + 1, old_block[j], base_lines[claimed + j]))
    limit = len(base_lines) - len(old_block)
    for candidate in range(cursor, limit + 1):
        if _first_mismatch(base_lines, candidate, old_block) is None:
            return candidate, None
    return None, reason
