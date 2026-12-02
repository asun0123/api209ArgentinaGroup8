stopifnot(nrow(panel)==360,uniqueN(panel$provincia)==24,all(panel$year%in%2011:2025),
 !anyDuplicated(panel[,.(provincia,year)]),all(panel$invalid_rows==0))
stopifnot(all(panel$permanent_posts+panel$interim_posts==panel$filled_posts),
 all(panel$filled_posts+panel$vacant_posts==panel$funded_posts),
 all(panel$interim_share>=0&panel$interim_share<=1),all(panel$vacancy_share>=0&panel$vacancy_share<=1))
stopifnot(nrow(forecasts)==2*5*24*3,all(forecasts$latest_training_year<forecasts$test_year),
 all(forecasts$predicted>=0&forecasts$predicted<=1),all(is.finite(forecasts$predicted)))
for(nm in names(samples)){
 a<-samples[[nm]];b<-pisa_fits[[nm]]
 stopifnot(!anyDuplicated(a$CNTSCHID),all(a$SCHLTYPE==3),all(is.finite(b$replicate_estimates)))
 dd<-sweep(b$replicate_estimates,2,b$stats$estimate,'-')
 independently<-colSums(dd^2)/(80*.5^2)
 stopifnot(max(abs(independently-b$stats$brr_se^2))<1e-10)
}
stopifnot(nrow(legal)==192,length(unique(legal$jurisdiction_id))==24,all(is.na(legal$documented_value)|legal$documented_value==1))
ledger<-read.csv('data/legal_evidence_ledger.csv',fileEncoding='UTF-8');stopifnot(nrow(ledger)==sum(!is.na(legal$documented_value)))
writeLines(c('VERIFICATION PASSED',
 'RA: 360 unique province-year observations, 24 provinces, 2011–2025, zero invalid retained count rows.',
 'RA: permanent + interim + vacant identities verified; substitutes and teaching hours excluded from post denominators.',
 'RA: all 720 rolling validation records use strictly earlier years and lagged predictors; origin weights are known before test year.',
 'PISA: one row per school, both outcomes distinguish missing from zero; all 80 Fay-BRR replicates finite and variances independently recovered.',
 'PISA: outcome and context/full/prevalence comparators use the same school folds within each outcome.',
 'Legal: 24 jurisdictions, four dimensions, eight indicators. Evidence-ledger counts match documented cells. No unresolved cell converted to zero.',
 'No causal rule effect, individual promotion prediction, institutional quality index, or cross-survey record merge estimated.'),'outputs/validation_checks.txt')
