# =====================================================================
# 
# Econometrics I -- Class 1: Simple Linear Regression
# R code for the class exercises
#
# Lines like "# [name]" mark the code shown in the solutions PDF:
# they are just comments, you can ignore them.
#
# =====================================================================

library(ggplot2)
dir.create("output", showWarnings = FALSE)   # folder for the figures


# =====================================================================
# 
# CODING EXERCISES
#
# =====================================================================

# [ex11load]
# Load the data. Change the path to the folder where you saved the file
# (or in RStudio: Session > Set Working Directory > Choose Directory...)

load("../data/PakistanMicrofinance.RData")

# The file contains a data frame called PakistanTeachingData

y <- PakistanTeachingData$LogBusinessRevenue_MeanZero
x <- PakistanTeachingData$LogBusinessAssets_MeanZero
N <- length(y)
# [ex11loadend]


# ---------------------------------------------------------------------
#
# Coding Exercise 1.1: Simple Linear Regression
#
# ---------------------------------------------------------------------

# [ex11lm]
# The variables are demeaned, so there is no intercept: "- 1" removes it

model <- lm(LogBusinessRevenue_MeanZero ~ LogBusinessAssets_MeanZero - 1,
            data = PakistanTeachingData)
summary(model)
# [ex11lmend]


# [ex11formula]
# Formula from the lecture: beta_hat = sum(x*y) / sum(x^2)

beta_hat <- sum(x * y) / sum(x^2)
beta_hat          # same as the estimate from lm()
# [ex11formulaend]


# ---------------------------------------------------------------------
#
# Coding Exercise 1.2: Scatterplot with the regression line
#
# ---------------------------------------------------------------------

# [ex12]
ggplot(PakistanTeachingData,
       aes(x = LogBusinessAssets_MeanZero, y = LogBusinessRevenue_MeanZero)) +
  geom_point(colour = "dodgerblue") +
  geom_smooth(method = "lm", formula = y ~ x - 1, se = FALSE,
              colour = "deeppink3") +
  labs(x = "Log(Total Business Assets): Demeaned",
       y = "Log(Monthly Business Revenue): Demeaned") +
  theme_classic()

# Save the figure

ggsave("output/class01_scatter.pdf", width = 5.5, height = 4)
# [ex12end]


# =====================================================================
#
# DISCUSSION EXERCISES
#
# =====================================================================

# ---------------------------------------------------------------------
#
# Discussion Exercise 1.1: Two researchers
#
# ---------------------------------------------------------------------

# [d11]
beta <- c(A = 0.210, B = 0.290)
se   <- c(A = 0.020, B = 0.090)

# 95% confidence intervals: beta +/- 1.96 x SE

lower <- beta - 1.96 * se
upper <- beta + 1.96 * se
cbind(beta, lower, upper)
# [d11end]


# Coefficient plot

coefs <- data.frame(researcher = c("Researcher A\n(N = 650)",
                                   "Researcher B\n(N = 65)"),
                    beta = beta, lower = lower, upper = upper)

ggplot(coefs, aes(x = beta, y = researcher)) +
  geom_vline(xintercept = 0, linetype = "dashed") +
  geom_errorbar(aes(xmin = lower, xmax = upper), width = 0.15,
                colour = "dodgerblue") +
  geom_point(colour = "dodgerblue", size = 3) +
  labs(x = "Coefficient on Log(Total Business Assets) and 95% CI",
       y = NULL) +
  theme_classic(base_size = 13)

ggsave("output/class01_coefplot.pdf", width = 6, height = 3.5)


# =====================================================================
#
# Numbers for the solutions PDF (students can ignore this part)
#
# =====================================================================

macro <- function(name, value) sprintf("\\newcommand{\\%s}{%s}", name, value)

writeLines(c(
  macro("SLRN",    N),
  macro("SLRBeta", sprintf("%.4f", beta_hat)),
  macro("SLRSe",   sprintf("%.4f", summary(model)$coefficients[1, 2])),
  macro("CIAlow",  sprintf("%.3f", lower["A"])),
  macro("CIAupp",  sprintf("%.3f", upper["A"])),
  macro("CIBlow",  sprintf("%.3f", lower["B"])),
  macro("CIBupp",  sprintf("%.3f", upper["B"]))
), "output/class01_numbers.tex")
