# Sweep Room

[Study website](https://harsh23kashyap.github.io/sweep-room/)

Replay saved XR head motion, compare angular margins and export a trace-specific review. This is an extension study of framewise angular uncertainty inspired by Domae, Pehlivan and Cabric's true-time-delay beamforming paper. It is not a complete radio simulator or paper reproduction.

The main finding is a tradeoff: at 160 ms, calibration reduces held-out participant-average range from 6.68° to 0.52°, while sampled coverage drops from 100% to 96.1%. The authored multi-user model and frozen distribution-shift stress test are separate from the recorded evidence. See [FINDINGS.md](FINDINGS.md), [PROTOCOL.md](PROTOCOL.md) and [PAPER_NOTES.md](PAPER_NOTES.md).

## Reproduce

Python 3.12+ and the pinned dependencies are required. The curated public repository includes the exact selected input subset, so no multi-gigabyte download is necessary.

```sh
python -m pip install -r requirements.txt
python preflight.py
python check_portable.py
python analyse.py
python study.py --out repeat
python check_portable.py --out repeat
python check_repeat_portable.py
python project_site.py
node --check site/app.mjs
python scripts/build_site.py
python -m http.server 8000 --directory _site
```

The browser uses saved results; it performs no live radio inference. Review notes are stored only in the current browser and can be exported as JSON. A source/editor toolbar supports local presentation adjustments.

## Sources and rights

- Domae, Pehlivan and Cabric, [Millimeter-Wave True-Time Delay Array Beamforming with Robustness to Mobility](https://arxiv.org/abs/2512.08162v1).
- Marinšek, De Kunst, Callebaut, De Strycker and Van der Perre, [MmWave for Extended Reality](https://arxiv.org/abs/2407.02636v1).
- [XR dataset v1.2.0](https://zenodo.org/records/10836884), CC BY 4.0. The extracted positions and their derived outputs retain this attribution. Only the first scene/minute of all 33 users and three applications is selected. No SSQ, demographics or health records are included.

Original code is MIT-licensed. Dataset attribution and CC BY terms are in DATA_LICENSE.md. Papers are linked, not redistributed. Full-object MD5 is provider metadata, not a verified checksum; acquired range and derived-input SHA-256 hashes are in data/SOURCE.json and INPUT_SEALS.json.

See NUMERICAL_PORTABILITY.md for the preserved first cloud assertion failure and bounded correction.
