# Fact-Check Report

Video: The Dark Universe: What Roman Will Search For

## Method

1. Claims used in the script were recorded in `claims.json` with candidate sources (NASA, ESA, observatories, journals, arXiv, universities; Wikipedia only as secondary corroboration).
2. `_pipeline/verify_sources.py` fetched each page and recorded a passage only when it contained all required terms.
3. Passages for nuanced or recent claims were read and the script was corrected where they disagreed.

**Limits:** automated passage matching confirms that supporting text exists on the page, not that every nuance of a sentence is proven. No external scientist has reviewed the film.

## Result

- Claims tracked: **155**
- Supported by two or more retrieved sources: **122**
- Supported by one retrieved source: **33**
- Without a retrieved supporting source: **0**

## Corrections made during fact-checking

| Chapter | Draft statement | Problem | Correction |
|---|---|---|---|
| 1 | New Horizons measurements helped narrow the galaxy count | NASA's correction says those data do not constrain the number of galaxies | Removed; range stated as hundreds of billions to about two trillion |
| 3 | Freeman noted a similar discrepancy in 1970 | No supporting passage could be retrieved | Sentence removed |
| 4 | Ordinary matter is about a sixth of a cluster's mass | Retrieved figures suggest a smaller share | Changed to "something like a seventh" |
| 11 | Data volume larger than any previous NASA astrophysics mission "has returned" | NASA states an expectation | Reworded as NASA's expectation |
| 12 | Bright early galaxies "may mostly reflect" fast star formation | Overstated | Reworded as under study |

## Claims supported by only one retrieved source

