# Sweep Room interface verification

Native Chrome via the approved browser control, 2026-12-16. Local server 4762; no headless browser or shell UI automation.

Verified: recorded-frame selection, a calibrated miss, all four methods, step/reset/play/pause, all six application/horizon conditions and all 36 authored model conditions; source versus shift domain text; causal/observed curves; aggregate exact-value tables. Native phone390px and tablet820px screenshots inspected. At390px and200% text, document scrollWidth remained390px; typography wrapped without page-level horizontal scrolling. The chart has an explicit SVG description and separate text table; this does not replace manual spoken-reader testing.

Review save persisted across method changes; actual downloaded sweep-room-review.json parsed from Downloads with its case ID, selected condition and note. An initial inspection exposed that redraw would replace unsaved notes; fixed to load stored notes only when the case changes, then verified an unsaved note survives Step. Clear saved note verified. Selected-region legend now follows method color; source and calibrated colors natively checked. Reload readiness was allowed before the final method check.

Editor: open, Content/Styles, source textarea includes the correct copper theme, Back and Cancel verified; application Step and domain switching still work after Cancel. Phone text-size controls reach200%, reset100%; temporary viewport override reset. Duplicate-ID check found none. All editor formatting tools were not exercised.

Real study.json404 injected by temporarily withholding the local file. Visible alert and Retry appeared with the app hidden; restored same file, native Retry recovered recorded-u3-hl-t160-i20. No output file was changed by this test.

Finite playback stops at the last step; visibility/intersection and reduced-motion guards exist in code. OS-level reduced-motion emulation and VoiceOver were not run. No official Lighthouse/PSI score is claimed. Full contrast certification, every keyboard path and every screen-reader combination remain manual gaps. UI and Humanizer guidance informed hierarchy/copy; the absent standalone Unslop entry was not claimed as an executed audit.
