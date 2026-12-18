"""Change values inside a YAML text and keep everything else as it was written: comments, key order,
blank lines, quoting. PyYAML only (no ruamel.yaml in the venv): the text is parsed into nodes that know
where they start and end, and only the spans that change are rewritten.

    new_text = merge(text, {"scenes": {3: {"sheet_t": 1.0, "visual": {"params": {"mode": "fly", "old": None}}}}})

A dict in the patch is merged into the mapping (or, by integer index, into the list) it meets; any other
value replaces what is there; None removes the key. A key that is new is added after the last key of its
mapping. The result is parsed again and compared with the same merge done on plain data: a difference
raises PatchError and nothing is returned, so a file is never written half right.
"""
from __future__ import annotations

import copy

import yaml


class PatchError(ValueError):
    pass


def merged(data, patch):
    """The merge on plain data: what `merge` must produce."""
    if isinstance(patch, dict) and isinstance(data, list) and all(isinstance(k, int) for k in patch):
        out = list(data)
        for k, v in patch.items():
            if not 0 <= k < len(out):
                raise PatchError(f"no item {k} in a list of {len(out)}")
            out[k] = merged(out[k], v)
        return out
    if isinstance(patch, dict) and isinstance(data, dict):
        out = dict(data)
        for k, v in patch.items():
            if v is None:
                out.pop(k, None)
            else:
                out[k] = merged(out[k], v) if k in out and isinstance(v, dict) else _clean(v)
        return out
    return _clean(patch)


def _clean(v):
    """A value as it is written: a null inside a new mapping means «no such key» there too."""
    if isinstance(v, dict):
        return {k: _clean(x) for k, x in v.items() if x is not None}
    if isinstance(v, list):
        return [_clean(x) for x in v]
    return copy.deepcopy(v)


def _flow(value) -> str:
    """A value on one line: `{a: 1, b: [x, y]}`, `"text"`, `1.5`."""
    out = yaml.safe_dump(value, default_flow_style=True, allow_unicode=True, width=10 ** 6, sort_keys=False).strip()
    return out[:-3].strip() if out.endswith("...") else out


def _real_end(node) -> int:
    """Where the text of a node really ends: a block collection's own end mark is the next token (after the
    comments and blank lines that follow it), so its end is the end of its last value."""
    if isinstance(node, yaml.ScalarNode) or node.flow_style:
        return node.end_mark.index
    if isinstance(node, yaml.MappingNode) and node.value:
        return _real_end(node.value[-1][1])
    if isinstance(node, yaml.SequenceNode) and node.value:
        return _real_end(node.value[-1])
    return node.end_mark.index


def _entry(key, value, indent: int, nl: str) -> str:
    """`key: value` as it is added or rewritten: one line, the value in flow style."""
    return f"{_flow(key)}: {_flow(value)}"


def _line_end(text: str, pos: int) -> int:
    """Index just after the line break of the line `pos` is on (or the end of the text)."""
    i = text.find("\n", pos)
    return len(text) if i < 0 else i + 1


def _edits(text: str, node, patch, nl: str, path: str, loader) -> list[tuple[int, int, str]]:
    """[(start, end, replacement)] that apply `patch` to `node`."""
    if isinstance(node, yaml.SequenceNode) and isinstance(patch, dict) and all(isinstance(k, int) for k in patch):
        out = []
        for k, v in patch.items():
            if not 0 <= k < len(node.value):
                raise PatchError(f"{path}: no item {k} in a list of {len(node.value)}")
            out += _edits(text, node.value[k], v, nl, f"{path}[{k}]", loader)
        return out
    if not (isinstance(node, yaml.MappingNode) and isinstance(patch, dict)):
        return [(node.start_mark.index, _real_end(node), _flow(_clean(patch)))]
    if node.flow_style:                              # {a: 1, b: 2} on a line: written again as a whole
        return [(node.start_mark.index, node.end_mark.index, _flow(merged(loader.construct_object(node, deep=True), patch)))]
    keys = {loader.construct_object(k, deep=True): (k, v) for k, v in node.value}
    out, new = [], []
    for key, val in patch.items():
        if key not in keys:
            if val is not None:
                new.append((key, _clean(val)))
            continue
        knode, vnode = keys[key]
        if val is None:                              # remove the key with its lines
            start = text.rfind("\n", 0, knode.start_mark.index) + 1
            if text[start:knode.start_mark.index].strip():       # `- key: value`: the key shares its line with the dash
                if len(node.value) == 1:
                    raise PatchError(f"{path}.{key}: cannot remove the only key of a list item")
                nxt = node.value[[k for k, _ in node.value].index(knode) + 1][0]
                out.append((knode.start_mark.index, nxt.start_mark.index, ""))
            else:
                out.append((start, _line_end(text, _real_end(vnode)), ""))
        elif isinstance(val, dict) and isinstance(vnode, (yaml.MappingNode, yaml.SequenceNode)):
            out += _edits(text, vnode, val, nl, f"{path}.{key}", loader)
        elif isinstance(vnode, yaml.ScalarNode) or vnode.flow_style:
            out.append((vnode.start_mark.index, vnode.end_mark.index, _flow(_clean(val))))
        else:                                        # a block collection replaced by a plain value: `key: value` on one line
            out.append((knode.start_mark.index, _real_end(vnode), _entry(key, _clean(val), 0, nl)))
    if new:
        indent = " " * node.value[0][0].start_mark.column if node.value else ""
        at = _line_end(text, _real_end(node.value[-1][1])) if node.value else node.end_mark.index
        lead = "" if at == 0 or text[at - 1] == "\n" else nl      # the file ends without a line break
        out.append((at, at, lead + "".join(f"{indent}{_entry(k, v, len(indent), nl)}{nl}" for k, v in new)))
    return out


def merge(text: str, patch: dict) -> str:
    """`text` with `patch` merged in; comments and layout of everything untouched stay. Raises PatchError."""
    nl = "\r\n" if "\r\n" in text else "\n"
    before = yaml.safe_load(text)
    loader = yaml.SafeLoader(text)
    try:
        root = loader.get_single_node()
        if root is None:
            raise PatchError("empty YAML")
        edits = _edits(text, root, patch, nl, "", loader)
    finally:
        loader.dispose()
    # new keys of a nested mapping and of its parent land on the same spot: the deeper ones go first
    added: dict[int, list[str]] = {}
    for start, end, new in edits:
        if start == end:
            added.setdefault(start, []).append(new)
    edits = [e for e in edits if e[0] != e[1]]
    edits += [(at, at, "".join(sorted(parts, key=lambda x: len(x) - len(x.lstrip(" \r\n")), reverse=True))) for at, parts in added.items()]
    out, last = text, len(text) + 1
    for start, end, new in sorted(edits, key=lambda e: (e[0], e[1]), reverse=True):
        if end > last:
            raise PatchError("two changes touch the same text")
        if text[start:end].endswith("\n") and not new.endswith("\n") and start != end and new:
            new += nl                                # a block scalar ends with its line break: keep the line
        out, last = out[:start] + new + out[end:], start
    want = merged(before, patch)
    try:
        got = yaml.safe_load(out)
    except yaml.YAMLError as e:
        raise PatchError(f"the patched text is not valid YAML: {e}") from e
    if got != want:
        raise PatchError("the patched text does not hold what the patch asked for (a layout this editor cannot change safely)")
    return out
