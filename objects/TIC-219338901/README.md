# TIC 219338901 · Two eclipses, one orbit / 두 식과 하나의 궤도

[Planet Hunters TESS volunteers](https://www.zooniverse.org/projects/nora-dot-eisner/planet-hunters-tess/talk/subjects/28432713) suggested an eclipsing binary in 2018 and [linked a second segment](https://www.zooniverse.org/projects/nora-dot-eisner/planet-hunters-tess/talk/subjects/28432715). The [NASA search tables](tce_inventory.csv) contain two Sector 1 signals. Missing the middle primary eclipse left the two observed primaries 23.55 days apart.

![TESS profiles and timing](fit.png)

[Light loss checks](checks.csv) cover 18 primaries and 17 secondaries in S1, 28, 68, 95, 96 and 102–105. [All timings](timing_all.csv) retain a secondary at the fit boundary in S104. The [34-event fit](timing.csv) omits it. Primary minimum occurs at BTJD 1327.769084 + 11.7752966 × cycle. Secondary phase is 0.433876. [Fits](models.csv) suggest eccentricity 0.109 and radius ratio 0.340. [Difference positions](positions.csv) cannot exclude unresolved neighbors.

![Gaia photometry compared with both age hypotheses](gaia_epoch.png)

[Gaia DR4](../../surveys/Gaia/README.md) independently samples the predicted secondary. [Depths](gaia_depth.csv) in G and RP favor the older of [two example models](dr4_compare.csv). BP instead brightens. Five G points in eclipse across four cycles constrain the fit. [Sensitivity tests](gaia_sensitivity.csv) span 2.85–3.01% in G. [Conditional mass trials](gaia_mass_grid.csv) do not include all model uncertainties.

9개 구역의 주식·부식을 11.77530일 궤도로 설명했습니다. 50억 년을 가정한 모형에서 주성과 반성은 태양 질량의 0.539배와 0.146배입니다. 나이는 확정되지 않았고 개별 시선속도는 51건 모두 미산출입니다. G 대역 감소와 함께 청색 대역의 불일치도 남겨 두었습니다. 최초 발견이나 동역학적 질량 확정을 주장하지 않습니다.

[VSX review packet](vsx/README.md) · [VSX 제출 전 검토표](vsx/README.ko.md) · Prepared, not submitted.
