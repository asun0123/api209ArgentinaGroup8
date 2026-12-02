# Base-R weighted logistic and school-clustered inference helpers.
standardized_probabilities <- function(fit,V,dat,outcome) {
 counterfactual <- function(variable,value){
  nd<-dat;nd[[variable]]<-factor(rep(value,nrow(nd)),levels=levels(dat[[variable]]))
  X<-model.matrix(delete.response(terms(fit)),nd,contrasts.arg=fit$contrasts,xlev=fit$xlevels)
  X<-X[,names(coef(fit)),drop=FALSE]
  p<-plogis(drop(X%*%coef(fit)));w<-dat$weight/sum(dat$weight)
  list(prob=sum(w*p),grad=colSums(X*as.vector(w*p*(1-p))))
 }
 ans<-list();ii<-1;z<-qt(.975,length(unique(dat$school_id))-1)
 for(v in c('status','experience','hours_school','other_institution','qualification','area')){
  reflevel<-levels(dat[[v]])[1];ref<-counterfactual(v,reflevel)
  for(lev in levels(dat[[v]])){
   cur<-counterfactual(v,lev);se<-sqrt(max(0,drop(t(cur$grad)%*%V%*%cur$grad)))
   dg<-cur$grad-ref$grad;ds<-sqrt(max(0,drop(t(dg)%*%V%*%dg)))
   ans[[ii]]<-data.frame(outcome=outcome,variable=v,level=lev,reference=reflevel,
    adjusted_probability=cur$prob,prob_low=max(0,cur$prob-z*se),prob_high=min(1,cur$prob+z*se),
    difference_pp=100*(cur$prob-ref$prob),difference_low_pp=100*(cur$prob-ref$prob-z*ds),
    difference_high_pp=100*(cur$prob-ref$prob+z*ds));ii<-ii+1
  }
 }
 do.call(rbind,ans)
}
fit_logit <- function(data, formula, weighted = TRUE) {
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
