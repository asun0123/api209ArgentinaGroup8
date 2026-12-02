# Open Training_Motivation_Logit.Rproj before sourcing this file.
# Command line: Rscript run_analysis.R [project_directory]
args <- commandArgs(trailingOnly=TRUE)
if (length(args)) setwd(normalizePath(args[1],mustWork=TRUE))
if (!file.exists('scripts/01_motivation_logit.R')) stop('Open the .Rproj or pass the project directory.')
source('scripts/01_motivation_logit.R',encoding='UTF-8')
