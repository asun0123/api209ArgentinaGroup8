# Province-year forecasts. No assumed stable school identifiers across years.
for(v in c('interim_share','vacancy_share','funded_posts','filled_posts','rural_share','management_share','support_share'))
 panel[,(paste0('lag_',v)):=shift(get(v)),by=provincia]
panel[,`:=`(year_centered=year-2011,lag_log_posts=log2(lag_funded_posts),province=factor(provincia))]
forecast_rows<-list();fits_ra<-list();coef_rows<-list();q<-1
for(target in c('interim_share','vacancy_share')){
 lagtarget<-paste0('lag_',target)
 forms<-list(Autoregression=reformulate(c(lagtarget,'year_centered'),response=target),
  Context_province=reformulate(c(lagtarget,'year_centered','lag_log_posts','lag_rural_share','lag_management_share','lag_support_share','province'),response=target))
 dat<-as.data.frame(panel[year>=2012]);dat$.weight<-dat$lag_funded_posts
 fit_ra<-function(d,f){
  d$.wn<-d$.weight/mean(d$.weight)
  a<-glm(f,data=d,weights=.wn,family=quasibinomial('logit'),x=TRUE,y=TRUE,control=glm.control(maxit=100))
  stopifnot(a$converged,!anyNA(coef(a)),all(is.finite(coef(a))));a
 }
 for(ty in 2021:2025){
  tr<-dat[dat$year<ty,];te<-dat[dat$year==ty,]
  stopifnot(max(tr$year)<min(te$year),nrow(te)==24)
  pred<-list(Persistence=te[[lagtarget]])
  for(nm in names(forms))pred[[nm]]<-predict(fit_ra(tr,forms[[nm]]),te,type='response')
  for(nm in names(pred)){
   forecast_rows[[q]]<-data.frame(target=target,test_year=ty,province=te$provincia,model=nm,
    observed=te[[target]],predicted=pred[[nm]],origin_weight=te$.weight,latest_training_year=max(tr$year));q<-q+1
  }
 }
 full<-fit_ra(dat,forms$Context_province);X<-full$x;ww<-full$prior.weights;pp<-fitted(full)
 bread<-solve(crossprod(X,X*as.numeric(ww*pp*(1-pp))))
 sg<-rowsum(X*as.numeric(ww*(full$y-pp)),dat$province,reorder=FALSE);G<-nrow(sg);N<-nrow(X);K<-ncol(X)
 V<-bread%*%crossprod(sg)%*%bread*G/(G-1)*(N-1)/(N-K)
 se<-sqrt(pmax(0,diag(V)));z<-qt(.975,G-1)
 coef_rows[[target]]<-data.frame(target=target,term=names(coef(full)),estimate=coef(full),province_cluster_se=se,lower=coef(full)-z*se,upper=coef(full)+z*se)
 latest<-as.data.frame(panel[year==2025]);nextdat<-latest
 for(v in c('interim_share','vacancy_share','funded_posts','filled_posts','rural_share','management_share','support_share'))nextdat[[paste0('lag_',v)]]<-latest[[v]]
 nextdat$lag_log_posts<-log2(latest$funded_posts);nextdat$year<-2026;nextdat$year_centered<-15
 nextpred<-data.frame(target=target,province=latest$provincia,origin_year=2025,projection_year=2026,
  last_observed_share=latest[[target]],context_model_projection=predict(full,nextdat,type='response'),persistence_projection=latest[[target]])
 write.csv(nextpred,paste0('outputs/ra/07_',target,'_2026_projection.csv'),row.names=FALSE,fileEncoding='UTF-8')
 fits_ra[[target]]<-list(model=full,vcov_province=V,formula=forms$Context_province)
}
forecasts<-as.data.table(rbindlist(forecast_rows))
score<-function(y,p,w)c(MAE_pp=100*weighted.mean(abs(y-p),w),RMSE_pp=100*sqrt(weighted.mean((y-p)^2,w)),Bias_pp=100*weighted.mean(p-y,w))
scores<-forecasts[,as.list(score(observed,predicted,origin_weight)),by=.(target,model)]
byyear<-forecasts[,as.list(score(observed,predicted,origin_weight)),by=.(target,model,test_year)]
unweighted<-forecasts[,as.list(score(observed,predicted,rep(1,.N))),by=.(target,model)]
write.csv(forecasts,'outputs/ra/04_rolling_year_predictions.csv',row.names=FALSE,fileEncoding='UTF-8')
write.csv(scores,'outputs/ra/05_rolling_year_validation.csv',row.names=FALSE)
write.csv(byyear,'outputs/ra/06_validation_by_test_year.csv',row.names=FALSE)
write.csv(rbindlist(coef_rows),'outputs/ra/08_province_cluster_coefficients.csv',row.names=FALSE)
write.csv(unweighted,'outputs/ra/09_equal_province_validation.csv',row.names=FALSE)
saveRDS(fits_ra,'outputs/ra/fitted_models.rds')
png('outputs/ra/figure_1_post_status_trends.png',width=1800,height=1000,res=150)
par(mfrow=c(1,2),mar=c(7,5,4,1));
for(target in c('interim_share','vacancy_share')){
 z<-national[year%in%c(2011,2015,2019,2023,2025)]
 barplot(z[[target]]*100,names.arg=z$year,col='#708DA5',ylab='Share of posts (%)',main=if(target=='interim_share')'Interim share of filled posts' else 'Vacant share of funded posts')
 mtext('Public primary posts. Annual snapshot, not teacher transitions.',side=1,line=4.5,cex=.75)
};dev.off()
png('outputs/ra/figure_2_forecast_validation.png',width=1800,height=1000,res=150)
par(mfrow=c(1,2),mar=c(8,5,4,1))
for(tg in c('interim_share','vacancy_share')){
 zz<-scores[target==tg];zz<-zz[match(c('Persistence','Autoregression','Context_province'),zz$model)]
 bp<-barplot(zz$MAE_pp,names.arg=c('Last year','Autoregression','Context + province'),cex.names=.8,col=c('#B6C2CB','#708DA5','#BFA16D'),ylab='Weighted MAE (percentage points)',ylim=c(0,max(zz$MAE_pp)*1.25),main=if(tg=='interim_share')'Interim-share forecast' else 'Vacancy-share forecast')
 text(bp,zz$MAE_pp,sprintf('%.2f',zz$MAE_pp),pos=3)
 mtext('Rolling tests: 2021–2025. All inputs precede the test year.',side=1,line=5,cex=.75)
};dev.off()
print(scores)
