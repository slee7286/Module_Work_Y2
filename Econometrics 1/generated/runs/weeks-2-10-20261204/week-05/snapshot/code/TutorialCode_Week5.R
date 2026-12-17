# Econometrics I: Week 5 -- The Hajj lottery
# Run the whole file with RStudio's Source button, or:
# source("/Users/angelicabozzi/Desktop/HajjIV/TutorialCode_Week5.R")

# Change this path only if you move the HajjIV folder.
data_dir <- "/Users/angelicabozzi/Desktop/HajjIV"

required_packages <- c("AER", "knitr")
missing_packages <- required_packages[
  !vapply(required_packages, requireNamespace, logical(1), quietly = TRUE)
]
if (length(missing_packages)) {
  stop("Install the following R packages first: ",
       paste(missing_packages, collapse = ", "))
}

# The supplied .RData and HajjLottery.dta contain the same 1,605 observations.
# Use the .RData requested in the tutorial; no Stata import package is needed.
# Load into a separate environment so that existing workspace objects are safe.
hajj_input <- new.env()
load(file.path(data_dir, "HajjLottery.RData"), envir = hajj_input)
hajj <- as.data.frame(hajj_input$data)
required_variables <- c("y", "LotterySuccess", "AttendedHajj", "Urban")
stopifnot(all(required_variables %in% names(hajj)))

# (i) Replicate the five columns of the lecture table.
# Twelve respondents have missing y, but observed attendance and lottery status.
# Keep all available observations for column 1; select the y sample separately.
first_stage <- lm(AttendedHajj ~ LotterySuccess, data = hajj)
outcome_data <- hajj[
  complete.cases(hajj[c("y", "AttendedHajj", "LotterySuccess")]),
]

# Column 2 is an OLS regression, labelled "Second stage" in the lecture table.
# It uses actual attendance, so it is not the second step of 2SLS.
ols_estimation <- lm(y ~ AttendedHajj, data = outcome_data)
reduced_form <- lm(y ~ LotterySuccess, data = outcome_data)
iv_estimation <- AER::ivreg(
  y ~ AttendedHajj | LotterySuccess, data = outcome_data
)

# For exact equality with IV, estimate the control-function first stage on the
# same observations as the outcome regression (1,593), rather than column 1's
# full sample (1,605). The lecture's coefficients still match to two decimals.
first_stage_common <- lm(AttendedHajj ~ LotterySuccess, data = outcome_data)
outcome_data$first_stage_residuals <- residuals(first_stage_common)
control_function <- lm(
  y ~ AttendedHajj + first_stage_residuals, data = outcome_data
)

models <- list(
  "First stage (1)" = first_stage,
  "OLS (2)" = ols_estimation,
  "Reduced form (3)" = reduced_form,
  "IV (4)" = iv_estimation,
  "Control function (5)" = control_function
)
terms <- c("LotterySuccess", "AttendedHajj", "first_stage_residuals", "(Intercept)")
results <- data.frame(
  Term = c("Dummy: Lottery success", "Dummy: Attended Hajj",
           "First-stage residuals", "Constant", "Observations"),
  check.names = FALSE
)

for (model_name in names(models)) {
  model <- models[[model_name]]
  coefficients <- coef(summary(model))
  cells <- vapply(terms, function(term) {
    if (!term %in% rownames(coefficients)) return("")
    p <- coefficients[term, 4]
    stars <- if (p < 0.001) "***" else if (p < 0.01) "**" else if (p < 0.05) "*" else ""
    sprintf("%.2f%s (%.2f)", coefficients[term, 1], stars, coefficients[term, 2])
  }, character(1))
  results[[model_name]] <- c(cells, as.character(nobs(model)))
}

cat("\n(i) Lecture table: coefficients and conventional standard errors\n")
print(knitr::kable(results, format = "simple", align = c("l", rep("r", 5))))
cat("\nStars: * p < 0.05; ** p < 0.01; *** p < 0.001.\n",
    "The lecture used standard errors clustered by clusterid.\n",
    "That identifier is absent from the four-variable teaching dataset,\n",
    "so standard errors and stars can differ, as the question allows.\n",
    "Samples: ", nobs(first_stage), " in column 1 and ",
    nobs(iv_estimation), " in the outcome regressions.\n", sep = "")

# (ii) Manual two-stage least squares.
# Both stages must use the same observations as ivreg.
outcome_data$AttendedHajj_hat <- fitted(first_stage_common)
manual_second_stage <- lm(y ~ AttendedHajj_hat, data = outcome_data)

point_estimates <- data.frame(
  Method = c("Manual 2SLS", "AER::ivreg", "Control function"),
  Intercept = c(coef(manual_second_stage)[["(Intercept)"]],
                coef(iv_estimation)[["(Intercept)"]],
                coef(control_function)[["(Intercept)"]]),
  Attendance = c(coef(manual_second_stage)[["AttendedHajj_hat"]],
                 coef(iv_estimation)[["AttendedHajj"]],
                 coef(control_function)[["AttendedHajj"]])
)
wald_estimate <- unname(
  coef(reduced_form)["LotterySuccess"] /
    coef(first_stage_common)["LotterySuccess"]
)
stopifnot(
  max(abs(point_estimates$Intercept - point_estimates$Intercept[2])) < 1e-10,
  max(abs(point_estimates$Attendance - point_estimates$Attendance[2])) < 1e-10,
  abs(wald_estimate - coef(iv_estimation)[["AttendedHajj"]]) < 1e-10
)

cat("\n(ii) Identical point estimates\n")
print(point_estimates, row.names = FALSE, digits = 8)
cat(sprintf("Wald ratio, using the common sample: %.8f\n", wald_estimate))
cat("Use ivreg standard errors for IV inference. The ordinary lm standard\n",
    "errors from the manual second stage are not valid 2SLS standard errors.\n",
    sep = "")
print(summary(iv_estimation))

# (iii) Urban residents in the sample and among compliers.
# This exercise does not use y, so keep respondents whose y is missing.
urban_share <- mean(hajj$Urban, na.rm = TRUE)
urban_data <- hajj[
  complete.cases(hajj[c("Urban", "AttendedHajj", "LotterySuccess")]),
]
# The question calls attendance Hajj2006; its name in the data is AttendedHajj.
urban_data$UrbanHajj <- urban_data$Urban * urban_data$AttendedHajj
urban_iv <- AER::ivreg(
  UrbanHajj ~ AttendedHajj | LotterySuccess, data = urban_data
)
urban_complier_share <- coef(urban_iv)[["AttendedHajj"]]

cat("\n(iii) Urban residents\n")
cat(sprintf("Sample urban share: %d / %d = %.6f (%.2f%%).\n",
            sum(hajj$Urban == 1, na.rm = TRUE), sum(!is.na(hajj$Urban)),
            urban_share, 100 * urban_share))
cat(sprintf("Urban share among compliers: %.6f (%.2f%%); N = %d.\n",
            urban_complier_share, 100 * urban_complier_share, nobs(urban_iv)))
print(summary(urban_iv))
cat("With random lottery assignment, exclusion, monotonicity and a relevant\n",
    "instrument, IV identifies E[Urban | complier] when Urban is unchanged\n",
    "by assignment or attendance. For the constructed outcome Y* = Urban * D,\n",
    "Y*(1) - Y*(0) = Urban. The resulting LATE is the urban share among\n",
    "compliers, not an effect of Hajj attendance on urban residence.\n", sep = "")

cat("\nWeek 5 completed. All point-estimate equality checks passed.\n")
