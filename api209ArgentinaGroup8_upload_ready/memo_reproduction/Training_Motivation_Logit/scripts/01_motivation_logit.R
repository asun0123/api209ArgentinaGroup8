# Training motivations: three separate weighted binary logistic regressions.
# Multi-select responses are NOT mutually exclusive. No provincial-rule effect
# is estimated: a verified historical statute-coding dataset is not available.
options(stringsAsFactors=FALSE,contrasts=c('contr.treatment','contr.poly'))
set.seed(209402)
dir.create('outputs',showWarnings=FALSE)
source('scripts/model_helpers.R',encoding='UTF-8')
input <- Sys.getenv('TEACHER_DATA',unset='../Aprender/2023/Aprender_2023_Docente_6grado_Primaria_Censal.csv')
if (!file.exists(input)) stop('Input CSV not found. Set TEACHER_DATA or keep project alongside Aprender/.')
d<-read.csv2(input,check.names=FALSE,fileEncoding='UTF-8-BOM')
train_vars<-paste0('mp13',letters[1:6]); motive_vars<-paste0('mp14',letters[1:9])
required<-c('ID','jurisdiccion','sector','ambito','Edad','mp01','mp04a','mp06',
 'mp07a','mp07b','mp08','ponder',train_vars,motive_vars,'mp14j')
stopifnot(all(required %in% names(d)))
for(v in setdiff(required,'ID')) d[[v]]<-suppressWarnings(as.numeric(d[[v]]))
d$school_id<-paste(d$jurisdiccion,format(d$ID,scientific=FALSE,trim=TRUE),sep='_')
d$public<-d$sector %in% 1
d$recent_training<-rowSums(d[train_vars]==1,na.rm=TRUE)>0
d$any_motive<-rowSums(d[motive_vars]==1,na.rm=TRUE)>0
d$explicit_participation<-d$mp14j %in% 0
d$contradiction<-d$mp14j %in% 1 & d$any_motive
outcomes<-c(Career_points='mp14g',Teaching_methods='mp14a',Subject_knowledge='mp14b')
for(nm in names(outcomes)) {
 x<-d[[outcomes[[nm]]]];d[[nm]]<-ifelse(x %in% c(0,1),x,NA_real_)
}
d$valid_outcomes<-complete.cases(d[,names(outcomes)])
d$age10<-ifelse(d$Edad>=18 & d$Edad<=80,(d$Edad-40)/10,NA_real_)
d$status<-factor(d$mp06,levels=1:5,labels=c('Permanent','Interim_provisional','Substitute','Contract','Other'))
d$experience<-factor(d$mp04a,levels=c(2,1,3,4,5),
 labels=c('Up_to_5_years','No_seniority','6_to_10_years','11_to_20_years','Over_20_years'))
d$hours_school<-factor(d$mp07a,levels=c(3,1,2,4,5,6),
 labels=c('21_to_25h','Under_15h','15_to_20h','26_to_30h','Over_30h','Not_applicable'))
other<-ifelse(d$mp07b %in% 1:5,'Reports_other_institution_hours',ifelse(d$mp07b %in% 6,'Not_applicable','Missing'))
d$other_institution<-factor(other,levels=c('Not_applicable','Reports_other_institution_hours','Missing'))
d$qualification<-factor(d$mp08,levels=c(1,2),labels=c('Teaching_credential','No_teaching_credential'))
d$area<-factor(d$ambito,levels=c(2,1),labels=c('Urban','Rural'))
d$province<-factor(d$jurisdiccion)
d$weight<-ifelse(is.finite(d$ponder) & d$ponder>0,d$ponder,NA_real_)
core<-c('status','experience','age10','hours_school','other_institution','qualification','area','province','weight')
d$complete_core<-complete.cases(d[,core])
eligible<-d$public & d$recent_training & d$explicit_participation & d$any_motive & d$valid_outcomes
main<-droplevels(d[eligible & d$complete_core,])
G<-length(unique(main$school_id))
rhs<-'status + experience + age10 + I(age10^2) + hours_school + other_institution + qualification + area + province'
flow_row<-function(label,idx) data.frame(stage=label,n=sum(idx),schools=length(unique(d$school_id[idx])))
flow<-rbind(flow_row('All questionnaire records',rep(TRUE,nrow(d))),
 flow_row('Public-school records',d$public),
 flow_row('Public with affirmative recent training in at least one topic',d$public & d$recent_training),
 flow_row('Above plus no nonparticipation flag and at least one selected motive',d$public & d$recent_training & d$explicit_participation & d$any_motive),
 flow_row('Above plus valid outcomes for all three models',eligible),
 flow_row('Common complete-case estimation sample',eligible & d$complete_core))
