outcomes<-c('promotion_link','public_recognition')
preds<-c('frequent_feedback','mentoring','workshop','community','log_school_size','school_escs')
pisa_fits<-list();samples<-list();summaries<-list();coefficients<-list();adjusted<-list();cv_all<-list();cv_summaries<-list();warnings<-list()
for(j in seq_along(outcomes)){
 target<-outcomes[j];ff<-reformulate(preds,response=target)
 eligible<-pisa_sch$public&!is.na(pisa_sch[[target]])
 dat<-pisa_sch[eligible&complete.cases(pisa_sch[c(preds,repcols_pisa,'student_weight',paste0('rep_escs_',1:80))]),]
 stopifnot(nrow(dat)>150,sum(dat[[target]])>=25,sum(1-dat[[target]])>=25)
 samples[[target]]<-dat
 message('PISA career logit with Fay-BRR: ',target,'; schools=',nrow(dat),'; events=',sum(dat[[target]]))
 ans<-brr_estimate(dat,ff,c('frequent_feedback','mentoring','workshop','community'))
 summaries[[target]]<-data.frame(outcome=target,eligible_schools=sum(eligible),analysis_schools=nrow(dat),events=sum(dat[[target]]),
  school_fraction=mean(dat[[target]]),student_exposure_fraction=weighted.mean(dat[[target]],dat$student_weight),parameters=length(coef(ans$fit)))
 tab<-ans$stats;tab$outcome<-target
 coefficients[[target]]<-tab[startsWith(tab$parameter,'coef|'),]
 adjusted[[target]]<-tab[!startsWith(tab$parameter,'coef|'),]
 val<-validate_models(dat,ff,repeats=10,seed=209880+j)
 cv<-val$performance;cv$outcome<-target;cv_all[[target]]<-cv
 cv_summaries[[target]]<-aggregate(cbind(AUC,Brier,Log_loss)~outcome+model,cv,mean)
 pisa_fits[[target]]<-ans;warnings[[target]]<-unique(c(ans$warnings,val$warnings))
}
write.csv(do.call(rbind,summaries),'outputs/pisa/01_sample_and_outcomes.csv',row.names=FALSE)
write.csv(do.call(rbind,coefficients),'outputs/pisa/02_brr_logit_coefficients.csv',row.names=FALSE)
write.csv(do.call(rbind,adjusted),'outputs/pisa/03_adjusted_probabilities.csv',row.names=FALSE)
write.csv(do.call(rbind,cv_all),'outputs/pisa/04_validation_by_repeat.csv',row.names=FALSE)
cv_pisa<-do.call(rbind,cv_summaries);write.csv(cv_pisa,'outputs/pisa/05_validation_summary.csv',row.names=FALSE)
# All seven consequences on one common outcome-response sample, distinct from model samples.
items<-c('salary_link','bonus_link','pd_link','promotion_link','public_recognition','attractive_responsibilities','school_initiatives')
common<-pisa_sch[pisa_sch$public&complete.cases(pisa_sch[items]),]
descriptive<-do.call(rbind,lapply(items,function(v){
 est<-weighted.mean(common[[v]],common$student_weight)
 draws<-sapply(1:80,function(r)weighted.mean(common[[v]],common[[repcols_pisa[r]]]))
 se<-sqrt(sum((draws-est)^2)/(80*.5^2))
 data.frame(item=v,schools=nrow(common),events=sum(common[[v]]),student_exposure_fraction=est,se=se,lower=est-1.96*se,upper=est+1.96*se)
}))
write.csv(descriptive,'outputs/pisa/06_common_sample_evaluation_consequences.csv',row.names=FALSE)
writeLines(unique(unlist(warnings)),'outputs/pisa/model_warnings.txt')
saveRDS(pisa_fits,'outputs/pisa/fitted_models.rds')
png('outputs/pisa/figure_3_evaluation_consequences.png',width=1900,height=1100,res=160)
par(mar=c(11,5,4,1));z<-descriptive
bp<-barplot(100*z$student_exposure_fraction,names.arg=c('Salary','Bonus','Professional\ndevelopment','Promotion\nopportunities','Public\nrecognition','Attractive\nresponsibilities','School\ninitiatives'),cex.names=.8,col='#708DA5',ylim=c(0,100),ylab='Student exposure (%)',main='Reported consequences of teacher evaluation')
arrows(bp,100*z$lower,bp,100*z$upper,angle=90,code=3,length=.035)
text(bp,100*z$upper,sprintf('%.1f%%',100*z$student_exposure_fraction),pos=3,cex=.8)
mtext('Moderate or large principal-reported impact. Common public-school response sample.',side=1,line=7,cex=.8)
mtext('Measures reported consequences, not verified promotion, pay increases, or teacher effectiveness.',side=1,line=8.5,cex=.8);dev.off()
png('outputs/pisa/figure_4_career_model_validation.png',width=1800,height=1000,res=150)
par(mfrow=c(1,2),mar=c(8,5,4,1))
for(tg in outcomes){
 zz<-cv_pisa[cv_pisa$outcome==tg,];zz<-zz[match(c('Prevalence_baseline','Context_only','Full_logit'),zz$model),]
 bp<-barplot(zz$Brier,names.arg=c('Baseline','Context','Full logit'),col=c('#B6C2CB','#708DA5','#BFA16D'),ylab='Held-out Brier score (lower is better)',ylim=c(0,max(zz$Brier)*1.2),main=if(tg=='promotion_link')'Evaluation–promotion linkage' else 'Evaluation–recognition linkage')
 text(bp,zz$Brier,sprintf('%.3f',zz$Brier),pos=3)
 mtext('Ten repetitions of five held-out school folds.',side=1,line=5,cex=.8)
};dev.off()
print(do.call(rbind,summaries));print(cv_pisa)
