# Uses objects created by 01_motivation_logit.R. All authored output is English.
colors<-c(Career_points='#2166AC',Teaching_methods='#B35806',Subject_knowledge='#238B45')
outcome_labels<-c(Career_points='Career points',Teaching_methods='Teaching methods',Subject_knowledge='Subject knowledge')
pp<-prev[order(prev$weighted_rate),]
png('outputs/observed_motivation_prevalence.png',width=1700,height=1150,res=160)
par(mar=c(5,18,4,3));bp<-barplot(100*pp$weighted_rate,horiz=TRUE,names.arg=pp$label,las=1,
 col=ifelse(pp$variable=='mp14g',colors[['Career_points']],'#91B8D4'),border=NA,xlim=c(0,100),
 xlab='Observed weighted selection rate (%)',main='Training motivations among participating public-school teachers',cex.names=.85)
text(100*pp$weighted_rate+2,bp,sprintf('%.1f%%',100*pp$weighted_rate),pos=4,cex=.8)
mtext('Multiple answers allowed; percentages need not sum to 100.',side=1,line=3.5,cex=.8);dev.off()
png('outputs/motivation_overlap.png',width=1700,height=950,res=160)
oo<-overlap[order(overlap$weighted_share),];par(mar=c(5,24,4,3))
bp<-barplot(100*oo$weighted_share,horiz=TRUE,names.arg=oo$category,las=1,col='#91B8D4',border=NA,
 xlim=c(0,max(100*oo$weighted_share)+10),xlab='Observed weighted share (%)',
 main='Career-point and teaching-related motivations can coexist',cex.names=.8)
text(100*oo$weighted_share+1,bp,sprintf('%.1f%%',100*oo$weighted_share),pos=4,cex=.8)
mtext('WITHOUT refers only to the named motives; other motives may be selected.',side=1,line=3.5,cex=.75);dev.off()
pretty_levels<-c(Up_to_5_years='Up to 5 years',No_seniority='No seniority',`6_to_10_years`='6-10 years',
 `11_to_20_years`='11-20 years',Over_20_years='Over 20 years',Permanent='Permanent',
 Interim_provisional='Interim / provisional',Substitute='Substitute',Contract='Contract',Other='Other',
 Urban='Urban',Rural='Rural')
# Compare within dimensions. Separate outcomes are correlated, not exclusive.
png('outputs/adjusted_probabilities.png',width=2200,height=1400,res=180)
par(mfrow=c(1,3),mar=c(5,9,5,1),oma=c(1,0,2,0))
for(v in c('experience','status','area')){
 levs<-levels(main[[v]]);yy<-rev(seq_along(levs));zz<-adjusted[adjusted$variable==v,]
 plot(NA,xlim=c(0,100),ylim=c(.5,length(levs)+.5),xlab='Adjusted probability (%)',ylab='',yaxt='n',
  main=switch(v,experience='Teaching experience',status='Employment status',area='School location'))
 axis(2,at=yy,labels=pretty_levels[levs],las=2,cex.axis=.8)
 for(j in seq_along(outcomes)){
  nm<-names(outcomes)[j];ss<-zz[zz$outcome==nm,];ss<-ss[match(levs,ss$level),];y<-yy+(j-2)*.17
  segments(100*ss$prob_low,y,100*ss$prob_high,y,col=colors[[nm]])
  points(100*ss$adjusted_probability,y,pch=19,col=colors[[nm]],cex=.8)
 }
 if(v=='area')legend('bottomright',legend=outcome_labels,col=colors,pch=19,bty='n',cex=.8)
}
mtext('Model-standardized probabilities with 95% school-clustered confidence intervals',outer=TRUE,side=3,cex=1.1);dev.off()
pretty_terms<-c(statusInterim_provisional='Interim vs permanent',statusSubstitute='Substitute vs permanent',
 statusContract='Contract vs permanent',statusOther='Other vs permanent',
 experienceNo_seniority='No seniority vs up to 5 years',experience6_to_10_years='6-10 vs up to 5 years',
 experience11_to_20_years='11-20 vs up to 5 years',experienceOver_20_years='Over 20 vs up to 5 years',
 hours_schoolUnder_15h='Under 15 vs 21-25 hours',hours_school15_to_20h='15-20 vs 21-25 hours',
 hours_school26_to_30h='26-30 vs 21-25 hours',hours_schoolOver_30h='Over 30 vs 21-25 hours',
 hours_schoolNot_applicable='N/A vs 21-25 hours',other_institutionReports_other_institution_hours='Other-school work vs N/A',
 other_institutionMissing='Missing other-school work vs N/A',qualificationNo_teaching_credential='No credential vs credential',areaRural='Rural vs urban')
