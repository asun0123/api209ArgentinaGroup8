# API-209 / DEV-401: expressed mathematics-training coverage gap.
# Base R only. No installation or network access is required.
# Association / contemporaneous risk prediction, NOT a causal policy evaluation.
options(stringsAsFactors = FALSE, contrasts = c('contr.treatment', 'contr.poly'))
set.seed(209401)
dir.create('outputs', showWarnings = FALSE)
source_path <- Sys.getenv('TEACHER_DATA', unset = '../Aprender/2023/Aprender_2023_Docente_6grado_Primaria_Censal.csv')
if (!file.exists(source_path)) stop('Teacher CSV not found. Set TEACHER_DATA or place project beside Aprender/.')
d <- read.csv2(source_path, check.names = FALSE, fileEncoding = 'UTF-8-BOM')
needed <- c('ID','jurisdiccion','sector','ambito','Edad','mp01','mp04a','mp05b',
            'mp06','mp07a','mp07b','mp08','mp13c','mp16b','ponder')
stopifnot(all(needed %in% names(d)))
for (v in setdiff(needed, 'ID')) d[[v]] <- suppressWarnings(as.numeric(d[[v]]))
d$school_id <- paste(d$jurisdiccion, format(d$ID, scientific = FALSE, trim = TRUE), sep = '_')
d$public <- !is.na(d$sector) & d$sector == 1
d$math_teacher <- !is.na(d$mp05b) & d$mp05b == 1
d$valid_outcome <- d$mp13c %in% c(1,2) & d$mp16b %in% c(0,1)
d$gap <- ifelse(d$valid_outcome, as.integer(d$mp13c == 2 & d$mp16b == 1), NA_integer_)
d$no_math_training <- ifelse(d$mp13c %in% c(1,2), as.integer(d$mp13c == 2), NA_integer_)
d$wants_math_training <- ifelse(d$mp16b %in% c(0,1), d$mp16b, NA_integer_)
d$age10 <- ifelse(d$Edad >= 18 & d$Edad <= 80, (d$Edad - 40)/10, NA_real_)
d$status <- factor(d$mp06, levels = 1:5,
                   labels = c('Permanent','Interim_provisional','Substitute','Contract','Other'))
d$experience <- factor(d$mp04a, levels = c(2,1,3,4,5),
  labels = c('Up_to_5_years','No_seniority','6_to_10_years','11_to_20_years','Over_20_years'))
# Hours are ordered categories, not numeric clock hours. Never add category codes.
d$hours_school <- factor(d$mp07a, levels = c(3,1,2,4,5,6),
  labels = c('21_to_25h','Under_15h','15_to_20h','26_to_30h','Over_30h','Not_applicable'))
other <- ifelse(d$mp07b %in% 1:5, 'Reports_other_institution_hours',
                ifelse(d$mp07b %in% 6, 'Not_applicable', 'Missing'))
d$other_institution <- factor(other, levels = c('Not_applicable','Reports_other_institution_hours','Missing'))
d$qualification <- factor(d$mp08, levels = c(1,2), labels = c('Teaching_credential','No_teaching_credential'))
d$area <- factor(d$ambito, levels = c(2,1), labels = c('Urban','Rural'))
d$province <- factor(d$jurisdiccion)
d$weight <- ifelse(is.finite(d$ponder) & d$ponder > 0, d$ponder, NA_real_)
predictors <- c('status','experience','age10','hours_school','other_institution','qualification','area','province','weight')
d$complete_covariates <- complete.cases(d[, predictors])
eligible <- d$public & d$math_teacher & d$valid_outcome
main <- droplevels(d[eligible & d$complete_covariates, ])
form <- gap ~ status + experience + age10 + I(age10^2) + hours_school +
  other_institution + qualification + area + province
