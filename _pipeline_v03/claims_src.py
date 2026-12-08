"""Key claims in the History of the Universe script, with candidate sources and required patterns. Writes Research/claims.json."""
import json

from common import RESEARCH

NA, NP, ES, AR = "https://www.nobelprize.org/prizes/physics/", "https://science.nasa.gov/", "https://www.esa.int/", "https://arxiv.org/abs/"
C = []


def c(ch, claim, status, urls, keys):
    C.append({"id": f"U{ch:02d}-{sum(1 for x in C if x['ch'] == ch) + 1:02d}", "ch": ch, "claim": claim, "status": status, "urls": urls, "keys": keys})


E, M, H, S = "Established", "Model-based (standard cosmology)", "Hypothesis / debated", "Speculation"
c(1, "Age of the universe about 13.8 billion years (Planck 2018: 13.787 Gyr).", E, [AR + "1807.06209", ES + "Science_Exploration/Space_Science/Planck/Planck_reveals_an_almost_perfect_Universe"], [r"13\.8", r"(billion|Gyr)"])
c(1, "The observable universe is about 93 billion light-years across.", M, [NP + "universe/overview/", "https://en.wikipedia.org/wiki/Observable_universe"], [r"93 billion", r"light"])
c(1, "Light from the Sun takes about 8 minutes; from the Moon about 1.3 seconds.", E, ["https://en.wikipedia.org/wiki/Speed_of_light"], [r"(8 minutes|499)", r"(Sun|Earth)"])
c(2, "Leavitt found the Cepheid period-luminosity relation (1908/1912).", E, ["https://en.wikipedia.org/wiki/Henrietta_Swan_Leavitt"], [r"period", r"(luminosity|brightness)"])
c(2, "Hubble (1929) found galaxy recession velocity increases with distance; Lemaitre (1927) derived it earlier.", E, ["https://en.wikipedia.org/wiki/Hubble%27s_law"], [r"1929", r"Lema"])
c(2, "Planck 2018: H0 = 67.4 +/- 0.5 km/s/Mpc.", E, [AR + "1807.06209"], [r"67\.4", r"0\.5"])
c(2, "SH0ES local measurement of H0 near 73 km/s/Mpc; tension with the early universe value.", E, [AR + "2112.04510", AR + "2401.04773"], [r"73", r"(Hubble|H_0|H0)"])
c(3, "Penzias and Wilson discovered the microwave background in 1965.", E, [NA + "1978/summary/", NA + "1978/press-release/"], [r"(microwave|radiation)", r"(Penzias|Wilson)"])
c(3, "Higgs boson discovery announced in 2012 at CERN.", E, ["https://home.cern/science/physics/higgs-boson", NA + "2013/press-release/"], [r"2012", r"Higgs"])
c(4, "Guth proposed inflation in 1981; Planck gives spectral index n_s = 0.965 +/- 0.004.", M, [AR + "1807.06209", "https://en.wikipedia.org/wiki/Cosmic_inflation"], [r"0\.96[0-9]", r"(spectral index|n_s)"])
c(4, "BICEP2 2014 claim was explained by galactic dust (BICEP2/Keck/Planck joint analysis).", E, [AR + "1502.00612"], [r"dust", r"(B-mode|BICEP2|Planck)"])
c(5, "Sakharov conditions (1967) for matter-antimatter asymmetry; the asymmetry is unexplained.", H, ["https://en.wikipedia.org/wiki/Baryon_asymmetry", "https://home.cern/science/physics/matter-antimatter-asymmetry-problem"], [r"(Sakharov|asymmetry)", r"(matter|baryon)"])
c(5, "Standard model composition: about 5% ordinary matter, 27% dark matter, 68% dark energy.", M, ["https://science.nasa.gov/dark-matter/", ES + "Science_Exploration/Space_Science/Planck/Planck_reveals_an_almost_perfect_Universe"], [r"(68|69)", r"(27|26\.8|dark matter)"])
c(6, "Big Bang nucleosynthesis makes about 24-25% helium by mass; lithium problem unresolved.", M, ["https://en.wikipedia.org/wiki/Big_Bang_nucleosynthesis", "https://en.wikipedia.org/wiki/Cosmological_lithium_problem"], [r"(24|25)\s?%|0\.2[45]", r"(helium|lithium)"])
c(7, "Recombination at about 380,000 years; CMB temperature now 2.725 K.", E, [ES + "Science_Exploration/Space_Science/Planck/Planck_and_the_cosmic_microwave_background", "https://en.wikipedia.org/wiki/Cosmic_microwave_background"], [r"380[ ,]?000", r"(2\.7|2\.725)"])
c(7, "COBE (1992) measured a blackbody spectrum; Mather and Smoot Nobel Prize 2006.", E, [NA + "2006/press-release/", NA + "2006/summary/"], [r"(Mather|Smoot)", r"(black body|blackbody|microwave)"])
c(8, "Zwicky 1933 and Rubin-Ford 1970s: evidence for dark matter; Bullet Cluster lensing (Clowe 2006).", E, [AR + "astro-ph/0608407"], [r"(dark matter|lensing)", r"(Bullet|cluster)"])
c(8, "EDGES reported an unexpected 21 cm absorption in 2018, not confirmed by SARAS 3.", H, ["https://en.wikipedia.org/wiki/EDGES"], [r"(EDGES|21)", r"(absorption|SARAS)"])
c(9, "JADES-GS-z14-0 at z about 14.3, with oxygen detected (ALMA); about 290 Myr after the Big Bang.", E, [AR + "2405.18485", AR + "2409.20549"], [r"(14\.|z=14)", r"(JADES|galaxy)"])
c(9, "Reionisation largely complete by about one billion years after the Big Bang.", M, ["https://en.wikipedia.org/wiki/Reionization"], [r"(billion|Gyr)", r"(reioni[sz]ation)"])
c(10, "Webb first deep field (SMACS 0723) released 12 July 2022.", E, [NP + "missions/webb/", "https://esawebb.org/images/weic2207a/"], [r"(July 12|12 July|2022)", r"(SMACS|deep field)"])
c(11, "EHT imaged M87* (2019) and Sgr A* (2022); Genzel and Ghez Nobel 2020.", E, [NA + "2020/press-release/", "https://eventhorizontelescope.org/"], [r"(Genzel|Ghez|Event Horizon)", r"(black hole|supermassive)"])
c(11, "LIGO first detected gravitational waves in September 2015 (GW150914); Nobel 2017.", E, [NA + "2017/press-release/", "https://www.ligo.caltech.edu/page/press-release-gw150914"], [r"(2015|gravitational wave)", r"(black hole|LIGO)"])
c(12, "Great Wall discovered 1989; DESI and Euclid map the large-scale structure.", E, ["https://www.cosmos.esa.int/web/euclid", "https://www.desi.lbl.gov/"], [r"(Euclid|DESI)", r"(galax|dark)"])
c(12, "Accelerating expansion discovered 1998 by two supernova teams; Nobel 2011.", E, [NA + "2011/press-release/", NA + "2011/popular-information/"], [r"(accelerat|expansion)", r"(supernova)"])
c(13, "Chandrasekhar limit about 1.4 solar masses (1930).", E, ["https://en.wikipedia.org/wiki/Chandrasekhar_limit"], [r"1\.4", r"(solar mass|Sun)"])
c(13, "SN 1987A neutrinos were detected (Kamiokande-II, IMB).", E, [NA + "2002/popular-information/", "https://en.wikipedia.org/wiki/SN_1987A"], [r"(neutrino)", r"(1987|Kamiokande)"])
c(14, "B2FH (1957) described stellar nucleosynthesis; Fowler Nobel 1983.", E, [NA + "1983/summary/", NA + "1983/press-release/"], [r"(Fowler|nucle)", r"(element|stars)"])
c(14, "GW170817 kilonova showed r-process heavy elements.", E, [AR + "1710.05836", "https://www.ligo.caltech.edu/page/press-release-gw170817"], [r"(neutron star|kilonova)", r"(gravitational|merger)"])
c(15, "Gaia-Enceladus-Sausage merger 8-11 Gyr ago (Helmi 2018; Belokurov 2018).", E, [AR + "1806.06038", AR + "1805.00453"], [r"(merger|accretion|Enceladus|Sausage)", r"(Gyr|billion)"])
c(15, "Sun is about 8 kpc (26,000 ly) from the galactic centre; orbital period about 230 Myr.", E, ["https://en.wikipedia.org/wiki/Milky_Way"], [r"(26,000|27,000|8\.1|8 kpc)", r"(light-year|kpc)"])
c(16, "Oldest solids (CAIs) date to 4.567 billion years.", E, ["https://en.wikipedia.org/wiki/Age_of_the_Earth", "https://en.wikipedia.org/wiki/Calcium%E2%80%93aluminium-rich_inclusion"], [r"4\.56[0-9]", r"(billion|Ga)"])
c(16, "PDS 70 b imaged forming in its disc (2018).", E, [AR + "1807.10073", "https://www.eso.org/public/news/eso1821/"], [r"PDS ?70", r"(planet|disc|disk)"])
c(17, "More than 6,000 confirmed exoplanets; first around a Sun-like star in 1995 (Mayor and Queloz; Nobel 2019).", E, [NA + "2019/press-release/", "https://exoplanets.nasa.gov/discovery/exoplanet-catalog/"], [r"(exoplanet|51 Pegasi|Mayor)", r"(star|planet)"])
c(17, "New Horizons flew past Pluto (2015) and Arrokoth (2019).", E, ["https://science.nasa.gov/mission/new-horizons/"], [r"(Pluto|Arrokoth)", r"(2015|2019)"])
c(18, "Jack Hills zircons up to about 4.4 billion years old (Wilde 2001; Valley 2014).", E, ["https://en.wikipedia.org/wiki/Jack_Hills", AR + "1405.4570"], [r"4\.4", r"(zircon)"])
c(19, "Miller-Urey experiment 1953; OSIRIS-REx Bennu samples contain amino acids.", E, ["https://en.wikipedia.org/wiki/Miller%E2%80%93Urey_experiment", "https://www.nasa.gov/missions/osiris-rex/"], [r"(amino acid)", r"(Miller|Bennu|OSIRIS)"])
c(19, "Oldest stromatolites about 3.5 billion years (Pilbara).", E, ["https://en.wikipedia.org/wiki/Stromatolite"], [r"3\.[45]", r"(billion)"])
c(20, "Great Oxidation Event about 2.4 billion years ago.", E, ["https://en.wikipedia.org/wiki/Great_Oxidation_Event"], [r"2\.4", r"(billion)"])
c(20, "Chicxulub impact 66 million years ago; end-Permian extinction about 252 million years ago.", E, ["https://en.wikipedia.org/wiki/Chicxulub_crater", "https://en.wikipedia.org/wiki/Permian%E2%80%93Triassic_extinction_event"], [r"(66|252)", r"(million)"])
c(21, "Oldest Homo sapiens fossils at Jebel Irhoud about 300,000 years (Hublin 2017).", E, ["https://en.wikipedia.org/wiki/Jebel_Irhoud"], [r"(300,000|315)", r"(Homo sapiens|Irhoud)"])
c(21, "Svante Paabo Nobel Prize 2022 for ancient DNA and Denisovans.", E, ["https://www.nobelprize.org/prizes/medicine/2022/press-release/"], [r"(P..bo)", r"(Denisova|Neanderthal|extinct)"])
c(22, "DESI DR2 (2025): preference for evolving dark energy of 2.8-4.2 sigma.", H, [AR + "2503.14738"], [r"(2\.8|3\.8|4\.2)", r"(dark energy|sigma)"])
c(22, "Roman Space Telescope launched 30 Aug 2026; Rubin LSST began 2026.", E, [NP + "mission/roman-space-telescope/", "https://rubinobservatory.org/"], [r"(Roman|Rubin)", r"(2026|launch)"])
c(23, "Sun brightens about 10% per billion years; red giant in about 5 billion years.", M, ["https://en.wikipedia.org/wiki/Sun", "https://science.nasa.gov/sun/facts/"], [r"(5 billion|five billion|4\.5)", r"(red giant|hydrogen)"])
c(23, "Milky Way-Andromeda merger in about 4-5 Gyr is not certain (Sawala 2025: about 50% within 10 Gyr).", H, ["https://www.nature.com/articles/s41550-024-02328-2", "https://science.nasa.gov/missions/hubble/nasas-hubble-shows-milky-way-is-destined-for-head-on-collision/"], [r"(Andromeda)", r"(merge|collision)"])
c(24, "Hawking radiation (1974); Penrose Nobel 2020.", M, [NA + "2020/press-release/", "https://en.wikipedia.org/wiki/Hawking_radiation"], [r"(Penrose|Hawking)", r"(black hole|radiation)"])

if __name__ == "__main__":
    RESEARCH.mkdir(parents=True, exist_ok=True)
    json.dump(C, open(RESEARCH / "claims.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(len(C), "claims")