z<-coefs[coefs$outcome=='Career_points' & !grepl('^province|Intercept|age10',coefs$term),];z<-z[nrow(z):1,]
png('outputs/career_points_odds_ratios.png',width=1900,height=1500,res=160)
par(mar=c(5,17,4,2));yy<-seq_len(nrow(z))
plot(z$odds_ratio,yy,log='x',xlim=range(c(z$OR_low,z$OR_high,1)),yaxt='n',ylab='',pch=19,col=colors[['Career_points']],
 xlab='Adjusted odds ratio (95% school-clustered CI)',main='Selecting career points as a training motivation')
axis(2,at=yy,labels=pretty_terms[z$term],las=2,cex.axis=.85)
segments(z$OR_low,yy,z$OR_high,yy,col=colors[['Career_points']]);abline(v=1,lty=2,col='gray50');dev.off()
png('outputs/calibration.png',width=2100,height=800,res=160)
par(mfrow=c(1,3),mar=c(5,5,4,1))
for(nm in names(outcomes)){
 ss<-cal[cal$outcome==nm,];lim<-range(c(0,1,ss$predicted,ss$observed))
 plot(ss$predicted,ss$observed,xlim=lim,ylim=lim,pch=19,col=colors[[nm]],
 xlab='Out-of-fold predicted probability',ylab='Observed weighted proportion',main=outcome_labels[[nm]])
 abline(0,1,lty=2,col='gray50')
}
dev.off()
primary<-coefs[coefs$outcome=='Career_points' & !grepl('^province|Intercept',coefs$term),]
effects<-adjusted[adjusted$outcome=='Career_points' & adjusted$level!=adjusted$reference,]
effects<-effects[order(-abs(effects$difference_pp)),]
points_share<-weighted.mean(main$Career_points,main$weight)
both_share<-sum(main$weight[main$Career_points==1 & improve])/sum(main$weight)
report<-c('TRAINING MOTIVATION LOGIT ANALYSIS',paste('Generated:',Sys.time()),
 '', 'RESEARCH SCOPE',
 'Which participating public-school teachers select career points as a training motivation?',
 'Comparison outcomes: updating teaching methods; updating subject knowledge.',
 'A respondent may select all three. These are three binary logits, not a multinomial model.',
 'This is a study of reported motivations conditional on participation, NOT a test of the effect or alignment of provincial point rules.',
 '', 'SAMPLE',sprintf('Common estimation sample: %s records, %s schools, %s jurisdictions.',
 format(nrow(main),big.mark=','),format(G,big.mark=','),nlevels(main$province)),
 'Public school; at least one affirmative training topic in the previous two years; nonparticipation box not selected (explicit zero); at least one motive selected; all three outcomes valid; complete core covariates.',
 'The motivation question itself does not explicitly specify a two-year window. Recent participation is an eligibility restriction, not proof that each motive refers to the same training episode.',
 '', 'OBSERVED SHARES (not adjusted predictions)',capture.output(print(prev,row.names=FALSE,digits=4)),
 '', 'MOTIVATION OVERLAP',capture.output(print(overlap,row.names=FALSE,digits=4)),
 sprintf('Among career-point selectors, %.1f%% also selected teaching methods or subject knowledge.',100*both_share/points_share),
 'Selecting points without these two motives does not mean selecting points alone: other motives can also be selected.',
 '', 'PRIMARY MODEL: CAREER POINTS',capture.output(print(primary,row.names=FALSE,digits=4)),
 '', 'LARGEST STANDARDIZED DIFFERENCES FOR CAREER POINTS',capture.output(print(head(effects,10),row.names=FALSE,digits=4)),
 '', 'SCHOOL-GROUPED FIVE-FOLD PREDICTION',capture.output(print(perf,row.names=FALSE,digits=4)),
 '', 'SENSITIVITY SAMPLES',capture.output(print(do.call(rbind,samples),row.names=FALSE)),
 '', 'INTERPRETATION',
 'Observed shares count actual selected responses. Adjusted probabilities use model predictions standardized over the common estimation sample.',
 'Odds ratios compare odds, not probabilities. Probability differences are in percentage points.',
 'Coefficients describe associations after observed covariate adjustment; they are not causal effects.',
 'Province fixed effects absorb province-level differences; no separate time-invariant provincial-rule coefficient can be identified in this specification.',
 'Political or policy conclusions require a verified statute-coding matrix, historical timing, and external research.',
 'Point seeking and teaching improvement can coexist. Selecting points does not establish gaming, poor motivation, or ineffective training.',
 'Conditioning on training participation and complete answers can induce selection bias. The estimates do not describe nonparticipants.',
 'Missing other-institution hours is a separate category, not no work. Core missingness is excluded and documented.',
 'School-clustered sandwich intervals use teacher analysis weights; full survey-design information is not supplied.',
 'Cross-outcome coefficient differences are not formally tested; the same respondents answer multiple outcomes.',
 'Exploratory intervals and p-values are not adjusted for multiple comparisons. Do not select policy priorities using significance alone.',
 'Validation predicts held-out schools within represented provinces, not future years or previously unseen provinces.',
 'Counterfactual standardization may extrapolate to sparse combinations, especially age and teaching experience.',
 '', 'REPRODUCTION','Open Training_Motivation_Logit.Rproj and source run_analysis.R.')
