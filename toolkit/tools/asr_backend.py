"""Pluggable speech-to-text, used by first_words.py and transcribe_talk.py.

Choose the backend in config.json -> "asr":
  "none"             no recogniser; scripts still run but print empty text (good for a first dry run).
  "indic-conformer"  AI4Bharat IndicConformer from Hugging Face (open, MIT licence, 22 Indian languages incl. Kannada).
                     pip install -r requirements/asr.txt   (torch, torchaudio, transformers, onnx, onnxruntime)
                     The first run downloads the model (about 2.5 GB). Untested on a GPU-less laptop for long talks: slow but works.
  "pipeline"         your own module on disk: set "pipeline_path"; it must offer
                     pravachana.asr.DiscourseModel().transcribe(float32_16k_mono) -> {"ctc": str, "rnnt": str}.
                     (This is how the channel owner's private setup is wired.)

Every backend returns {"ctc": str, "rnnt": str} for one audio window of 16 kHz mono float32 samples.
"""
import os
import sys

from project_config import cfg


class _None:
    def transcribe(self, y):
        return {"ctc": "", "rnnt": ""}


class _IndicConformer:
    def __init__(self, lang):
        import torch
        from transformers import AutoModel
        self.torch, self.lang = torch, lang
        self.model = AutoModel.from_pretrained("ai4bharat/indic-conformer-600m-multilingual", trust_remote_code=True)

    def _one(self, wav, mode):
        out = self.model(wav, self.lang, mode)
        return (out[0] if isinstance(out, (list, tuple)) else out).strip()

    def transcribe(self, y):
        wav = self.torch.from_numpy(y.astype("float32")).unsqueeze(0)
        return {"ctc": self._one(wav, "ctc"), "rnnt": self._one(wav, "rnnt")}


class _Pipeline:
    def __init__(self, path):
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        sys.path.insert(0, path)
        from pravachana.asr import DiscourseModel  # noqa: E402  (user-supplied module)
        self.m = DiscourseModel()

    def transcribe(self, y):
        r = self.m.transcribe(y)
        return {"ctc": r.get("ctc", ""), "rnnt": r.get("rnnt", "")}


def get_asr():
    a = cfg["asr"]
    b = a.get("backend", "none")
    if b == "none":
        return _None()
    if b == "indic-conformer":
        return _IndicConformer(a.get("language", "kn"))
    if b == "pipeline":
        if not a.get("pipeline_path"):
            raise SystemExit('asr.backend is "pipeline" but asr.pipeline_path is empty in config.json')
        return _Pipeline(a["pipeline_path"])
    raise SystemExit(f"unknown asr.backend: {b!r}")