| ID | Claim | Source |
|---|---|---|
| C01-09 | The Milky Way holds on the order of 100 billion to several hundred billion stars. | https://en.wikipedia.org/wiki/Milky_Way |
| C02-13 | Milton Humason began at Mount Wilson as a mule driver and janitor. | https://en.wikipedia.org/wiki/Milton_L._Humason |
| C03-08 | Vera Rubin received the US National Medal of Science in 1993; she died in 2016. | https://en.wikipedia.org/wiki/Vera_Rubin |
| C03-10 | Rubin became the first woman officially allowed to observe at Palomar (mid-1960s). | https://en.wikipedia.org/wiki/Vera_Rubin |
| C03-11 | The 21 cm hydrogen line was predicted in 1944 and detected in 1951. | https://en.wikipedia.org/wiki/Hydrogen_line |
| C04-05 | Temperature variations in the microwave background are about one part in 100,000. | https://www.esa.int/Science_Exploration/Space_Science/Planck/Planck_and_the_cosmic_microwave_background |
| C04-08 | Sinclair Smith (1936) found a similar mass discrepancy in the Virgo cluster. | https://en.wikipedia.org/wiki/Dark_matter |
| C04-09 | Gas and stars make up only about a seventh or less of cluster mass. | https://en.wikipedia.org/wiki/Galaxy_cluster |
| C04-12 | A relativistic modified-gravity theory (Skordis and Zlosnik 2021) reproduces CMB data. | https://arxiv.org/abs/2007.00082 |
| C05-16 | KiDS-Legacy (2025) found cosmic shear consistent with the CMB, narrowing the clumpiness tension. | https://arxiv.org/abs/2503.19441 |
| C06-12 | Hawking and Carr studied primordial black holes in the early 1970s. | https://en.wikipedia.org/wiki/Primordial_black_hole |
| C07-12 | A typical Type Ia supernova peaks at several billion solar luminosities. | https://en.wikipedia.org/wiki/Type_Ia_supernova |
| C08-03 | The High-z team published in 1998 using 16 high-redshift and 34 nearby supernovae. | https://arxiv.org/abs/astro-ph/9805201 |
| C08-04 | The Supernova Cosmology Project analysed 42 high-redshift supernovae (published 1999). | https://arxiv.org/abs/astro-ph/9812133 |
| C08-08b | Riess et al found distances 10 to 15 percent farther than expected in a low-density universe. | https://arxiv.org/abs/astro-ph/9805201 |
| C09-07 | DESI completed its planned five-year survey in April 2026 with more than 47 million galaxies and quasars; full-sample dark energy results are expected in 2027. | https://news.fnal.gov/2026/04/desi-completes-planned-3d-map-of-the-universe-and-continues-exploring/ |
| C09-08 | Acceleration requires w below -1/3 (follows from the Friedmann acceleration equation, in which acceleration is proportional to -(1+3w) times density). | https://en.wikipedia.org/wiki/Equation_of_state_(cosmology) |
| C10-03 | The Bootes void was discovered in 1981 by Kirshner and colleagues; it spans a few hundred million light-years. | https://en.wikipedia.org/wiki/Bo%C3%B6tes_Void |
| C10-08 | The Sloan Great Wall was reported in 2003 from SDSS data. | https://en.wikipedia.org/wiki/Sloan_Great_Wall |
| C10-09 | The 2dF Galaxy Redshift Survey measured more than 200,000 redshifts. | https://en.wikipedia.org/wiki/2dF_Galaxy_Redshift_Survey |
| C10-10 | Laniakea means immense heaven and spans about 500 million light-years. | https://en.wikipedia.org/wiki/Laniakea_Supercluster |
| C10-14 | IllustrisTNG simulations include gas physics, magnetic fields and feedback. | https://www.tng-project.org/about/ |
| C11-04 | The High-Latitude Wide-Area Survey covers more than 5,000 square degrees, about 12% of the sky, in just under a year and a half. | https://science.nasa.gov/mission/roman-space-telescope/high-latitude-wide-area-survey/ |
| C11-05 | The High-Latitude Time-Domain Survey's main part revisits about 18 square degrees every five days for two years. | https://science.nasa.gov/mission/roman-space-telescope/high-latitude-time-domain-survey/ |
| C11-06 | The Galactic Bulge Time-Domain Survey watches six fields totalling about 1.7 square degrees every 12 minutes during its observing seasons. | https://science.nasa.gov/mission/roman-space-telescope/galactic-bulge-time-domain-survey/ |
| C11-08 | Roman's primary mission is five years, with a possible extension. | https://science.nasa.gov/mission/roman-space-telescope/frequently-asked-questions |
| C11-12 | NASA plans to release Roman's first images on 7 December 2026. | https://www.nasa.gov/news-release/nasa-invites-media-public-to-view-roman-telescopes-first-images/ |
| C11-14 | Roman's wide-area survey aims to study dark energy with weak lensing and galaxy clustering far more precisely than before. | https://science.nasa.gov/mission/roman-space-telescope/high-latitude-wide-area-survey/ |
| C11-17 | NASA received a 2.4 m telescope assembly from another US agency (NRO), changing the design. | https://en.wikipedia.org/wiki/Nancy_Grace_Roman_Space_Telescope |
| C11-18 | The mission was named for Roman in May 2020. | https://en.wikipedia.org/wiki/Nancy_Grace_Roman_Space_Telescope |
| C11-19 | The first course correction saved fuel expected to more than double the potential lifetime. | https://science.nasa.gov/blogs/roman/ |
| C11-21 | Roman's Galactic Bulge survey is expected to find many planets and isolated black holes. | https://science.nasa.gov/mission/roman-space-telescope/galactic-bulge-time-domain-survey/ |
| C12-03 | In flat standard cosmology, Dark Energy Survey Year 6 results agree broadly with the microwave background, with a mild difference in clumpiness. | https://arxiv.org/abs/2601.14559 |

## Statements presented in the film as uncertain, contested or speculative