fit_logit <- function(data, formula = form, weighted = TRUE) {
  data$.analysis_weight <- if (weighted) data$weight / mean(data$weight) else 1
  fit <- glm(formula, family = quasibinomial(link = 'logit'), data = data,
             weights = .analysis_weight, x = TRUE, y = TRUE,
             control = glm.control(maxit = 100))
  if (!fit$converged || anyNA(coef(fit))) stop('Model failed to converge or has aliased coefficients.')
  fit
}
# Cluster sandwich covariance at school level, CR1 finite-sample correction.
# Quasibinomial retains fractional survey weights without binomial-count warnings.
vcov_school <- function(fit, cluster) {
  X <- fit$x; p <- fitted(fit); w <- fit$prior.weights; n <- nrow(X); k <- ncol(X)
  bread <- solve(crossprod(X, X * as.vector(w*p*(1-p))))
  scores <- X * as.vector(w*(fit$y-p))
  scores_g <- rowsum(scores, as.character(cluster), reorder = FALSE)
  G <- nrow(scores_g)
  V <- bread %*% crossprod(scores_g) %*% bread * G/(G-1) * (n-1)/(n-k)
  dimnames(V) <- list(colnames(X), colnames(X)); V
}
coef_table <- function(fit, V, clusters) {
  b <- coef(fit); se <- sqrt(pmax(diag(V),0)); critical <- qt(.975, clusters-1)
  data.frame(term = names(b), log_odds = unname(b), cluster_se = unname(se),
    odds_ratio = exp(b), OR_low = exp(b-critical*se), OR_high = exp(b+critical*se),
    p_value = 2*pt(-abs(b/se), df=clusters-1), row.names = NULL)
}
fit <- fit_logit(main)
V <- vcov_school(fit, main$school_id)
G <- length(unique(main$school_id))
ct <- coef_table(fit,V,G)
write.csv(ct, 'outputs/02_logit_all_coefficients.csv', row.names = FALSE)
write.csv(ct[!grepl('^province|Intercept',ct$term), ], 'outputs/03_logit_key_coefficients.csv', row.names = FALSE)
saveRDS(list(model=fit, school_cluster_vcov=V, formula=form,
             outcome='No mathematics training in last 2 years AND wants mathematics training',
             sample='Public-school respondents who teach mathematics; valid outcome; complete core covariates'),
        'outputs/logit_model.rds')
# Average standardized probabilities and average discrete changes.
# Each comparison sets one predictor for ALL estimation observations and holds
# the remaining empirical covariate distribution fixed. Delta-method clustered CI.
counterfactual <- function(variable, value) {
  nd <- main
  nd[[variable]] <- factor(rep(value,nrow(nd)), levels=levels(main[[variable]]))
  X <- model.matrix(delete.response(terms(fit)), nd, contrasts.arg=fit$contrasts, xlev=fit$xlevels)
  X <- X[,names(coef(fit)),drop=FALSE]
  p <- plogis(drop(X %*% coef(fit))); w <- main$weight/sum(main$weight)
  list(prob=sum(w*p), grad=colSums(X*as.vector(w*p*(1-p))))
}
adjusted <- list(); ix <- 1
for (v in c('status','experience','hours_school','other_institution','qualification','area')) {
  ref <- counterfactual(v,levels(main[[v]])[1])
  for (lev in levels(main[[v]])) {
    cur <- counterfactual(v,lev)
    se <- sqrt(max(0,drop(t(cur$grad)%*%V%*%cur$grad)))
    dg <- cur$grad-ref$grad
    ds <- sqrt(max(0,drop(t(dg)%*%V%*%dg)))
    z <- qt(.975,G-1)
    adjusted[[ix]] <- data.frame(variable=v,level=lev,reference=levels(main[[v]])[1],
      adjusted_probability=cur$prob,prob_low=max(0,cur$prob-z*se),prob_high=min(1,cur$prob+z*se),
      difference_pp=100*(cur$prob-ref$prob),difference_low_pp=100*(cur$prob-ref$prob-z*ds),
      difference_high_pp=100*(cur$prob-ref$prob+z*ds))
    ix <- ix+1
  }
}
adjusted <- do.call(rbind,adjusted)
write.csv(adjusted,'outputs/04_adjusted_probabilities.csv',row.names=FALSE)
# Sample flow: missing outcomes never become zero; cross-school missingness is explicit.
flow_row <- function(label,idx) data.frame(stage=label,n=sum(idx),schools=length(unique(d$school_id[idx])),
  gap_n=sum(d$gap[idx],na.rm=TRUE),valid_outcome_n=sum(!is.na(d$gap[idx])))
flow <- rbind(flow_row('All teacher-questionnaire records',rep(TRUE,nrow(d))),
 flow_row('Public school',d$public),flow_row('Public and teaches mathematics',d$public & d$math_teacher),
 flow_row('Above plus valid outcomes',eligible),flow_row('Main estimation sample',eligible & d$complete_covariates))
write.csv(flow,'outputs/00_sample_flow.csv',row.names=FALSE)
missing <- data.frame(variable=c('mp13c','mp16b',predictors),
 missing_pct=sapply(c('mp13c','mp16b',predictors),function(v) mean(is.na(d[d$public & d$math_teacher,v]))*100))
