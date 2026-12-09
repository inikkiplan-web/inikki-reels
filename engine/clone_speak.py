"""Our cloned voice's lines (engine/voice_clone.py batch), in the clone's own Python (CLONE_PY): the IndicF5 model is loaded
once and every line of the job is made with the same voice sample. Only the standard library, numpy, soundfile, torch and
transformers: the reel maker's packages stay apart. Run: $CLONE_PY engine/clone_speak.py <job.json>"""
import json
import sys
import traceback


def main(path):
    with open(path, encoding="utf-8") as f:
        job = json.load(f)
    import numpy as np
    import soundfile as sf
    import torch
    from transformers import AutoModel
    model = AutoModel.from_pretrained(job["model"], trust_remote_code=True)
    for ln in job["lines"]:
        try:
            torch.manual_seed(int(ln.get("seed", 0)))          # same plan, same reel (CLAUDE.md rule 2)
            np.random.seed(int(ln.get("seed", 0)) % (2 ** 32))
            a = model(ln["text"], ref_audio_path=job["ref"], ref_text=job["ref_text"])
            if a.dtype == np.int16:
                a = a.astype(np.float32) / 32768.0
            sf.write(ln["out"], np.asarray(a, dtype=np.float32), samplerate=int(job["sample_rate"]))
            print("clone: made", ln["out"], flush=True)
        except Exception:                                    # the caller sees the missing file and hands the reel to the backup
            traceback.print_exc()


if __name__ == "__main__":
    main(sys.argv[1])
