# Fact-Check Report

Video: The Entire History of the Universe While You Sleep

## Method

1. Claims used in the script were recorded in `claims.json` with candidate sources (NASA, ESA, observatories, journals, arXiv, universities; Wikipedia only as secondary corroboration).
2. `_pipeline/verify_sources.py` fetched each page and recorded a passage only when it contained all required terms.
3. Passages for nuanced or recent claims were read and the script was corrected where they disagreed.

**Limits:** automated passage matching confirms that supporting text exists on the page, not that every nuance of a sentence is proven. No external scientist has reviewed the film.

## Result

- Claims tracked: **47**
- Supported by two or more retrieved sources: **16**
- Supported by one retrieved source: **28**
- Without a retrieved supporting source: **3**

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
| U01-01 | Age of the universe about 13.8 billion years (Planck 2018: 13.787 Gyr). | https://www.esa.int/Science_Exploration/Space_Science/Planck/Planck_reveals_an_almost_perfect_Universe |
| U01-02 | The observable universe is about 93 billion light-years across. | https://en.wikipedia.org/wiki/Observable_universe |
| U01-03 | Light from the Sun takes about 8 minutes; from the Moon about 1.3 seconds. | https://en.wikipedia.org/wiki/Speed_of_light |
| U02-01 | Leavitt found the Cepheid period-luminosity relation (1908/1912). | https://en.wikipedia.org/wiki/Henrietta_Swan_Leavitt |
| U02-02 | Hubble (1929) found galaxy recession velocity increases with distance; Lemaitre (1927) derived it earlier. | https://en.wikipedia.org/wiki/Hubble%27s_law |
| U02-03 | Planck 2018: H0 = 67.4 +/- 0.5 km/s/Mpc. | https://arxiv.org/abs/1807.06209 |
| U04-02 | BICEP2 2014 claim was explained by galactic dust (BICEP2/Keck/Planck joint analysis). | https://arxiv.org/abs/1502.00612 |
| U05-01 | Sakharov conditions (1967) for matter-antimatter asymmetry; the asymmetry is unexplained. | https://en.wikipedia.org/wiki/Baryon_asymmetry |
| U06-01 | Big Bang nucleosynthesis makes about 24-25% helium by mass; lithium problem unresolved. | https://en.wikipedia.org/wiki/Big_Bang_nucleosynthesis |
| U08-01 | Zwicky 1933 and Rubin-Ford 1970s: evidence for dark matter; Bullet Cluster lensing (Clowe 2006). | https://arxiv.org/abs/astro-ph/0608407 |
| U08-02 | EDGES reported an unexpected 21 cm absorption in 2018, not confirmed by SARAS 3. | https://en.wikipedia.org/wiki/EDGES |
| U09-02 | Reionisation largely complete by about one billion years after the Big Bang. | https://en.wikipedia.org/wiki/Reionization |
| U11-01 | EHT imaged M87* (2019) and Sgr A* (2022); Genzel and Ghez Nobel 2020. | https://www.nobelprize.org/prizes/physics/2020/press-release/ |
| U13-01 | Chandrasekhar limit about 1.4 solar masses (1930). | https://en.wikipedia.org/wiki/Chandrasekhar_limit |
| U15-01 | Gaia-Enceladus-Sausage merger 8-11 Gyr ago (Helmi 2018; Belokurov 2018). | https://arxiv.org/abs/1806.06038 |
| U15-02 | Sun is about 8 kpc (26,000 ly) from the galactic centre; orbital period about 230 Myr. | https://en.wikipedia.org/wiki/Milky_Way |
| U16-01 | Oldest solids (CAIs) date to 4.567 billion years. | https://en.wikipedia.org/wiki/Age_of_the_Earth |
| U16-02 | PDS 70 b imaged forming in its disc (2018). | https://www.eso.org/public/news/eso1821/ |
| U17-02 | New Horizons flew past Pluto (2015) and Arrokoth (2019). | https://science.nasa.gov/mission/new-horizons/ |
| U18-01 | Jack Hills zircons up to about 4.4 billion years old (Wilde 2001; Valley 2014). | https://en.wikipedia.org/wiki/Jack_Hills |
| U19-01 | Miller-Urey experiment 1953; OSIRIS-REx Bennu samples contain amino acids. | https://en.wikipedia.org/wiki/Miller%E2%80%93Urey_experiment |
| U19-02 | Oldest stromatolites about 3.5 billion years (Pilbara). | https://en.wikipedia.org/wiki/Stromatolite |
| U20-01 | Great Oxidation Event about 2.4 billion years ago. | https://en.wikipedia.org/wiki/Great_Oxidation_Event |
| U21-01 | Oldest Homo sapiens fossils at Jebel Irhoud about 300,000 years (Hublin 2017). | https://en.wikipedia.org/wiki/Jebel_Irhoud |
| U21-02 | Svante Paabo Nobel Prize 2022 for ancient DNA and Denisovans. | https://www.nobelprize.org/prizes/medicine/2022/press-release/ |
| U22-01 | DESI DR2 (2025): preference for evolving dark energy of 2.8-4.2 sigma. | https://arxiv.org/abs/2503.14738 |
| U22-02 | Roman Space Telescope launched 30 Aug 2026; Rubin LSST began 2026. | https://science.nasa.gov/mission/roman-space-telescope/ |
| U23-02 | Milky Way-Andromeda merger in about 4-5 Gyr is not certain (Sawala 2025: about 50% within 10 Gyr). | https://science.nasa.gov/missions/hubble/nasas-hubble-shows-milky-way-is-destined-for-head-on-collision/ |