writeLines(report,'outputs/results_interpretation.txt',useBytes=TRUE)
effect_line<-function(level,label){
 r<-adjusted[adjusted$outcome=='Career_points' & adjusted$level==level,]
 sprintf('%s: standardized probability %.1f%%; difference from reference %+.2f pp (95%% CI %+.2f to %+.2f).',
  label,100*r$adjusted_probability,r$difference_pp,r$difference_low_pp,r$difference_high_pp)
}
summary_text<-c('TRAINING MOTIVATIONS: RESULTS AT A GLANCE',
 sprintf('Common sample: %s participating public-school teacher records from %s schools.',
  format(nrow(main),big.mark=','),format(G,big.mark=',')),
 '', 'OBSERVED MOTIVATIONS (weighted sample shares, not predictions)',
 sprintf('Career points: %.1f%%.',100*points_share),
 sprintf('Teaching methods: %.1f%%.',100*weighted.mean(main$Teaching_methods,main$weight)),
 sprintf('Subject knowledge: %.1f%%.',100*weighted.mean(main$Subject_knowledge,main$weight)),
 sprintf('Among point-motivated respondents, %.1f%% also selected teaching methods or subject knowledge.',100*both_share/points_share),
 'Multiple answers are allowed. Point motivation is not evidence of a lack of interest in teaching improvement.',
 '', 'ADJUSTED ASSOCIATIONS WITH SELECTING CAREER POINTS',
 effect_line('Interim_provisional','Interim/provisional versus permanent'),
 effect_line('Substitute','Substitute versus permanent'),
 effect_line('Over_20_years','Over 20 years of teaching experience versus up to 5 years'),
 effect_line('Rural','Rural versus urban'),
 '', 'HELD-OUT SCHOOL VALIDATION',
 capture.output(print(perf[perf$model=='Logit_school_grouped_5fold',c('outcome','AUC','Brier','LogLoss')],row.names=FALSE,digits=4)),
 '', 'WHAT THIS DOES NOT ESTABLISH',
 'No statutory point-rule variable is included, so alignment with provincial rules and causal institutional effects are not established.',
 'The sample is conditional on training participation and valid responses; it does not describe nonparticipants.',
 'Adjusted probabilities are standardized model predictions, not raw group rates or individual forecasts.',
 'Consult results_interpretation.txt and README.md for eligibility rules, uncertainty, sensitivity checks, and limitations.')
writeLines(summary_text,'outputs/results_summary.txt',useBytes=TRUE)
