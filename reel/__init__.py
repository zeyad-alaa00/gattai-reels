"""reel: the Gattai reel pipeline (iPhone presenter + HyperFrames UI cards + captions + music).

Run it as ``python -m reel <command> <slug>``; see ``python -m reel --help``.
Stages read their settings from ``projects/<slug>/reel.yaml`` and exchange files through
``work/<slug>/`` (see the module docstrings of presenter, mix and finalize for the file contract).
"""
__version__ = "1.0.0"
