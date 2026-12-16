# Danijela Cabric: reading and study scope

## Selected primary paper

Benjamin W. Domae, Ibrahim Pehlivan and Danijela Cabric, *Millimeter-Wave True-Time Delay Array Beamforming with Robustness to Mobility*, arXiv:2512.08162v1, 9 December 2025; presented at Asilomar2025. All6pages/488layoutlines read, including15references; all9figures and both tables raster-inspected onpages2–6.

The system uses one true-time-delay/phase shifter per transmit antenna and contiguous OFDMA sub-bands for users. A single beam is kept over a tracking frame. Angular motion is a constant-acceleration polynomial, with Gaussian errors in initial angle, velocity and acceleration. Eq7's variance is v(t)=sigma_theta+t²sigma_omega+t⁴sigma_alpha/4. Algorithm1 forms per-time central Gaussian intervals, takes their union per user and then the maximum user range to enforce one common angular/frequency slope. JPTA synthesizes phases/delays from the resulting target directions. Uniform power allocation is a heuristic; optimal power allocation is left open.

SourceTableII:fc60GHz,W2GHz,K1200,Nt32,half-wavelengthspacing,nominalSNR−10dB,U3,T160ms,R100,p97%,angle variance2deg²,velocity variance10deg²/s²,acceleration variance5deg²/s⁴,initialmeanvelocity0–80deg/s,meanacceleration0. SourceFigure3 hasinitial15deg/60deg/s. Figures5–9compareminimumcapacity,angularoffsets,array/usercount andmotion;100MonteCarlo trials. Slanted/rainbow trade frequency gain for angular coverage; genie designs require true angles. None of these capacity results is being relabeled as our measurements.

### Formula and reproducibility cautions

- Algorithm's Q notation must be interpreted as the positive two-sided Gaussian quantile z=Phi^-1((1+p)/2), not silently implemented as the survival function Q evaluated at a probability.
- RasterEq5–7confirm acceleration term t²alpha/2 and variance t⁴sigma_alpha/4. The sigma symbols are VARIANCES in TableII.
- Eq12 uses userindexu, not individualrange r_u: g_k=theta_bar+r/2-r*u+(r*U/K)*k for one-based k.
- The printed array response usesfc despite its(theta,f)arguments; Eq13's maximum complex inner product and tau_max specification also need conventions before a faithful physical beam-synthesis reproduction. Do not silently repair these and claim source-equivalent JPTA. Our study implements anchor/movement design and angular coverage, not hardware synthesis, capacity, packet delivery or100Mbps.
- Pointwise,userwise and whole-frame/all-user coverage are different scopes. The source'sp97%mustnotbeadvertised as a proven whole-frame/all-user97% guarantee merely by replaying its per-time Gaussian intervals.

## Dataset paper

Alexander Marinšek, Sam De Kunst, Gilles Callebaut, Lieven De Strycker and Liesbet Van der Perre, *MmWave for Extended Reality: Open User Mobility Dataset, Characterisation, and Impact on Link Quality*, arXiv:2407.02636v1. All11expandedaccepted-manuscriptpages/822layoutlines and34references read. Figure raster checks pending at this note version.

33volunteers,threeXRapplications(Half-Life:Alyx,Wrench,PistolWhip),head/hands/waist tracked at250Hz afterresampling. RawHMD500Hz; linearposition/SLERPorientationinterpolation;manualbreakremoval andautomatedoutlierremoval. DatahaveNaNgaps. Published250Hzpositionsareinterpolatedsamples,notunprocessedSDR/radioobservations. Users1–19usedwirelessadapter,20–33tethered;subjectsplit must notconfoundthisentirely. ReferencepositionRMSE<5mm measuresstaticsetup,notdynamictruthaccuracy. 45hoursfullrelease; ourfixedprefixsubsetisnotall45hours.

ForBSdepartureangleweuseheadPOSITION(px,py)andahypotheticalfixedBSat(3m,0),notheadyaw. HeadrotationaffectsHMDreceiveantennaorientationbutisnotBSangulartranslation. Noquaternions,SSQs,demographics,healthattributesorcontrollerbuttondataareneeded. Sourcegapsmustnotbeconcatenatedascontinuousmotion. No claim that angular interval coverage establishes radio throughput or avoids shadowing.

## Other intake routes, not selected

WHIRLSauthorrepo pinned1b4be5789ce876b446624289cbb29688729cbbbe. ReadREADME,Apache2licenseandall8MATLABfiles664lines:demo,findStart,findEnd,findTransmissions,findFreqs,freqFilter,generateLabels,plot_spectrogram. It depends on dsp.MovingAverage,pwelch,powerbw; neither MATLAB norOctave installed. FullWHIRLSpaper notacquired,soNOTa WHIRLSreproduction. Dictionary-learning2026paper hasCC-BYmetadata; Crossref-listedAAMrequestreturnedHTTP418;officiallabfilterCLI403/browserempty. RLS2026abstract/posteronly. No access terms accepted or contact requests sent.

### Completed dataset figure inspection
All twelve figures visually checked on raster pages1,2,4,6,7,8. Figure1 distinguishes remote processing and the local access-point link; Figure2 separates room-position axes from body yaw/pitch/roll. Figure3 records seven sessions with T-pose/reference and SSQ stages; Figure4 confirms 250Hz resampling and automated HMD800deg/s² threshold (the text's radian wording differs). Figures5–7 separate planar position, normalized height and orientation. Figures8–9 show angular-velocity tails and observation-window averaging; Figures10–12 show hand proximity/height/persistence, which our head-position-only study does not use. No figure was digitized or reused as our own result.
