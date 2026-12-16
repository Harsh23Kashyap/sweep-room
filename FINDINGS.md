# Sweep Room — first frozen study

The useful result is a width/coverage tradeoff, not a radio improvement. The source connection is the angular anchor stage of Domae, Pehlivan and Cabric's mobility-robust TTD-array paper. This project does not implement their physical array synthesis, capacity experiment or hardware.

## Authored model

18 scenarios, 32,768 Gaussian calibration frames and 65,536 held-out frames per family/scenario. The source-style pointwise union achieves 75.40–96.99% all-user continuous-frame coverage under the authored Gaussian model. Eight users make the distinction between individual and simultaneous coverage visible. Frame calibration achieves 96.78–97.39%; this is ordinary scenario-specific split calibration under exchangeability. Its common width averages 18.995% below the coefficient-box control over the fixed 18 scenarios. No uncertainty interval over these authored settings is claimed.

The variance-matched Student-t stress test uses the frozen Gaussian radius. Calibrated coverage falls to 88.13–96.76%; a Gaussian-looking variance alone is insufficient. The box and ellipsoid are also model-specific controls, not universal guarantees.

## Public recorded motion

All 33 participants, three applications, scene 1 and first minute were selected before acquisition. The public release is version 1.2.0 of Marinšek et al.'s XR dataset, CC BY 4.0. Only HMD x/y and timestamps were extracted with bounded verified byte ranges (191,889,408 downloaded bytes); the complete 8.5 GB HDF5 checksum was not verified. Input bytes and individual fetched ranges are hashed. Published continuous intervals and finite-position checks retain 56,903 of the protocol's candidate windows; no outcome-dependent exclusions.

The 22 calibration participants and 11 held-out participants span wireless/tethered acquisition regimes. A hypothetical base station at (3 m, 0) maps position into departure angle. A causal 80 ms quadratic predictor is our upstream estimator, not a reproduction of an unspecified source estimator. Coverage checks only the published/interpolated 4 ms positions, not continuous physical trajectories.

At the primary 160 ms horizon, 9,568 held-out windows give participant-average angular width 6.680674° for the source stage versus 0.519818° for calibration. The paired participant-average difference is −6.160856°; 95% participant-cluster bootstrap interval [−6.172021°, −6.151776°]. Coverage changes from 100% to 96.077835% on the same participant-macro scale. There are zero repaired windows and 384 newly missed windows relative to the source stage. Width reduction is therefore not an unqualified improvement. The 20 ms secondary condition has 9,600 held-out windows, zero fixes and 395 losses; exact results remain in results/summary.json.

Pooled calibration windows are dependent. With only 22 calibration people, a nontrivial 97% whole-new-person conformal rank is unavailable. This recorded comparison is descriptive held-out evidence, not a 97% reliability certificate. One minute/scene/application is not the complete 45-hour dataset, nor an independent real-world sample. No packet delivery, capacity, hardware gain, blockage or receive-orientation claim is supported.

## Validation

Preflight independently checks continuous quadratic extrema, a known interior turning point, Gaussian/chi-square quantiles, causal least-squares recovery and separation of batched frame axes. An independent checker imports neither collector nor math helper. It verifies input hashes, all 9,437,184 model binary decisions, all 56,903 recorded windows, causal fits, interval eligibility, bounds and saved masks. A fresh local collection matches all 170 first-collection files byte for byte. Cloud verification is separate and must be recorded after execution.