write.csv(flow,'outputs/00_sample_flow.csv',row.names=FALSE)
audit<-data.frame(item=c('Public: no-training flag AND a selected motive',
 'Public: recent training AND no-training flag','Public: selected motive but no affirmative recent topic',
 'Public: recent training but missing no-training flag','Eligible: incomplete core covariates'),
 n=c(sum(d$public & d$contradiction),sum(d$public & d$recent_training & d$mp14j %in% 1),
 sum(d$public & d$any_motive & !d$recent_training),sum(d$public & d$recent_training & is.na(d$mp14j)),
 sum(eligible & !d$complete_core)))
write.csv(audit,'outputs/01_response_audit.csv',row.names=FALSE)
missing<-data.frame(variable=c(unname(outcomes),'mp14j',core),
 missing_pct=sapply(c(unname(outcomes),'mp14j',core),function(v)100*mean(is.na(d[d$public & d$recent_training,v]))))
write.csv(missing,'outputs/02_missingness.csv',row.names=FALSE)
motive_labels<-c(mp14a='Update teaching methods',mp14b='Update subject knowledge',mp14c='Learn new cross-cutting content',
 mp14d='Strengthen collective work',mp14e='Explore other career positions',mp14f='Broaden general cultural knowledge',
 mp14g='Increase career points',mp14h='Strengthen classroom management',mp14i='Other motivations')
prev<-do.call(rbind,lapply(motive_vars,function(v){
 ok<-main[[v]] %in% c(0,1); x<-main[[v]][ok];w<-main$weight[ok]
 data.frame(variable=v,label=motive_labels[[v]],valid_n=sum(ok),selected_n=sum(x),raw_rate=mean(x),weighted_rate=weighted.mean(x,w))
}))
write.csv(prev,'outputs/03_observed_motivation_prevalence.csv',row.names=FALSE)
improve<-main$Teaching_methods==1 | main$Subject_knowledge==1
main$overlap<-ifelse(main$Career_points==1 & improve,'Points AND methods/subject knowledge',
 ifelse(main$Career_points==1,'Points WITHOUT methods/subject knowledge',
 ifelse(improve,'Methods/subject knowledge WITHOUT points','Neither of these (other motives selected)')))
overlap<-do.call(rbind,lapply(unique(main$overlap),function(s){j<-main$overlap==s;
 data.frame(category=s,n=sum(j),raw_share=mean(j),weighted_share=sum(main$weight[j])/sum(main$weight))}))