| ID | Claim | Status in film |
|---|---|---|
| C01-07 | Estimates of the galaxy count range from hundreds of billions to about two trillion; New Horizons background-light data do NOT constrain the total number (per NASA correction). | Current interpretation; uncertain |
| C01-09 | The Milky Way holds on the order of 100 billion to several hundred billion stars. | Estimate |
| C02-10 | Cosmic microwave background analyses give a Hubble constant near 67 to 68 km/s/Mpc. | Model-dependent measurement |
| C03-09 | Mordehai Milgrom proposed Modified Newtonian Dynamics (MOND) in 1983 as an alternative to unseen mass. | Alternative hypothesis; minority view |
| C04-02 | In the Bullet Cluster, gravitational lensing places most mass apart from the hot gas, reported in 2006. | Strong evidence |
| C04-07 | Galaxy NGC1052-DF2 was reported in 2018 to contain little or no dark matter, an example discussed as evidence that dark matter is separable from visible matter (distance debated). | Debated |
| C04-11 | The predicted primordial lithium abundance disagrees with observations (lithium problem). | Open problem |
| C04-12 | A relativistic modified-gravity theory (Skordis and Zlosnik 2021) reproduces CMB data. | Single theoretical study |
| C05-16 | KiDS-Legacy (2025) found cosmic shear consistent with the CMB, narrowing the clumpiness tension. | Current result |
| C06-04 | Axions were first proposed in connection with the strong CP problem (Peccei-Quinn, 1977; Weinberg and Wilczek, 1978). | Hypothetical particle |
| C06-07 | XRISM observations in 2025 found no 3.5 keV line once proposed as a sterile neutrino decay signal. | Null result |
| C06-08 | OGLE microlensing shows compact objects between about 1e-4 and several solar masses make up at most about 1% of dark matter (contested by some authors). | Strong constraint |
| C06-09 | A 2025 claim of a dark matter gamma-ray halo in Fermi data (Totani) is unconfirmed. | Speculative / unconfirmed |
| C06-11 | DAMA's annual modulation has not been reproduced by experiments using sodium iodide (ANAIS, COSINE). | Contested |
| C06-12 | Hawking and Carr studied primordial black holes in the early 1970s. | Hypothesis |
| C07-09 | Evidence for a double-detonation (sub-Chandrasekhar) explosion was found in remnant SNR 0509-67.5 in 2025. | Recent evidence |
| C08-12 | A 2025-2026 study argues progenitor-age corrections weaken the supernova case for acceleration (contested). | Minority, contested |
| C09-02 | Quantum estimates of vacuum energy exceed the observed value by many tens of orders of magnitude (often quoted as up to 120). | Open problem |
| C09-04 | Quintessence models treat dark energy as a changing field. | Hypothesis |
| C09-05 | DESI's second data release (March 2025) used more than 14 million galaxies and quasars and found hints that dark energy may evolve, at 2.8 to 4.2 sigma depending on supernova data. | Hint, not a discovery |
| C09-06 | A recalibrated Dark Energy Survey supernova sample reduced the preference for evolving dark energy from 4.2 to about 3.2 sigma. | Current debate |
| C09-11 | Ratra and Peebles (1988) explored a rolling scalar field model of dark energy. | Hypothesis |
| C09-12 | The Big Rip is a hypothetical fate under phantom dark energy. | Speculative |
| C11-04 | The High-Latitude Wide-Area Survey covers more than 5,000 square degrees, about 12% of the sky, in just under a year and a half. | Planned |
| C11-05 | The High-Latitude Time-Domain Survey's main part revisits about 18 square degrees every five days for two years. | Planned |
| C11-06 | The Galactic Bulge Time-Domain Survey watches six fields totalling about 1.7 square degrees every 12 minutes during its observing seasons. | Planned |
| C11-07 | Roman is expected to find tens of thousands of Type Ia supernovae. | Expectation |
| C11-12 | NASA plans to release Roman's first images on 7 December 2026. | Scheduled as of 28 Nov 2026 |
| C11-14 | Roman's wide-area survey aims to study dark energy with weak lensing and galaxy clustering far more precisely than before. | Planned goal |
| C11-15 | Roman orbits the Sun-Earth L2 point about 1.5 million km (930,000 miles) from Earth. | Planned orbit; arrival not yet announced |
| C11-20 | Roman's data volume is expected to be the highest of any NASA astrophysics mission so far. | Expectation |
| C11-21 | Roman's Galactic Bulge survey is expected to find many planets and isolated black holes. | Expectation |
| C12-03 | In flat standard cosmology, Dark Energy Survey Year 6 results agree broadly with the microwave background, with a mild difference in clumpiness. | Current result |
| C12-05 | The LISA mission is planned for launch in the mid-2030s. | Planned |
| C12-06 | JWST found more bright early galaxies than many models predicted. | Under study |
| C12-07 | The full Euclid DR1 is scheduled for mid-2027. | Scheduled |
| C12-08 | In an accelerating universe, light now emitted by sufficiently distant galaxies will never reach us. | Model prediction |

## All claims