## Claims without retrieved support

- U05-02: Standard model composition: about 5% ordinary matter, 27% dark matter, 68% dark energy.
- U07-01: Recombination at about 380,000 years; CMB temperature now 2.725 K.
- U10-01: Webb first deep field (SMACS 0723) released 12 July 2022.

## Statements presented in the film as uncertain, contested or speculative

| ID | Claim | Status in film |
|---|---|---|
| U01-02 | The observable universe is about 93 billion light-years across. | Model-based (standard cosmology) |
| U04-01 | Guth proposed inflation in 1981; Planck gives spectral index n_s = 0.965 +/- 0.004. | Model-based (standard cosmology) |
| U05-01 | Sakharov conditions (1967) for matter-antimatter asymmetry; the asymmetry is unexplained. | Hypothesis / debated |
| U05-02 | Standard model composition: about 5% ordinary matter, 27% dark matter, 68% dark energy. | Model-based (standard cosmology) |
| U06-01 | Big Bang nucleosynthesis makes about 24-25% helium by mass; lithium problem unresolved. | Model-based (standard cosmology) |
| U08-02 | EDGES reported an unexpected 21 cm absorption in 2018, not confirmed by SARAS 3. | Hypothesis / debated |
| U09-02 | Reionisation largely complete by about one billion years after the Big Bang. | Model-based (standard cosmology) |
| U22-01 | DESI DR2 (2025): preference for evolving dark energy of 2.8-4.2 sigma. | Hypothesis / debated |
| U23-01 | Sun brightens about 10% per billion years; red giant in about 5 billion years. | Model-based (standard cosmology) |
| U23-02 | Milky Way-Andromeda merger in about 4-5 Gyr is not certain (Sawala 2025: about 50% within 10 Gyr). | Hypothesis / debated |
| U24-01 | Hawking radiation (1974); Penrose Nobel 2020. | Model-based (standard cosmology) |

## All claims