write.csv(overlap,'outputs/04_motivation_overlap.csv',row.names=FALSE)
models<-vcovs<-list(); coefs<-adjusted<-list(); perf<-calibrations<-list()
schools<-sample(unique(main$school_id)); fmap<-setNames(rep(1:5,length.out=length(schools)),schools)
fold<-unname(fmap[main$school_id])
for(nm in names(outcomes)) {
 f<-as.formula(paste(nm,'~',rhs)); fit<-fit_logit(main,formula=f,weighted=TRUE)
 V<-vcov_school(fit,main$school_id)
 models[[nm]]<-fit; vcovs[[nm]]<-V
 cc<-coef_table(fit,V,G);cc$outcome<-nm; coefs[[nm]]<-cc
 adjusted[[nm]]<-standardized_probabilities(fit,V,main,nm)
 oof<-baseline<-rep(NA_real_,nrow(main))
 for(k in 1:5){
  tr<-main[fold!=k,];te<-main[fold==k,]
  stopifnot(length(intersect(tr$school_id,te$school_id))==0)
  ff<-fit_logit(tr,formula=f,weighted=TRUE)
  oof[fold==k]<-predict(ff,newdata=te,type='response')
  baseline[fold==k]<-weighted.mean(tr[[nm]],tr$weight)
 }
 stopifnot(all(is.finite(oof)))
 pf<-rbind(metrics(main[[nm]],oof,main$weight,'Logit_school_grouped_5fold'),
           metrics(main[[nm]],baseline,main$weight,'Training_fold_prevalence_baseline'))
 pf$outcome<-nm;perf[[nm]]<-pf
 bins<-pmin(10,ceiling(rank(oof,ties.method='first')/length(oof)*10))
 calibrations[[nm]]<-do.call(rbind,lapply(1:10,function(b){j<-bins==b;
  data.frame(outcome=nm,bin=b,n=sum(j),predicted=weighted.mean(oof[j],main$weight[j]),observed=weighted.mean(main[[nm]][j],main$weight[j]))}))
}
coefs<-do.call(rbind,coefs);adjusted<-do.call(rbind,adjusted);perf<-do.call(rbind,perf);cal<-do.call(rbind,calibrations)
write.csv(coefs,'outputs/05_all_logit_coefficients.csv',row.names=FALSE)
write.csv(coefs[!grepl('^province|Intercept',coefs$term),],'outputs/06_key_logit_coefficients.csv',row.names=FALSE)
write.csv(adjusted,'outputs/07_adjusted_probabilities.csv',row.names=FALSE)
write.csv(perf,'outputs/08_cross_validation.csv',row.names=FALSE)
write.csv(cal,'outputs/09_oof_calibration.csv',row.names=FALSE)
# Descriptive rates: these are actual sample rates, NOT standardized predictions.
desc<-list();ii<-1
for(v in c('status','experience','area','province')) for(lev in levels(main[[v]])) for(nm in names(outcomes)){
 j<-main[[v]]==lev;desc[[ii]]<-data.frame(outcome=nm,variable=v,level=lev,n=sum(j),
 raw_rate=mean(main[[nm]][j]),weighted_rate=weighted.mean(main[[nm]][j],main$weight[j]));ii<-ii+1
}
write.csv(do.call(rbind,desc),'outputs/10_observed_group_rates.csv',row.names=FALSE)
# Sensitivity analyses focus on the primary outcome: career points.
broad<-d$public & d$explicit_participation & d$any_motive & d$valid_outcomes & d$complete_core
specs<-list(Main_weighted=list(dat=main,weighted=TRUE),Main_unweighted=list(dat=main,weighted=FALSE),
 Broader_motivation_respondents=list(dat=droplevels(d[broad,]),weighted=TRUE),
 Own_section_respondents=list(dat=droplevels(main[main$mp01 %in% 1:2,]),weighted=TRUE),
 Observed_other_school_hours=list(dat=droplevels(main[main$other_institution!='Missing',]),weighted=TRUE))
sens<-samples<-list()
for(nm in names(specs)){
 ss<-specs[[nm]];ff<-fit_logit(ss$dat,formula=as.formula(paste('Career_points ~',rhs)),weighted=ss$weighted)
 vv<-vcov_school(ff,ss$dat$school_id);cc<-coef_table(ff,vv,length(unique(ss$dat$school_id)))
 cc<-cc[!grepl('^province|Intercept',cc$term),];cc$specification<-nm;sens[[nm]]<-cc
 samples[[nm]]<-data.frame(specification=nm,n=nrow(ss$dat),schools=length(unique(ss$dat$school_id)),
 weighted_points_rate=weighted.mean(ss$dat$Career_points,ss$dat$weight),converged=ff$converged)
}
write.csv(do.call(rbind,sens),'outputs/11_points_sensitivity_coefficients.csv',row.names=FALSE)
write.csv(do.call(rbind,samples),'outputs/12_sensitivity_samples.csv',row.names=FALSE)
saveRDS(list(models=models,school_cluster_vcov=vcovs,outcomes=outcomes,rhs=rhs,
 scope='Conditional on recent training participation and valid motivation responses; no statute effects estimated'),
 'outputs/motivation_models.rds')
source('scripts/02_plots_and_report.R',encoding='UTF-8')
capture.output(sessionInfo(),file='outputs/sessionInfo.txt')
cat('Analysis complete. N =',nrow(main),'; schools =',G,'\n')
print(prev[prev$variable %in% unname(outcomes),],row.names=FALSE)
print(perf,row.names=FALSE)
