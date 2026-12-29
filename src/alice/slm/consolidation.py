"""Sleep consolidation evaluation: replay improves next-day recall and speech."""
from ..mind import Mind
from ..village import leaks
from .tokenizer import BPE
from .model import Config, Model
from .train import train


def sleep_consolidation_eval(seed: int = 0) -> dict:
    """Measure next-day recall, forgetting curve, and speech consolidation from sleep replay."""
    mind = Mind(clock=86400.0 * 2)
    day_events = [
        ("Mira shared warm bread by the village well.", 0.65, ["Mira"]),
        ("Sol shaped cedar timber near the quiet workshop.", 0.55, ["Sol"]),
        ("Pia set fresh apples beside the market cloth.", 0.50, ["Pia"]),
        ("Cool rain fell across the garden stones.", -0.25, []),
        ("A sparrow hopped across the wooden bridge.", 0.30, []),
        ("Lanterns glowed softly along the evening lane.", 0.45, []),
        ("Quiet footsteps echoed near the library door.", 0.15, []),
        ("Dry leaves drifted over the river bank.", 0.10, []),
    ]
    for idx, (text, valence, people) in enumerate(day_events):
        mind.clock = 86400.0 * 2 + idx * 1800.0
        mind.experience(text, valence, people)

    # Sleep replay consolidates the top salient episodes (leaving weaker ones unreplayed)
    dream = mind.sleep()
    stats = dict(mind.replay_stats)
    curve = mind.memory.forgetting_curve(days=(1, 3, 7, 14), now=mind.clock)

    # Measure next-day speech improvement on dreamed/replayed lived lines
    replayed_lines = stats.get("scenes", [])
    texts = [*replayed_lines, dream]
    bpe = BPE.fit(["Alice lives in the village by the river.", *texts], count=24)
    lm = Model(Config(vocab=len(bpe.table), width=32, hidden=64, depth=2, heads=4), seed=seed)
    rows = [bpe.encode(line) for line in texts]
    speech_before = sum(lm.loss(r) for r in rows) / len(rows)
    train(lm, rows, steps=24, lr=0.05, batch_size=2, weight_decay=0.01)
    speech_after = sum(lm.loss(r) for r in rows) / len(rows)

    return {
        "dream": dream,
        "dream_leaks": len(leaks(dream)),
        "replayed_count": stats.get("replayed", 0),
        "recall_before": stats.get("before_retention", 0.0),
        "recall_after": stats.get("after_retention", 0.0),
        "recall_gain": stats.get("gain", 0.0),
        "speech_loss_before": round(speech_before, 4),
        "speech_loss_after": round(speech_after, 4),
        "speech_gain": round(speech_before - speech_after, 4),
        "forgetting_curve": curve,
    }