write.csv(missing,'outputs/01_missingness.csv',row.names=FALSE)
desc <- list(); ix <- 1
for (v in c('status','experience','area','other_institution','province')) {
 for (lev in levels(main[[v]])) {
  ss <- main[main[[v]]==lev,]
  desc[[ix]] <- data.frame(variable=v,level=lev,n=nrow(ss),gap_n=sum(ss$gap),
    raw_gap_rate=mean(ss$gap),weighted_gap_rate=weighted.mean(ss$gap,ss$weight)); ix<-ix+1
 }
}
write.csv(do.call(rbind,desc),'outputs/05_group_descriptives.csv',row.names=FALSE)
# Five folds split by school: no school appears in both training and validation.
schools <- sample(unique(main$school_id))
fold_map <- setNames(rep(1:5,length.out=length(schools)),schools)
fold <- unname(fold_map[main$school_id]); oof <- baseline <- rep(NA_real_,nrow(main))
for (k in 1:5) {
  train <- main[fold!=k,]; test <- main[fold==k,]
  stopifnot(length(intersect(train$school_id,test$school_id))==0)
  ff <- fit_logit(train)
  oof[fold==k] <- predict(ff,newdata=test,type='response')
  baseline[fold==k] <- weighted.mean(train$gap,train$weight)
}
stopifnot(all(is.finite(oof)),all(is.finite(baseline)))
weighted_auc <- function(y,p,w) {
  tab <- aggregate(cbind(pos=w*y,neg=w*(1-y)),list(p=p),sum)
  tab <- tab[order(tab$p,decreasing=TRUE),]; tp<-c(0,cumsum(tab$pos)/sum(tab$pos)); fp<-c(0,cumsum(tab$neg)/sum(tab$neg))
  sum(diff(fp)*(head(tp,-1)+tail(tp,-1))/2)
}
stopifnot(abs(weighted_auc(c(0,1),c(.1,.9),c(1,1))-1)<1e-12,
          abs(weighted_auc(c(0,1),c(.9,.1),c(1,1)))<1e-12,
          abs(weighted_auc(c(0,1),c(.5,.5),c(1,1))-.5)<1e-12)
metrics <- function(y,p,w,label) {
  p <- pmin(pmax(p,1e-12),1-1e-12)
  data.frame(model=label,AUC=weighted_auc(y,p,w),Brier=weighted.mean((y-p)^2,w),
    LogLoss=-weighted.mean(y*log(p)+(1-y)*log(1-p),w),
    observed_rate=weighted.mean(y,w),mean_predicted=weighted.mean(p,w))
}
cv <- rbind(metrics(main$gap,oof,main$weight,'Logit_school_grouped_5fold'),
            metrics(main$gap,baseline,main$weight,'Training_fold_prevalence_baseline'))
write.csv(cv,'outputs/06_cross_validation.csv',row.names=FALSE)
bins <- pmin(10,ceiling(rank(oof,ties.method='first')/length(oof)*10))
cal <- do.call(rbind,lapply(1:10,function(b) {
 j<-bins==b; data.frame(bin=b,n=sum(j),predicted=weighted.mean(oof[j],main$weight[j]),
                       observed=weighted.mean(main$gap[j],main$weight[j]))
}))
write.csv(cal,'outputs/07_oof_calibration.csv',row.names=FALSE)
# Sensitivity: same outcome/specification; different weights / selection rules.
specs <- list(Main_weighted=list(dat=main,weighted=TRUE),
 Main_unweighted=list(dat=main,weighted=FALSE),
 All_public_teachers=list(dat=droplevels(d[d$public & d$valid_outcome & d$complete_covariates,]),weighted=TRUE),
 Own_section_respondents=list(dat=droplevels(main[main$mp01 %in% 1:2,]),weighted=TRUE),
 Observed_other_school_hours=list(dat=droplevels(main[main$other_institution!='Missing',]),weighted=TRUE))
