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
