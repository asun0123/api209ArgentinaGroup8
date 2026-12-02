cache<-'data/pisa_career_schools.rds';pisa_root<-Sys.getenv('PISA_ROOT',unset='../PISA')
if(!file.exists(cache)||Sys.getenv('REBUILD_CACHE')=='1'){
 sf<-list.files(pisa_root,pattern='^CY08MSP_SCH_QQQ.dta$',recursive=TRUE,full.names=TRUE)
 tf<-file.path(pisa_root,'cy08msp_stu_qqq-020.dta');stopifnot(length(sf)==1,file.exists(tf))
 keep<-c('CNT','CNTSCHID','ESCS','W_FSTUWT',paste0('W_FSTURWT',1:80))
 st<-haven::read_dta(tf,col_select=tidyselect::all_of(keep));st<-as.data.frame(st[as.character(st$CNT)=='ARG',]);st$CNT<-NULL
 for(v in names(st))st[[v]]<-as.numeric(st[[v]])
 scols<-c('CNT','CNTSCHID','SCHLTYPE','SCHSIZE','SC001Q01TA','SC201Q03JA','SC037Q08TA','SC183Q03JA',paste0('SC193Q0',1:7,'WA'))
 sc<-haven::read_dta(sf,col_select=tidyselect::all_of(scols));sc<-sc[as.character(sc$CNT)=='ARG',];sc$CNT<-NULL
 labels<-data.frame(variable=names(sc),original_label=sapply(sc,function(x)as.character(attr(x,'label'))))
 sc<-as.data.frame(lapply(sc,as.numeric));stopifnot(nrow(sc)==457,!anyDuplicated(sc$CNTSCHID))
 W<-as.matrix(st[c('W_FSTUWT',paste0('W_FSTURWT',1:80))]);ok<-is.finite(st$ESCS)
 SW<-rowsum(W,st$CNTSCHID);den<-rowsum(W*as.numeric(ok),st$CNTSCHID)
 means<-rowsum(W*ifelse(ok,st$ESCS,0),st$CNTSCHID)/den
 ix<-match(sc$CNTSCHID,as.numeric(rownames(SW)))
 sc$student_weight<-SW[ix,1];sc$school_escs<-means[ix,1]
 for(r in 1:80){sc[[paste0('rep_weight_',r)]]<-SW[ix,r+1];sc[[paste0('rep_escs_',r)]]<-means[ix,r+1]}
 saveRDS(sc,cache);write.csv(labels,'data/pisa_original_labels.csv',row.names=FALSE)
 write.csv(data.frame(role=c('PISA student weights and ESCS','PISA school career items'),filename=basename(c(tf,sf)),md5=unname(tools::md5sum(c(tf,sf)))),
  'data/pisa_source_manifest.csv',row.names=FALSE)
}
pisa_sch<-readRDS(cache)
pisa_sch$public<-pisa_sch$SCHLTYPE%in%3
binary<-function(x)ifelse(x%in%3:4,1L,ifelse(x%in%1:2,0L,NA_integer_))
pisa_sch$promotion_link<-binary(pisa_sch$SC193Q04WA)
pisa_sch$public_recognition<-binary(pisa_sch$SC193Q05WA)
pisa_sch$attractive_responsibilities<-binary(pisa_sch$SC193Q06WA)
pisa_sch$salary_link<-binary(pisa_sch$SC193Q01WA)
pisa_sch$bonus_link<-binary(pisa_sch$SC193Q02WA)
pisa_sch$pd_link<-binary(pisa_sch$SC193Q03WA)
pisa_sch$school_initiatives<-binary(pisa_sch$SC193Q07WA)
pisa_sch$frequent_feedback<-factor(ifelse(pisa_sch$SC201Q03JA%in%3:5,'At_least_monthly',ifelse(pisa_sch$SC201Q03JA%in%1:2,'Less_than_monthly',NA)),levels=c('Less_than_monthly','At_least_monthly'))
pisa_sch$mentoring<-factor(ifelse(pisa_sch$SC037Q08TA%in%1:2,'Yes',ifelse(pisa_sch$SC037Q08TA%in%3,'No',NA)),levels=c('No','Yes'))
pisa_sch$workshop<-factor(ifelse(pisa_sch$SC183Q03JA%in%1,'Yes',ifelse(pisa_sch$SC183Q03JA%in%2,'No',NA)),levels=c('No','Yes'))
pisa_sch$community<-factor(ifelse(pisa_sch$SC001Q01TA%in%1:2,'Rural_small_town',ifelse(pisa_sch$SC001Q01TA%in%3,'Town',ifelse(pisa_sch$SC001Q01TA%in%4:6,'City',NA))),levels=c('City','Town','Rural_small_town'))
pisa_sch$log_school_size<-ifelse(pisa_sch$SCHSIZE>0,log2(pisa_sch$SCHSIZE),NA_real_)
repcols_pisa<-paste0('rep_weight_',1:80)
source('scripts/pisa_helpers.R',encoding='UTF-8')
