# Main estimand: associations/exposure for PISA-eligible students in sampled public schools.
# One observation per school; survey weights are summed student weights.
fit_logit<-function(dat,formula,w=dat$student_weight){
 stopifnot(all(is.finite(w)),all(w>0));dat$.fit_weight<-w/mean(w)
 warns<-character()
 f<-withCallingHandlers(glm(formula,data=dat,weights=.fit_weight,family=quasibinomial('logit'),
  x=TRUE,y=TRUE,control=glm.control(maxit=100)),warning=function(e){warns<<-c(warns,conditionMessage(e));invokeRestart('muffleWarning')})
 if(!f$converged || anyNA(coef(f)) || any(!is.finite(coef(f))))stop('Nonconverged or unidentified logit.')
 attr(f,'fit_warnings')<-unique(warns);f
}
std_stats<-function(fit,dat,w,variables){
 ans<-c();den<-sum(w)
 for(v in variables){
  levs<-levels(dat[[v]]);pp<-numeric(length(levs))
  for(k in seq_along(levs)){
   nd<-dat;nd[[v]]<-factor(levs[k],levels=levs)
   pp[k]<-sum(w*predict(fit,newdata=nd,type='response'))/den
   ans[paste('prob',v,levs[k],sep='|')]<-pp[k]
  }
  for(k in seq_along(levs)[-1])ans[paste('diff',v,levs[k],sep='|')]<-pp[k]-pp[1]
 }
 ans
}
brr_estimate<-function(dat,formula,variables){
 fit<-fit_logit(dat,formula)
 main<-c(setNames(coef(fit),paste0('coef|',names(coef(fit)))),
         std_stats(fit,dat,dat$student_weight,variables),prevalence=weighted.mean(fit$y,dat$student_weight))
 reps<-matrix(NA_real_,80,length(main),dimnames=list(NULL,names(main)));rep_warn<-character()
 for(r in 1:80){
  dr<-dat;dr$school_escs<-dr[[paste0('rep_escs_',r)]];w<-dr[[paste0('rep_weight_',r)]]
  fr<-fit_logit(dr,formula,w);rep_warn<-c(rep_warn,attr(fr,'fit_warnings'))
  reps[r,]<-c(coef(fr),std_stats(fr,dr,w,variables),weighted.mean(fr$y,w))
 }
 stopifnot(all(is.finite(reps)))
 dif<-sweep(reps,2,main,'-');V<-crossprod(dif)/(80*(1-.5)^2)
 se<-sqrt(pmax(0,diag(V)))
 list(fit=fit,stats=data.frame(parameter=names(main),estimate=as.numeric(main),brr_se=se,
 lower=as.numeric(main)-1.96*se,upper=as.numeric(main)+1.96*se,row.names=NULL),
 replicate_estimates=reps,vcov=V,warnings=unique(c(attr(fit,'fit_warnings'),rep_warn)))
}
weighted_auc<-function(y,p,w){
 z<-aggregate(cbind(pos=w*y,neg=w*(1-y)),list(p=p),sum);z<-z[order(z$p,decreasing=TRUE),]
 tp<-c(0,cumsum(z$pos)/sum(z$pos));fp<-c(0,cumsum(z$neg)/sum(z$neg))
 sum(diff(fp)*(head(tp,-1)+tail(tp,-1))/2)
}
metrics<-function(y,p,w){
 p<-pmin(1-1e-9,pmax(1e-9,p))
 c(AUC=weighted_auc(y,p,w),Brier=weighted.mean((y-p)^2,w),Log_loss=-weighted.mean(y*log(p)+(1-y)*log(1-p),w))
}
folds_stratified<-function(y,k=5){
 f<-integer(length(y));for(v in 0:1){j<-which(y==v);f[j]<-sample(rep(1:k,length.out=length(j)))};f
}
validate_models<-function(dat,formula,repeats=10,seed=2092022,target_one=TRUE){
 set.seed(seed);ctx<-update(formula,.~community+log_school_size+school_escs)
 perf<-list();preds<-list();target<-list();warns<-character();q<-1;qq<-1
 for(rep in 1:repeats){
  fold<-folds_stratified(dat[[all.vars(formula)[1]]]);oof<-matrix(NA_real_,nrow(dat),3,dimnames=list(NULL,c('Prevalence_baseline','Context_only','Full_logit')))
  for(k in 1:5){
   tr<-dat[fold!=k,];te<-dat[fold==k,]
   stopifnot(length(intersect(tr$CNTSCHID,te$CNTSCHID))==0)
   oof[fold==k,1]<-weighted.mean(tr[[all.vars(formula)[1]]],tr$student_weight)
   fc<-fit_logit(tr,ctx);ff<-fit_logit(tr,formula);warns<-c(warns,attr(fc,'fit_warnings'),attr(ff,'fit_warnings'))
   oof[fold==k,2]<-predict(fc,newdata=te,type='response');oof[fold==k,3]<-predict(ff,newdata=te,type='response')
  }
  stopifnot(all(is.finite(oof)),all(oof>0 & oof<1));y<-dat[[all.vars(formula)[1]]];w<-dat$student_weight
  for(m in colnames(oof)){
   me<-metrics(y,oof[,m],w);perf[[q]]<-data.frame(repeat_id=rep,model=m,t(me));q<-q+1
   preds[[qq]]<-data.frame(repeat_id=rep,model=m,CNTSCHID=dat$CNTSCHID,fold=fold,outcome=y,probability=oof[,m],student_weight=w);qq<-qq+1
  }
  # Illustrative capacity: top ceil(20% * n) schools; not a policy-optimal allocation.
  risk<-if(target_one)oof[,'Full_logit'] else 1-oof[,'Full_logit']; event<-if(target_one)y else 1-y
  chosen<-order(risk,decreasing=TRUE)[seq_len(ceiling(.2*nrow(dat)))]
  target[[rep]]<-data.frame(repeat_id=rep,selected_schools=length(chosen),school_fraction=length(chosen)/nrow(dat),
   target_event=if(target_one)'Outcome_one' else 'Outcome_zero',
   event_school_capture=sum(event[chosen])/sum(event),student_exposure_event_capture=sum(w[chosen]*event[chosen])/sum(w*event),
   selected_weighted_prevalence=weighted.mean(event[chosen],w[chosen]),overall_weighted_prevalence=weighted.mean(event,w))
 }
 list(performance=do.call(rbind,perf),predictions=do.call(rbind,preds),targeting=do.call(rbind,target),warnings=unique(warns))
}
# Meaningful boundary check for the ranking metric.
stopifnot(abs(weighted_auc(c(0,1),c(.1,.9),c(1,1))-1)<1e-12,
 abs(weighted_auc(c(0,1),c(.5,.5),c(1,1))-.5)<1e-12)
