library(data.table)
ra_root<-Sys.getenv('RA_ROOT',unset='../RA')
cache<-'data/ra_province_primary_panel.rds'
if (!file.exists(cache) && file.exists('data/ra_province_primary_panel.csv') && Sys.getenv('REBUILD_CACHE')!='1') saveRDS(as.data.frame(fread('data/ra_province_primary_panel.csv',encoding='UTF-8')),cache)
if(!file.exists(cache)||Sys.getenv('REBUILD_CACHE')=='1'){
 panels<-list();role_rows<-list();audit<-list();sources<-list()
 for(yr in 2011:2025){
  ff<-list.files(file.path(ra_root,yr),pattern='(CargosBis|Base 4Bis- Cargos)\\.csv$',full.names=TRUE)
  stopifnot(length(ff)==1)
  message('Preparing RA province aggregates: ',yr)
  dd<-fread(ff,sep=';',encoding='UTF-8',colClasses='character',showProgress=FALSE,na.strings=NULL)
  setnames(dd,names(dd),trimws(gsub('^\ufeff','',names(dd))))
  need<-c('ID','provincia','sector','ambito','nivel','tipo','categoria','cargo','planta_tipo','total')
  stopifnot(all(need%in%names(dd)))
  repaired_cells<-0L
  for(v in need){
   vv<-trimws(dd[[v]]);bad<-grepl('Ã|Â',vv)
   if(any(bad)){
    fixed<-iconv(vv[bad],from='UTF-8',to='latin1')
    fallback<-is.na(fixed)
    if(any(fallback))fixed[fallback]<-iconv(vv[bad][fallback],from='UTF-8',to='CP1252')
    Encoding(fixed)<-'UTF-8'
    stopifnot(all(!is.na(fixed)),all(validUTF8(fixed)))
    vv[bad]<-fixed;repaired_cells<-repaired_cells+sum(bad)
   }
   set(dd,j=v,value=vv)
  }
  z<-dd[sector=='Estatal'&nivel=='Primaria'&tipo=='Cargos']
  statuses<-c('Planta Funcional - Titular','Planta Funcional - Interinos','Planta Funcional - Sin Cubrir')
  z<-z[planta_tipo%in%statuses]
  z[,count:=suppressWarnings(as.numeric(total))]
  z[,invalid:=!is.finite(count)|count<0|abs(count-round(count))>1e-8]
  aa<-z[,.(source_rows=.N,invalid_rows=sum(invalid)),by=provincia]
  stopifnot(nrow(aa)==24)
  audit[[as.character(yr)]]<-data.frame(year=yr,as.data.frame(aa))
  sums<-z[invalid==FALSE,.(posts=sum(count)),by=.(provincia,planta_tipo)]
  grid<-CJ(provincia=sort(unique(z$provincia)),planta_tipo=statuses)
  sums<-merge(grid,sums,all.x=TRUE,by=c('provincia','planta_tipo'));sums[is.na(posts),posts:=0]
  wide<-dcast(sums,provincia~planta_tipo,value.var='posts')
  setnames(wide,statuses,c('permanent_posts','interim_posts','vacant_posts'))
  filled<-z[invalid==FALSE&planta_tipo%in%statuses[1:2],.(rural_posts=sum(count[ambito%in%c('Rural Disperso','Rural Aglomerado','Rural')]),
    classified_area_posts=sum(count[ambito%in%c('Rural Disperso','Rural Aglomerado','Rural','Urbano')]),
    management_posts=sum(count[categoria=='Dirección']),support_posts=sum(count[categoria=='Apoyo']),
    classroom_posts=sum(count[categoria=='Frente a Alumnos']),sole_teacher_posts=sum(count[categoria=='Personal único'])),by=provincia]
  wide<-merge(wide,filled,by='provincia',all.x=TRUE);wide<-merge(wide,aa,by='provincia',all.x=TRUE)
  wide[,`:=`(year=yr,filled_posts=permanent_posts+interim_posts,funded_posts=permanent_posts+interim_posts+vacant_posts)]
  wide[,`:=`(interim_share=interim_posts/filled_posts,vacancy_share=vacant_posts/funded_posts,
   rural_share=rural_posts/filled_posts,management_share=management_posts/filled_posts,support_share=support_posts/filled_posts)]
  wide[invalid_rows>0,c('interim_share','vacancy_share','rural_share','management_share','support_share'):=NA_real_]
  stopifnot(all(wide$filled_posts>0),all(wide$funded_posts>0),all(wide$classified_area_posts==wide$filled_posts))
  panels[[as.character(yr)]]<-as.data.frame(wide)
  role_rows[[as.character(yr)]]<-as.data.frame(z[invalid==FALSE,.(posts=sum(count)),by=.(provincia,categoria,cargo,planta_tipo)])
  role_rows[[as.character(yr)]]$year<-yr
  sources[[as.character(yr)]]<-data.frame(source_role='RA supplied primary public post extract',year=yr,filename=basename(ff),md5=unname(tools::md5sum(ff)),bytes=file.info(ff)$size,repaired_encoding_cells=repaired_cells)
 }
 panel<-rbindlist(panels);setorder(panel,provincia,year)
 saveRDS(as.data.frame(panel),cache)
 write.csv(rbindlist(role_rows),'data/ra_role_counts.csv',row.names=FALSE,fileEncoding='UTF-8')
 write.csv(rbindlist(audit),'data/ra_import_audit.csv',row.names=FALSE)
 write.csv(rbindlist(sources),'data/ra_source_manifest.csv',row.names=FALSE)
}
panel<-as.data.table(readRDS(cache));setorder(panel,provincia,year)
stopifnot(nrow(panel)==360,uniqueN(panel$provincia)==24,!anyDuplicated(panel[,.(provincia,year)]))
write.csv(panel,'outputs/ra/01_province_primary_panel.csv',row.names=FALSE,fileEncoding='UTF-8')
national<-panel[,.(permanent_posts=sum(permanent_posts),interim_posts=sum(interim_posts),vacant_posts=sum(vacant_posts),
 filled_posts=sum(filled_posts),funded_posts=sum(funded_posts),classroom_posts=sum(classroom_posts),management_posts=sum(management_posts),
 support_posts=sum(support_posts),sole_teacher_posts=sum(sole_teacher_posts)),by=year]
national[,`:=`(interim_share=interim_posts/filled_posts,vacancy_share=vacant_posts/funded_posts)]
write.csv(national,'outputs/ra/02_national_post_trends.csv',row.names=FALSE)
if (file.exists('data/ra_role_counts.csv')) {
 role_source<-fread('data/ra_role_counts.csv',encoding='UTF-8',showProgress=FALSE)
 role_latest<-role_source[year==2025,.(posts=sum(posts)),by=.(categoria,cargo,planta_tipo)]
 write.csv(role_latest,'outputs/ra/03_latest_role_inventory.csv',row.names=FALSE,fileEncoding='UTF-8')
}