sens <- list(); sn <- list()
for (nm in names(specs)) {
 ss<-specs[[nm]]; ff<-fit_logit(ss$dat,weighted=ss$weighted); vv<-vcov_school(ff,ss$dat$school_id)
 cc<-coef_table(ff,vv,length(unique(ss$dat$school_id)))
 cc<-cc[!grepl('^province|Intercept',cc$term),]; cc$specification<-nm; sens[[nm]]<-cc
 sn[[nm]]<-data.frame(specification=nm,n=nrow(ss$dat),schools=length(unique(ss$dat$school_id)),
   weighted_gap_rate=weighted.mean(ss$dat$gap,ss$dat$weight),converged=ff$converged)
}
write.csv(do.call(rbind,sens),'outputs/08_sensitivity_coefficients.csv',row.names=FALSE)
write.csv(do.call(rbind,sn),'outputs/09_sensitivity_samples.csv',row.names=FALSE)
# Plots use English to avoid platform-dependent CJK graphics fonts.
z <- ct[!grepl('^province|Intercept|age10',ct$term),]; z<-z[nrow(z):1,]
pretty_terms <- c(statusInterim_provisional='Interim vs permanent',statusSubstitute='Substitute vs permanent',
 statusContract='Contract vs permanent',statusOther='Other vs permanent',
 experienceNo_seniority='No seniority vs up to 5 years',experience6_to_10_years='6-10 vs up to 5 years',
 experience11_to_20_years='11-20 vs up to 5 years',experienceOver_20_years='Over 20 vs up to 5 years',
 hours_schoolUnder_15h='Under 15 vs 21-25 hours',hours_school15_to_20h='15-20 vs 21-25 hours',
 hours_school26_to_30h='26-30 vs 21-25 hours',hours_schoolOver_30h='Over 30 vs 21-25 hours',
 hours_schoolNot_applicable='N/A vs 21-25 hours',
 other_institutionReports_other_institution_hours='Other-school work vs N/A',
 other_institutionMissing='Missing other-school work vs N/A',
 qualificationNo_teaching_credential='No credential vs credential',areaRural='Rural vs urban')
png('outputs/odds_ratios.png',width=1900,height=1500,res=160)
par(mar=c(5,17,4,2)); yy<-seq_len(nrow(z))
plot(z$odds_ratio,yy,log='x',xlim=range(c(z$OR_low,z$OR_high,1)),yaxt='n',ylab='',
 xlab='Adjusted odds ratio (95% school-clustered CI)',pch=19,col='#2166AC',main='Expressed mathematics-training coverage gap')
axis(2,at=yy,labels=pretty_terms[z$term],las=2,cex.axis=.85); segments(z$OR_low,yy,z$OR_high,yy,col='#2166AC');abline(v=1,lty=2,col='gray50');dev.off()
png('outputs/adjusted_probabilities.png',width=1500,height=1000,res=160)
zz<-adjusted[adjusted$variable %in% c('experience','area','qualification'),]; zz<-zz[nrow(zz):1,]; yy<-seq_len(nrow(zz))
par(mar=c(5,13,4,2));plot(100*zz$adjusted_probability,yy,xlim=range(100*c(zz$prob_low,zz$prob_high)),
 yaxt='n',ylab='',xlab='Average standardized predicted probability (%)',pch=19,col='#2166AC',main='Adjusted probabilities, holding covariate distribution constant')
pretty_levels<-c(Up_to_5_years='Up to 5 years',No_seniority='No seniority',`6_to_10_years`='6-10 years',
 `11_to_20_years`='11-20 years',Over_20_years='Over 20 years',Teaching_credential='Teaching credential',
 No_teaching_credential='No credential',Urban='Urban',Rural='Rural')
axis(2,at=yy,labels=pretty_levels[zz$level],las=2,cex.axis=.9);segments(100*zz$prob_low,yy,100*zz$prob_high,yy,col='#2166AC');dev.off()
png('outputs/calibration.png',width=1100,height=1000,res=150)
lim<-range(c(0,cal$predicted,cal$observed));plot(cal$predicted,cal$observed,xlim=lim,ylim=lim,pch=19,
 xlab='Out-of-fold predicted probability',ylab='Observed weighted proportion',main='School-grouped 5-fold calibration',col='#2166AC');abline(0,1,lty=2);dev.off()
