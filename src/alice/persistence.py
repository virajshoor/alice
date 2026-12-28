"""Local JSON snapshots."""
import json
from dataclasses import asdict
from pathlib import Path
from .affect import Affect
from .drives import Drive, Drives
from .memory import Episode, Memory
from .mind import Mind
from .self_model import SelfModel


def save(mind: Mind, path: str | Path) -> None:
    """Replace only after serialization succeeds."""
    target = Path(path)
    temporary = target.with_name(target.name + ".tmp")
    temporary.write_text(json.dumps(asdict(mind), allow_nan=False), encoding="utf8")
    temporary.replace(target)


def load(path: str | Path) -> Mind:
    """Restore without ticking. Missing and invalid files raise."""
    data = json.loads(Path(path).read_text(encoding="utf8"))
    return restore(data)


def restore(data):
    memory = data["memory"]
    drives = data["drives"]
    updated = drives.pop("updated")
    return Mind(
        affect=Affect(**data["affect"]),
        memory=Memory([Episode(**e) for e in memory["episodes"]], memory["beliefs"]),
        drives=Drives(updated=updated, **{k: Drive(**v) for k, v in drives.items()}),
        self_model=SelfModel(**data["self_model"]),
        **{k: v for k, v in data.items() if k not in {"memory", "drives", "affect", "self_model"}},
    )


def _replace(path, raw):
    import os
    from tempfile import NamedTemporaryFile
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    Path(stream.name).replace(path)
    directory = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def _unpack(raw):
    from hashlib import sha256
    record = json.loads(raw)
    if record["format"] != 1 or sha256(record["payload"].encode()).hexdigest() != record["digest"]:
        raise ValueError("Invalid life snapshot")
    return record["revision"], json.loads(record["payload"])


def checkpoint(path, state):
    from hashlib import sha256
    latest = path.with_name(path.name + ".latest")
    revision = 1
    if latest.exists():
        old = latest.read_bytes()
        revision = _unpack(old)[0] + 1
        _replace(path.with_name(path.name + ".previous"), old)
    elif path.exists():
        old = path.read_bytes()
        if "format" in json.loads(old):
            revision = _unpack(old)[0] + 1
        _replace(path.with_name(path.name + ".previous"), old)
    payload = json.dumps(state, allow_nan=False)
    raw = json.dumps(dict(format=1, revision=revision, payload=payload,
                          digest=sha256(payload.encode()).hexdigest())).encode()
    # The durable mirror commits first. An interrupted primary refresh is recoverable.
    _replace(latest, raw)
    _replace(path, raw)


def resume(path):
    latest = path.with_name(path.name + ".latest")
    if latest.exists():
        raw = latest.read_bytes()
        state = _unpack(raw)[1]
        if not path.exists() or path.read_bytes() != raw:
            _replace(path, raw)
        return state
    if not path.exists() and path.with_name(path.name + ".previous").exists():
        raise ValueError("Latest life missing. Refusing automatic rollback.")
    raw = path.read_bytes()
    data = json.loads(raw)
    return _unpack(raw)[1] if "format" in data else data
