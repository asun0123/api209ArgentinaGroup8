# Parse all R sources without running data-dependent analyses.
files <- list.files('.',pattern='\\.[Rr]$',recursive=TRUE,full.names=TRUE)
files <- files[!grepl('/\\.venv/',files)]
for (f in files) parse(file=f,encoding='UTF-8')
cat('R syntax checked:',length(files),'files\n')