| ID | Ch | Status | Sources supporting / checked | Claim |
|---|---|---|---|---|
| C01-01 | 1 | Established (within the standard model) | 3 / 5 | The universe is about 68% dark energy, about 27% dark matter and about 5% ordinary matter. |
| C01-02 | 1 | Established | 2 / 3 | The universe is about 13.8 billion years old. |
| C01-03 | 1 | Established | 2 / 3 | The Andromeda galaxy is about 2.5 million light-years away. |
| C01-04 | 1 | Established (approximate) | 3 / 5 | Only a few thousand stars are visible to the unaided eye on a dark night. |
| C01-05 | 1 | Established | 2 / 2 | Visible light spans roughly 380 to 750 nanometres, a narrow part of the electromagnetic spectrum. |
| C01-06 | 1 | Established (model dependent) | 2 / 3 | The observable universe is about 93 billion light-years across. |
| C01-07 | 1 | Current interpretation; uncertain | 3 / 3 | Estimates of the galaxy count range from hundreds of billions to about two trillion; New Horizons background-light data do NOT constrain the total number (per NASA correction). |
| C01-08 | 1 | Established | 2 / 2 | William Herschel discovered infrared radiation in 1800. |
| C01-09 | 1 | Estimate | 1 / 2 | The Milky Way holds on the order of 100 billion to several hundred billion stars. |
| C02-01 | 2 | Established | 2 / 3 | Henrietta Leavitt discovered the relation between the period and brightness of Cepheid variable stars (published 1908-1912). |
| C02-02 | 2 | Established | 2 / 4 | Vesto Slipher measured large velocities of spiral nebulae from their spectral shifts starting in 1912. |
| C02-03 | 2 | Established | 2 / 3 | In 1923 Hubble identified a Cepheid variable in Andromeda with the 100-inch Hooker telescope, showing it lies far outside the Milky Way. |
| C02-04 | 2 | Established | 2 / 3 | Georges Lemaitre derived an expanding universe and a velocity-distance relation in 1927. |
| C02-05 | 2 | Established | 2 / 3 | Hubble published the relation between distance and radial velocity of galaxies in 1929. |
| C02-06 | 2 | Established | 2 / 3 | Hubble's original expansion rate was about 500 km/s per megaparsec, far higher than modern values. |
| C02-07 | 2 | Established | 2 / 4 | In 2018 the IAU recommended calling the relation the Hubble-Lemaitre law. |
| C02-08 | 2 | Established | 2 / 3 | The cosmic microwave background was found by Penzias and Wilson in the mid-1960s; its temperature is about 2.7 K. |
| C02-09 | 2 | Established measurement; interpretation debated | 3 / 3 | Local distance-ladder measurements give a Hubble constant near 73 km/s/Mpc. |
| C02-10 | 2 | Model-dependent measurement | 2 / 2 | Cosmic microwave background analyses give a Hubble constant near 67 to 68 km/s/Mpc. |
| C02-11 | 2 | Established | 3 / 3 | JWST has confirmed galaxies at redshift above 14, seen less than 300 million years after the Big Bang. |
| C02-12 | 2 | Established | 2 / 2 | The Hubble Key Project reported H0 about 72 with about 10 percent uncertainty in 2001. |
| C02-13 | 2 | Established | 1 / 2 | Milton Humason began at Mount Wilson as a mule driver and janitor. |
| C03-01 | 3 | Established history | 3 / 3 | In 1933 Fritz Zwicky found galaxies in the Coma cluster moving too fast for the visible mass and spoke of dark matter. |
| C03-02 | 3 | Established history | 2 / 2 | Horace Babcock measured the rotation of Andromeda in 1939 and found high speeds in its outer parts. |
| C03-03 | 3 | Established history | 2 / 3 | Vera Rubin and Kent Ford published optical rotation measurements of Andromeda in 1970. |
| C03-04 | 3 | Established | 2 / 3 | Around 1978-1980 Rubin, Ford and Thonnard showed flat rotation curves in a sample of 21 spiral galaxies. |
| C03-05 | 3 | Established | 2 / 3 | Radio observations of hydrogen gas (21 cm) extended rotation curves far beyond the starlight; Albert Bosma's 1978 thesis showed flat curves. |
| C03-06 | 3 | Established history | 3 / 3 | In 1970s theoretical work (Ostriker, Peebles, Yahil; Einasto and colleagues) argued galaxies have massive halos. |
| C03-07 | 3 | Established (approximate) | 2 / 2 | The Sun orbits the Milky Way once in roughly 220 to 250 million years at roughly 220-230 km/s. |
| C03-08 | 3 | Established | 1 / 4 | Vera Rubin received the US National Medal of Science in 1993; she died in 2016. |
| C03-09 | 3 | Alternative hypothesis; minority view | 2 / 2 | Mordehai Milgrom proposed Modified Newtonian Dynamics (MOND) in 1983 as an alternative to unseen mass. |
| C03-10 | 3 | Established | 1 / 3 | Rubin became the first woman officially allowed to observe at Palomar (mid-1960s). |
| C03-11 | 3 | Established | 1 / 2 | The 21 cm hydrogen line was predicted in 1944 and detected in 1951. |
| C03-12 | 3 | Established | 2 / 4 | Ostriker and Peebles (1973) found that massive halos stabilise galactic disks. |
| C04-01 | 4 | Established | 3 / 3 | Most ordinary matter in galaxy clusters is hot X-ray emitting gas, and holding it requires far more mass than gas and stars provide. |
| C04-02 | 4 | Strong evidence | 3 / 3 | In the Bullet Cluster, gravitational lensing places most mass apart from the hot gas, reported in 2006. |
| C04-03 | 4 | Established | 2 / 3 | COBE announced the detection of tiny temperature variations in the microwave background in 1992. |
| C04-04 | 4 | Established | 2 / 3 | The microwave background was released about 380,000 years after the Big Bang. |
| C04-05 | 4 | Established | 1 / 6 | Temperature variations in the microwave background are about one part in 100,000. |
| C04-06 | 4 | Established | 2 / 3 | Big Bang nucleosynthesis light-element abundances limit ordinary matter to a few percent of the critical density. |
| C04-07 | 4 | Debated | 2 / 2 | Galaxy NGC1052-DF2 was reported in 2018 to contain little or no dark matter, an example discussed as evidence that dark matter is separable from visible matter (distance debated). |
| C04-08 | 4 | Established | 1 / 3 | Sinclair Smith (1936) found a similar mass discrepancy in the Virgo cluster. |
| C04-09 | 4 | Established | 1 / 2 | Gas and stars make up only about a seventh or less of cluster mass. |
| C04-10 | 4 | Established | 2 / 2 | The standard model implies dark matter outweighs ordinary matter by about five to one. |
| C04-11 | 4 | Open problem | 2 / 2 | The predicted primordial lithium abundance disagrees with observations (lithium problem). |
| C04-12 | 4 | Single theoretical study | 1 / 1 | A relativistic modified-gravity theory (Skordis and Zlosnik 2021) reproduces CMB data. |
| C04-13 | 4 | Established | 2 / 6 | JWST data refined the Bullet Cluster lensing map in 2025. |
| C05-01 | 5 | Established | 2 / 2 | The 1919 solar eclipse expeditions measured the bending of starlight predicted by general relativity. |
| C05-02 | 5 | Established | 2 / 2 | General relativity predicts a deflection of about 1.75 arcseconds at the Sun's edge, twice the Newtonian value. |
| C05-03 | 5 | Established | 2 / 2 | The first gravitationally lensed quasar pair, Q0957+561, was reported in 1979 by Walsh, Carswell and Weymann. |
| C05-04 | 5 | Established history | 2 / 3 | Zwicky proposed in 1937 that galaxies and clusters could act as gravitational lenses. |
| C05-05 | 5 | Established | 3 / 4 | An Einstein ring forms when source, lens and observer are nearly aligned. |
| C05-06 | 5 | Established | 2 / 2 | Euclid imaged a complete Einstein ring around the nearby galaxy NGC 6505, announced in 2025. |
| C05-07 | 5 | Established | 2 / 2 | Supernova Refsdal appeared as multiple images in 2014 and a further predicted image appeared in 2015. |
| C05-08 | 5 | Established | 3 / 3 | Weak lensing by large-scale structure (cosmic shear) was first detected in 2000. |
| C05-09 | 5 | Established (single study) | 3 / 5 | A JWST COSMOS-Web weak lensing map published in 2026 doubles the resolution of the earlier Hubble-based map. |
| C05-10 | 5 | Established announcement | 3 / 3 | Euclid's November 2026 DR1-Foundation release includes about 15,000 strong lens candidates and no cosmology results yet. |
| C05-11 | 5 | Established | 2 / 2 | The 1919 expeditions observed from Principe and Sobral. |
| C05-12 | 5 | Established | 2 / 2 | NGC 6505 was catalogued in the 1880s. |
| C05-13 | 5 | Established | 2 / 2 | Webb's first deep field (July 2022) showed lensing by cluster SMACS 0723. |
| C05-14 | 5 | Established | 2 / 3 | Tyson and colleagues detected weak lensing around clusters in 1990. |
| C05-15 | 5 | Established | 2 / 2 | The COSMOS project published a three-dimensional dark matter map from Hubble data in 2007. |
| C05-16 | 5 | Current result | 1 / 2 | KiDS-Legacy (2025) found cosmic shear consistent with the CMB, narrowing the clumpiness tension. |
| C06-01 | 6 | Established | 5 / 7 | The LZ experiment sits about a mile underground in South Dakota and uses liquid xenon to search for WIMPs. |
| C06-02 | 6 | Established result | 5 / 7 | LZ's December 2025 results, from 417 live days, found no WIMP signal and set leading limits. |
| C06-03 | 6 | Established result | 5 / 7 | LZ saw boron-8 solar neutrinos, a background that can mimic dark matter (the neutrino fog). |
| C06-04 | 6 | Hypothetical particle | 2 / 3 | Axions were first proposed in connection with the strong CP problem (Peccei-Quinn, 1977; Weinberg and Wilczek, 1978). |
| C06-05 | 6 | Established result | 3 / 3 | ADMX searches for axions converting to microwaves in a strong magnetic field and has excluded some benchmark axion models in narrow mass ranges. |
| C06-06 | 6 | Established result | 2 / 2 | In December 2025, MicroBooNE found no evidence for a single light sterile neutrino. |
| C06-07 | 6 | Null result | 2 / 3 | XRISM observations in 2025 found no 3.5 keV line once proposed as a sterile neutrino decay signal. |
| C06-08 | 6 | Strong constraint | 3 / 3 | OGLE microlensing shows compact objects between about 1e-4 and several solar masses make up at most about 1% of dark matter (contested by some authors). |
| C06-09 | 6 | Speculative / unconfirmed | 2 / 2 | A 2025 claim of a dark matter gamma-ray halo in Fermi data (Totani) is unconfirmed. |
| C06-10 | 6 | Established | 2 / 3 | The Large Hadron Collider has not found any dark matter particle. |
| C06-11 | 6 | Contested | 3 / 3 | DAMA's annual modulation has not been reproduced by experiments using sodium iodide (ANAIS, COSINE). |
| C06-12 | 6 | Hypothesis | 1 / 1 | Hawking and Carr studied primordial black holes in the early 1970s. |
| C07-01 | 7 | Established; progenitor details debated | 2 / 2 | A Type Ia supernova is the thermonuclear explosion of a white dwarf in a binary system. |
| C07-02 | 7 | Established | 2 / 3 | The Chandrasekhar limit for a white dwarf is about 1.4 solar masses. |
| C07-03 | 7 | Established | 2 / 2 | Type Ia supernova light is powered by radioactive decay of nickel-56 to cobalt and then iron. |
| C07-04 | 7 | Established | 2 / 4 | Mark Phillips showed in 1993 that brighter Type Ia supernovae fade more slowly. |
| C07-05 | 7 | Established | 2 / 2 | Tycho Brahe observed a new star in 1572, now known to be a Type Ia supernova. |
| C07-06 | 7 | Established | 2 / 5 | Distant supernova light curves are stretched by cosmic time dilation, measured by the Dark Energy Survey. |
| C07-07 | 7 | Established | 2 / 5 | Gaia measures parallaxes that anchor the first rung of the distance ladder. |
| C07-08 | 7 | Established | 2 / 2 | SN 1006 was recorded by observers in China and the Arab world. |
| C07-09 | 7 | Recent evidence | 3 / 3 | Evidence for a double-detonation (sub-Chandrasekhar) explosion was found in remnant SNR 0509-67.5 in 2025. |
| C07-10 | 7 | Established | 2 / 2 | Gaia has measured parallaxes for over a billion stars. |
| C07-11 | 7 | Established | 2 / 3 | JWST observations use tip-of-the-red-giant-branch and carbon stars as distance indicators. |
| C07-12 | 7 | Established | 1 / 1 | A typical Type Ia supernova peaks at several billion solar luminosities. |
| C08-01 | 8 | Established | 2 / 2 | Saul Perlmutter led the Supernova Cosmology Project; Brian Schmidt led the High-z Supernova Search Team, with Adam Riess. |
| C08-02 | 8 | Established | 2 / 2 | More than 50 distant supernovae were found to be fainter than expected, indicating accelerating expansion. |
| C08-03 | 8 | Established | 1 / 1 | The High-z team published in 1998 using 16 high-redshift and 34 nearby supernovae. |
| C08-04 | 8 | Established | 1 / 1 | The Supernova Cosmology Project analysed 42 high-redshift supernovae (published 1999). |
| C08-05 | 8 | Established | 2 / 2 | The 2011 Nobel Prize in Physics went half to Perlmutter and half jointly to Schmidt and Riess. |
| C08-06 | 8 | Established | 4 / 6 | Science magazine named the accelerating universe its Breakthrough of the Year for 1998. |
| C08-07 | 8 | Established within model | 3 / 3 | Hubble observations of very distant supernovae showed the expansion was decelerating before it began to accelerate, roughly 5-6 billion years ago. |
| C08-08 | 8 | Established | 2 / 2 | Baryon acoustic oscillations were detected in the galaxy distribution in 2005. |
| C08-08b | 8 | Established | 1 / 1 | Riess et al found distances 10 to 15 percent farther than expected in a low-density universe. |
| C08-09 | 8 | Established | 2 / 2 | BOOMERanG showed the universe is close to spatially flat (2000). |
| C08-10 | 8 | Established | 3 / 3 | The High-z Supernova Search Team formed in 1994 under Schmidt and Suntzeff. |
| C08-11 | 8 | Established | 2 / 2 | The Supernova Cosmology Project began in 1988 at Berkeley. |
| C08-12 | 8 | Minority, contested | 2 / 2 | A 2025-2026 study argues progenitor-age corrections weaken the supernova case for acceleration (contested). |
| C09-01 | 9 | Established history | 2 / 2 | Einstein added a cosmological constant to his equations in 1917 to permit a static universe. |
| C09-02 | 9 | Open problem | 2 / 2 | Quantum estimates of vacuum energy exceed the observed value by many tens of orders of magnitude (often quoted as up to 120). |
| C09-03 | 9 | Established history; interpretation debated | 2 / 3 | Steven Weinberg in 1987 used anthropic reasoning to bound the cosmological constant. |
| C09-04 | 9 | Hypothesis | 2 / 3 | Quintessence models treat dark energy as a changing field. |
| C09-05 | 9 | Hint, not a discovery | 2 / 4 | DESI's second data release (March 2025) used more than 14 million galaxies and quasars and found hints that dark energy may evolve, at 2.8 to 4.2 sigma depending on supernova data. |
| C09-06 | 9 | Current debate | 2 / 3 | A recalibrated Dark Energy Survey supernova sample reduced the preference for evolving dark energy from 4.2 to about 3.2 sigma. |
| C09-07 | 9 | Established announcement | 1 / 3 | DESI completed its planned five-year survey in April 2026 with more than 47 million galaxies and quasars; full-sample dark energy results are expected in 2027. |
| C09-08 | 9 | Established | 1 / 2 | Acceleration requires w below -1/3 (follows from the Friedmann acceleration equation, in which acceleration is proportional to -(1+3w) times density). |
| C09-09 | 9 | Established | 2 / 2 | GW170817 showed gravitational waves travel at essentially light speed, ruling out many modified gravity models. |
| C09-10 | 9 | Established | 2 / 2 | DESI uses 5,000 robotic positioners on the Mayall telescope at Kitt Peak. |
| C09-11 | 9 | Hypothesis | 2 / 2 | Ratra and Peebles (1988) explored a rolling scalar field model of dark energy. |
| C09-12 | 9 | Speculative | 2 / 2 | The Big Rip is a hypothetical fate under phantom dark energy. |
| C10-01 | 10 | Established | 2 / 3 | A 1986 redshift slice by de Lapparent, Geller and Huchra showed galaxies arranged around voids on bubble-like surfaces. |
| C10-02 | 10 | Established | 2 / 2 | The CfA2 Great Wall was reported in 1989 by Geller and Huchra. |
| C10-03 | 10 | Established | 1 / 2 | The Bootes void was discovered in 1981 by Kirshner and colleagues; it spans a few hundred million light-years. |
| C10-04 | 10 | Established | 2 / 3 | The 2005 Millennium Simulation followed about 10 billion particles. |
| C10-05 | 10 | Established definition | 3 / 3 | In 2014 Tully and colleagues defined the Laniakea supercluster, home of the Milky Way. |
| C10-06 | 10 | Established | 3 / 3 | The Sloan Digital Sky Survey has mapped millions of galaxies and quasars in three dimensions. |
| C10-07 | 10 | Established | 3 / 3 | Astronomers have imaged faint gas filaments of the cosmic web directly, including with the MUSE instrument. |
| C10-08 | 10 | Established | 1 / 1 | The Sloan Great Wall was reported in 2003 from SDSS data. |
| C10-09 | 10 | Established | 1 / 2 | The 2dF Galaxy Redshift Survey measured more than 200,000 redshifts. |
| C10-10 | 10 | Established | 1 / 1 | Laniakea means immense heaven and spans about 500 million light-years. |
| C10-11 | 10 | Established | 3 / 3 | Zel'dovich (1970) showed collapse forms sheet-like structures first. |
| C10-12 | 10 | Established | 3 / 3 | The term cosmic web was popularised by Bond, Kofman and Pogosyan (1996). |
| C10-13 | 10 | Established | 2 / 3 | Fast radio bursts trace ordinary matter between galaxies. |
| C10-14 | 10 | Established | 1 / 2 | IllustrisTNG simulations include gas physics, magnetic fields and feedback. |
| C11-01 | 11 | Established | 3 / 3 | Roman launched on 30 August 2026 on a SpaceX Falcon Heavy from Kennedy Space Center. |
| C11-02 | 11 | Established | 3 / 3 | Roman has a 2.4 metre primary mirror, the same size as Hubble's. |
| C11-03 | 11 | Established | 2 / 2 | The Wide Field Instrument is a roughly 300-megapixel (288 million science pixels) infrared camera with a field of view at least 100 times Hubble's. |
| C11-04 | 11 | Planned | 1 / 3 | The High-Latitude Wide-Area Survey covers more than 5,000 square degrees, about 12% of the sky, in just under a year and a half. |
| C11-05 | 11 | Planned | 1 / 1 | The High-Latitude Time-Domain Survey's main part revisits about 18 square degrees every five days for two years. |
| C11-06 | 11 | Planned | 1 / 1 | The Galactic Bulge Time-Domain Survey watches six fields totalling about 1.7 square degrees every 12 minutes during its observing seasons. |
| C11-07 | 11 | Expectation | 2 / 2 | Roman is expected to find tens of thousands of Type Ia supernovae. |
| C11-08 | 11 | Established plan | 1 / 1 | Roman's primary mission is five years, with a possible extension. |
| C11-09 | 11 | Established policy | 2 / 2 | All Roman data will be public with no proprietary period. |
| C11-10 | 11 | Established | 2 / 2 | Nancy Grace Roman (1925-2018) was NASA's first chief of astronomy, often called the mother of Hubble. |
| C11-11 | 11 | Established | 2 / 2 | The observatory entered its science commissioning phase in October 2026 and its instruments were aligned by 13 November. |
| C11-12 | 11 | Scheduled as of 28 Nov 2026 | 1 / 1 | NASA plans to release Roman's first images on 7 December 2026. |
| C11-13 | 11 | Established plan | 2 / 2 | The Coronagraph Instrument is a technology demonstration for imaging faint planets next to stars. |
| C11-14 | 11 | Planned goal | 1 / 1 | Roman's wide-area survey aims to study dark energy with weak lensing and galaxy clustering far more precisely than before. |
| C11-15 | 11 | Planned orbit; arrival not yet announced | 2 / 2 | Roman orbits the Sun-Earth L2 point about 1.5 million km (930,000 miles) from Earth. |
| C11-16 | 11 | Established | 2 / 2 | The 2010 decadal survey ranked a wide-field infrared survey telescope as top large space priority. |
| C11-17 | 11 | Established | 1 / 2 | NASA received a 2.4 m telescope assembly from another US agency (NRO), changing the design. |
| C11-18 | 11 | Established | 1 / 3 | The mission was named for Roman in May 2020. |
| C11-19 | 11 | Established | 1 / 2 | The first course correction saved fuel expected to more than double the potential lifetime. |
| C11-20 | 11 | Expectation | 2 / 2 | Roman's data volume is expected to be the highest of any NASA astrophysics mission so far. |
| C11-21 | 11 | Expectation | 1 / 1 | Roman's Galactic Bulge survey is expected to find many planets and isolated black holes. |
| C12-01 | 12 | Established | 2 / 3 | Rubin Observatory began its ten-year Legacy Survey of Space and Time on 30 June 2026. |
| C12-02 | 12 | Established | 2 / 3 | Euclid was launched in July 2023 to survey about a third of the sky. |
| C12-03 | 12 | Current result | 1 / 1 | In flat standard cosmology, Dark Energy Survey Year 6 results agree broadly with the microwave background, with a mild difference in clumpiness. |
| C12-04 | 12 | Established | 2 / 2 | SPHEREx launched in March 2025 to map the whole sky in infrared colours. |
| C12-05 | 12 | Planned | 2 / 2 | The LISA mission is planned for launch in the mid-2030s. |
| C12-06 | 12 | Under study | 2 / 3 | JWST found more bright early galaxies than many models predicted. |
| C12-07 | 12 | Scheduled | 2 / 3 | The full Euclid DR1 is scheduled for mid-2027. |
| C12-08 | 12 | Model prediction | 2 / 2 | In an accelerating universe, light now emitted by sufficiently distant galaxies will never reach us. |