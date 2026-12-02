# Open Teacher_Training_Gap.Rproj in RStudio, then source this file.
# Alternatively: Rscript run_analysis.R [project_directory]
args <- commandArgs(trailingOnly = TRUE)
if (length(args)) setwd(normalizePath(args[1], mustWork = TRUE))
if (!file.exists('scripts/01_training_gap_logit.R')) {
  stop('Open the .Rproj first, or pass the project directory to Rscript.')
}
source('scripts/01_training_gap_logit.R', encoding = 'UTF-8')
