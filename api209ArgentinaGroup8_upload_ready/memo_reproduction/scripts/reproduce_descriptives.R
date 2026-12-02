# Run from the memo_reproduction directory. Base R only; uses provincial aggregates.
dir.create('outputs',showWarnings=FALSE)
root <- 'Teacher_Career_System_Diagnostics'
p <- read.csv(file.path(root,'data/ra_province_primary_panel.csv'),check.names=FALSE)
stopifnot(nrow(p)==360, length(unique(p$provincia))==24,
          !anyDuplicated(p[c('provincia','year')]),
          all(p$filled_posts==p$permanent_posts+p$interim_posts))
z <- aggregate(p[c('permanent_posts','interim_posts','filled_posts')],by=list(year=p$year),FUN=sum)
z$interim_share <- z$interim_posts/z$filled_posts
stopifnot(abs(z$interim_share[z$year==2011]-.266)<.002,
          abs(z$interim_share[z$year==2025]-.387)<.002)
write.csv(z,'outputs/memo_interim_post_trend.csv',row.names=FALSE)
legal <- read.csv(file.path(root,'data/legal_review_long.csv'),check.names=FALSE)
coverage <- aggregate(as.integer(legal$evidence_status=='Documented_in_reviewed_text'),
                      by=list(indicator=legal$indicator),FUN=sum)
names(coverage)[2] <- 'documented'
coverage$unresolved <- 24-coverage$documented
stopifnot(nrow(legal)==192,coverage$documented[coverage$indicator=='annual_appraisal_clause']==22)
write.csv(coverage,'outputs/memo_legal_evidence_coverage.csv',row.names=FALSE)
pisa <- read.csv(file.path(root,'outputs/pisa/06_common_sample_evaluation_consequences.csv'))
write.csv(pisa,'outputs/memo_pisa_appraisal_consequences.csv',row.names=FALSE)
print(z[z$year%in%c(2011,2025),]);print(coverage);print(pisa)
cat('Aggregate checks passed. PISA table is a supplied output snapshot; regenerate it from raw PISA with the diagnostics pipeline.\n')