capture.output(sessionInfo(),file='outputs/sessionInfo.txt')
rank_effects<-adjusted[adjusted$level!=adjusted$reference,];rank_effects<-rank_effects[order(-abs(rank_effects$difference_pp)),]
report <- c('TRAINING GAP LOGIT RESULTS',paste('Generated:',Sys.time()),
 'Outcome: no math training in previous 2 years AND expressed wish for math training.',
 'Primary sample: public-school respondents teaching mathematics, complete outcome/core covariates.',
 paste('N =',nrow(main),'; schools =',G,'; provinces =',nlevels(main$province)),
 sprintf('Raw prevalence %.2f%%; weighted prevalence %.2f%%',100*mean(main$gap),100*weighted.mean(main$gap,main$weight)),
 '', 'SAMPLE FLOW',capture.output(print(flow,row.names=FALSE)),
 '', 'LARGEST ADJUSTED DISCRETE DIFFERENCES (percentage points; association only)',
 capture.output(print(head(rank_effects,12),row.names=FALSE,digits=4)),
 '', 'SCHOOL-GROUPED CROSS VALIDATION',capture.output(print(cv,row.names=FALSE,digits=4)),
 '', 'SENSITIVITY SAMPLES',capture.output(print(do.call(rbind,sn),row.names=FALSE)),
 '', 'INTERPRETATION LIMITS',
 'Cross-sectional association and current unmet expressed demand; not future demand or causal reform effects.',
 'Desire for training does not establish a rejected application or an objective teaching deficiency.',
 'No training in math does not mean no training in any subject. No student scores are linked.',
 'Survey weights used as analysis weights; covariance clustered by school (CR1).',
 'Not a full complex-survey variance estimator; design strata/FPC not supplied.',
 'Missing other-institution-hours is an explicit category, not imputed as no work.',
 'Complete-case selection for core covariates may cause bias; see flow/missingness/sensitivities.',
 'Adjusted comparisons can extrapolate across covariate combinations; rare categories require caution.',
 'CV assesses new schools in represented provinces; it does not assess new provinces or future years.',
 'Do not use exploratory p-values alone to choose policy priorities.')
writeLines(report,'outputs/results_summary.txt',useBytes=TRUE)
describe_effect <- function(lev,label) {
 r<-adjusted[adjusted$level==lev,]
 sprintf('%s: adjusted probability %.1f%%; difference from reference %+.2f percentage points (95%% CI %+.2f to %+.2f).',
  label,100*r$adjusted_probability,r$difference_pp,r$difference_low_pp,r$difference_high_pp)
}
interpretation <- c('Who has an expressed mathematics-training coverage gap? Logit results',
 '', 'DEFINITION AND SAMPLE',
 'Gap = no mathematics training in the previous two years AND expressed interest in mathematics training.',
 'The primary sample includes public-school respondents who report teaching mathematics; it does not represent all teachers in Argentina.',
 sprintf('Main model: %s records from %s schools in 24 jurisdictions; weighted gap prevalence %.2f%%.',
  format(nrow(main),big.mark=','),format(G,big.mark=','),100*weighted.mean(main$gap,main$weight)),
 sprintf('There are %s public mathematics-teacher records with valid outcomes; %s are excluded because core covariates are incomplete.',
  format(sum(eligible),big.mark=','),format(sum(eligible)-nrow(main),big.mark=',')),
 '', 'MAIN ASSOCIATIONS (covariate-adjusted; school-clustered 95% confidence intervals)',
 describe_effect('No_seniority','No reported seniority versus up to five years'),
 describe_effect('6_to_10_years','Six to ten years of experience versus up to five years'),
 describe_effect('11_to_20_years','Eleven to twenty years of experience versus up to five years'),
 describe_effect('Over_20_years','Over twenty years of experience versus up to five years'),
 describe_effect('No_teaching_credential','No teaching credential versus a teaching credential'),
 describe_effect('Rural','Rural versus urban'),
 'The odds-ratio confidence intervals for employment-status categories relative to permanent status all include one; independent differences are not established in this model.',
 'No-seniority and no-credential categories may be small. Standardized probabilities may extrapolate to covariate combinations with limited empirical support.',
 '', 'PREDICTIVE VALIDATION',
 sprintf('School-grouped five-fold validation: AUC %.3f; Brier score %.4f; training-prevalence baseline Brier score %.4f.',
 cv$AUC[1],cv$Brier[1],cv$Brier[2]),
 'Discrimination is limited. Use the model to supplement group-level diagnosis, not to label individual teachers.',
 '', 'INTERPRETATION LIMITS',
 'These are associations between current expressed demand and prior training coverage, not future-demand forecasts or causal effects.',
 'A lower rural gap does not establish better rural training conditions: the outcome combines expressed demand and participation.',
 'No mathematics training does not mean no training in any subject. Expressed interest does not establish a rejected application.',
 'Policy recommendations still require statute comparisons, training-supply information, and relevant research.',
 '', 'REPRODUCTION',
 'Open Teacher_Training_Gap.Rproj and source run_analysis.R. Detailed tables are in outputs/.')
writeLines(interpretation,'outputs/results_interpretation.txt',useBytes=TRUE)
cat(paste(report,collapse='\n'),'\n')
