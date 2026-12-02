legal<-read.csv('data/legal_review_long.csv',check.names=FALSE,fileEncoding='UTF-8',na.strings='')
dictionary<-read.csv('data/legal_indicator_dictionary.csv',fileEncoding='UTF-8')
stopifnot(nrow(legal)==24*8,length(unique(legal$jurisdiction_id))==24,length(unique(legal$dimension))==4)
stopifnot(all(is.na(legal$documented_value)|legal$documented_value==1),
 all(legal$complete_2023_amendment_chain_verified==0),all(legal$complete_2022_amendment_chain_verified==0))
wide<-reshape(legal[c('jurisdiction_id','jurisdiction','indicator','evidence_status')],idvar=c('jurisdiction_id','jurisdiction'),timevar='indicator',direction='wide')
names(wide)<-sub('^evidence_status\\.','',names(wide));wide<-wide[order(wide$jurisdiction_id),]
write.csv(wide,'outputs/legal/01_24_jurisdiction_matrix.csv',row.names=FALSE,fileEncoding='UTF-8')
summary_legal<-do.call(rbind,lapply(unique(legal$indicator),function(v){
 z<-legal[legal$indicator==v,]
 data.frame(indicator=v,dimension=z$dimension[1],documented_in_reviewed_text=sum(z$evidence_status=='Documented_in_reviewed_text'),
 unresolved=sum(z$evidence_status=='Unresolved'),verified_absent=0,fully_verified_2023=0)
}))
write.csv(summary_legal,'outputs/legal/02_evidence_coverage.csv',row.names=FALSE)
bridge<-data.frame(dimension=c('Access and Stability','Progress and Recognition','Merit and Performance','Conditions and Training'),
 formal_rule_question=c('Who can enter and obtain protected status?','Can teachers progress in classroom roles and receive recognition?','How is appraisal used in advancement?','What training and substitution provisions exist?'),
 observed_measure=c('RA interim share of filled public primary posts','PISA principal-reported promotion and public recognition consequences','PISA evaluation-consequence items and school support predictors','RA vacancy share and earlier training-gap and feedback models'),
 scope_limit=c('Posts, not people or individual entry-to-tenure transitions','Not actual promotions, salaries or verified classroom-career participation','Reported evaluation impact, not individual teaching effectiveness','Annual snapshot vacancy, not absence days or substitute response times'),
 unresolved_link=c('Survey-date provincial eligibility and appointment rules not fully verified','Only explicit classroom-career wording found is documented; absence elsewhere unproven','Formal annual appraisal is not equivalent to effective merit-based progression','No harmonized province-year rule exposure or longitudinal policy design'),
 model_decision=c('Forecast aggregate interim shares using past RA observations','Fit descriptive promotion and recognition logits within PISA','Use school-held-out validation; do not call it causal appraisal impact','Forecast vacancy shares; retain earlier training models as complementary evidence'))
write.csv(bridge,'outputs/legal/03_rules_practice_linkage.csv',row.names=FALSE)
feasibility<-data.frame(candidate=c('Cross-province effect of classroom-career rule','Causal effect of appraisal rule on promotion','RA next-year interim/vacancy share','PISA evaluation-promotion/recognition linkage'),
 decision=c('Not estimated','Not estimated','Estimated with rolling-year validation','Estimated with held-out-school validation'),
 reason=c('No harmonized survey-date binary exposure. Unresolved clauses cannot be coded zero.','Individual promotions and harmonized rule exposure are unavailable.','Province-year aggregates support honest lagged forecasts without stable school-ID assumptions.','Questionnaire items measure reported consequences and permit within-survey associations.'))
write.csv(feasibility,'outputs/legal/04_model_feasibility.csv',row.names=FALSE)
png('outputs/legal/figure_5_legal_evidence_coverage.png',width=2000,height=1200,res=160)
par(mar=c(12,5,4,1));z<-summary_legal
barplot(t(as.matrix(z[c('documented_in_reviewed_text','unresolved')])),beside=FALSE,
 names.arg=c('Entry\ncredentials','Employment\nstability','Classroom\ncareer path','Seniority\npay','Annual\nappraisal','Appraisal for\npromotion','Training\nsupport','Substitution\nprocedure'),
 col=c('#708DA5','#DFE4EA'),ylab='Jurisdictions',ylim=c(0,30),main='Coverage of the reviewed statutory evidence',cex.names=.85)
legend('topright',legend=c('Documented in reviewed text','Unresolved'),fill=c('#708DA5','#DFE4EA'),bty='n',cex=.85)
mtext('Evidence availability, not policy quality or prevalence of effective 2023 rules.',side=1,line=7.5,cex=.85)
mtext('Unknown is not absence. Complete survey-date amendment chains remain unverified.',side=1,line=9,cex=.85);dev.off()
print(summary_legal)