| ID | Ch | Status | Sources supporting / checked | Claim |
|---|---|---|---|---|
| U01-01 | 1 | Established | 1 / 2 | Age of the universe about 13.8 billion years (Planck 2018: 13.787 Gyr). |
| U01-02 | 1 | Model-based (standard cosmology) | 1 / 2 | The observable universe is about 93 billion light-years across. |
| U01-03 | 1 | Established | 1 / 1 | Light from the Sun takes about 8 minutes; from the Moon about 1.3 seconds. |
| U02-01 | 2 | Established | 1 / 1 | Leavitt found the Cepheid period-luminosity relation (1908/1912). |
| U02-02 | 2 | Established | 1 / 1 | Hubble (1929) found galaxy recession velocity increases with distance; Lemaitre (1927) derived it earlier. |
| U02-03 | 2 | Established | 1 / 1 | Planck 2018: H0 = 67.4 +/- 0.5 km/s/Mpc. |
| U02-04 | 2 | Established | 2 / 2 | SH0ES local measurement of H0 near 73 km/s/Mpc; tension with the early universe value. |
| U03-01 | 3 | Established | 2 / 2 | Penzias and Wilson discovered the microwave background in 1965. |
| U03-02 | 3 | Established | 2 / 2 | Higgs boson discovery announced in 2012 at CERN. |
| U04-01 | 4 | Model-based (standard cosmology) | 2 / 2 | Guth proposed inflation in 1981; Planck gives spectral index n_s = 0.965 +/- 0.004. |
| U04-02 | 4 | Established | 1 / 1 | BICEP2 2014 claim was explained by galactic dust (BICEP2/Keck/Planck joint analysis). |
| U05-01 | 5 | Hypothesis / debated | 1 / 2 | Sakharov conditions (1967) for matter-antimatter asymmetry; the asymmetry is unexplained. |
| U05-02 | 5 | Model-based (standard cosmology) | 0 / 2 | Standard model composition: about 5% ordinary matter, 27% dark matter, 68% dark energy. |
| U06-01 | 6 | Model-based (standard cosmology) | 1 / 2 | Big Bang nucleosynthesis makes about 24-25% helium by mass; lithium problem unresolved. |
| U07-01 | 7 | Established | 0 / 2 | Recombination at about 380,000 years; CMB temperature now 2.725 K. |
| U07-02 | 7 | Established | 2 / 2 | COBE (1992) measured a blackbody spectrum; Mather and Smoot Nobel Prize 2006. |
| U08-01 | 8 | Established | 1 / 1 | Zwicky 1933 and Rubin-Ford 1970s: evidence for dark matter; Bullet Cluster lensing (Clowe 2006). |
| U08-02 | 8 | Hypothesis / debated | 1 / 1 | EDGES reported an unexpected 21 cm absorption in 2018, not confirmed by SARAS 3. |
| U09-01 | 9 | Established | 2 / 2 | JADES-GS-z14-0 at z about 14.3, with oxygen detected (ALMA); about 290 Myr after the Big Bang. |
| U09-02 | 9 | Model-based (standard cosmology) | 1 / 1 | Reionisation largely complete by about one billion years after the Big Bang. |
| U10-01 | 10 | Established | 0 / 2 | Webb first deep field (SMACS 0723) released 12 July 2022. |
| U11-01 | 11 | Established | 1 / 2 | EHT imaged M87* (2019) and Sgr A* (2022); Genzel and Ghez Nobel 2020. |
| U11-02 | 11 | Established | 2 / 2 | LIGO first detected gravitational waves in September 2015 (GW150914); Nobel 2017. |
| U12-01 | 12 | Established | 2 / 2 | Great Wall discovered 1989; DESI and Euclid map the large-scale structure. |
| U12-02 | 12 | Established | 2 / 2 | Accelerating expansion discovered 1998 by two supernova teams; Nobel 2011. |
| U13-01 | 13 | Established | 1 / 1 | Chandrasekhar limit about 1.4 solar masses (1930). |
| U13-02 | 13 | Established | 2 / 2 | SN 1987A neutrinos were detected (Kamiokande-II, IMB). |
| U14-01 | 14 | Established | 2 / 2 | B2FH (1957) described stellar nucleosynthesis; Fowler Nobel 1983. |
| U14-02 | 14 | Established | 2 / 2 | GW170817 kilonova showed r-process heavy elements. |
| U15-01 | 15 | Established | 1 / 2 | Gaia-Enceladus-Sausage merger 8-11 Gyr ago (Helmi 2018; Belokurov 2018). |
| U15-02 | 15 | Established | 1 / 1 | Sun is about 8 kpc (26,000 ly) from the galactic centre; orbital period about 230 Myr. |
| U16-01 | 16 | Established | 1 / 2 | Oldest solids (CAIs) date to 4.567 billion years. |
| U16-02 | 16 | Established | 1 / 2 | PDS 70 b imaged forming in its disc (2018). |
| U17-01 | 17 | Established | 2 / 2 | More than 6,000 confirmed exoplanets; first around a Sun-like star in 1995 (Mayor and Queloz; Nobel 2019). |
| U17-02 | 17 | Established | 1 / 1 | New Horizons flew past Pluto (2015) and Arrokoth (2019). |
| U18-01 | 18 | Established | 1 / 2 | Jack Hills zircons up to about 4.4 billion years old (Wilde 2001; Valley 2014). |
| U19-01 | 19 | Established | 1 / 2 | Miller-Urey experiment 1953; OSIRIS-REx Bennu samples contain amino acids. |
| U19-02 | 19 | Established | 1 / 1 | Oldest stromatolites about 3.5 billion years (Pilbara). |
| U20-01 | 20 | Established | 1 / 1 | Great Oxidation Event about 2.4 billion years ago. |
| U20-02 | 20 | Established | 2 / 2 | Chicxulub impact 66 million years ago; end-Permian extinction about 252 million years ago. |
| U21-01 | 21 | Established | 1 / 1 | Oldest Homo sapiens fossils at Jebel Irhoud about 300,000 years (Hublin 2017). |
| U21-02 | 21 | Established | 1 / 1 | Svante Paabo Nobel Prize 2022 for ancient DNA and Denisovans. |
| U22-01 | 22 | Hypothesis / debated | 1 / 1 | DESI DR2 (2025): preference for evolving dark energy of 2.8-4.2 sigma. |
| U22-02 | 22 | Established | 1 / 2 | Roman Space Telescope launched 30 Aug 2026; Rubin LSST began 2026. |
| U23-01 | 23 | Model-based (standard cosmology) | 2 / 2 | Sun brightens about 10% per billion years; red giant in about 5 billion years. |
| U23-02 | 23 | Hypothesis / debated | 1 / 2 | Milky Way-Andromeda merger in about 4-5 Gyr is not certain (Sawala 2025: about 50% within 10 Gyr). |
| U24-01 | 24 | Model-based (standard cosmology) | 2 / 2 | Hawking radiation (1974); Penrose Nobel 2020. |