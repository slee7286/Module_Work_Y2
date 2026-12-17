# =====================================================================
#
# Econometrics I -- Class 3: Ordinary Least Squares II
# R code for the class exercises
#
# Lines like "# [name]" mark the code shown in the solutions PDF:
# they are just comments, you can ignore them.
#
# =====================================================================

dir.create("output", showWarnings = FALSE)   # folder for the output


# =====================================================================
#
# CODING EXERCISES
#
# =====================================================================

# [load]
# Load the data. Change the path to the folder where you saved the file
load("../data/PakistanMicrofinance.RData")
# [loadend]


# ---------------------------------------------------------------------
#
# Coding Exercise 3.1: The Gram matrix
#
# ---------------------------------------------------------------------

# [ex31reg]
# The regression from Lecture 2: revenue on assets and management quality
model <- lm(LogBusinessRevenue_MeanZero ~ LogBusinessAssets_MeanZero +
              BaselineManagementQuality,
            data = PakistanTeachingData)
summary(model)
# [ex31regend]

# [ex31gram]
# The design matrix X: one row per firm, one column per regressor
# (the first column is the constant: a column of ones)
X <- model.matrix(model)
head(X)

# The Gram matrix X'X: t() is the transpose, %*% is the matrix product
gram <- t(X) %*% X
gram
# [ex31gramend]


# ---------------------------------------------------------------------
#
# Coding Exercise 3.2: Frisch-Waugh-Lovell
#
# ---------------------------------------------------------------------

# [ex32]
# Step 1: regress revenue on management quality and save the residuals
resid_y <- lm(LogBusinessRevenue_MeanZero ~ BaselineManagementQuality,
              data = PakistanTeachingData)$residuals

# Step 2: regress assets on management quality and save the residuals
resid_x <- lm(LogBusinessAssets_MeanZero ~ BaselineManagementQuality,
              data = PakistanTeachingData)$residuals

# Step 3: regress the residualised revenue on the residualised assets
model_fwl <- lm(resid_y ~ resid_x)
summary(model_fwl)     # same coefficient on assets as in summary(model)
# [ex32end]

# [ex32mat]
# The same coefficient with matrices, using the formula from the lecture
y <- PakistanTeachingData$LogBusinessRevenue_MeanZero
X <- PakistanTeachingData$LogBusinessAssets_MeanZero
Z <- cbind(1, PakistanTeachingData$BaselineManagementQuality)  # constant and management quality

# The annihilator matrix M_Z = I - Z (Z'Z)^(-1) Z'; diag(N) is the N x N identity matrix
M_Z <- diag(nrow(Z)) - Z %*% solve(t(Z) %*% Z) %*% t(Z)

beta_mat <- solve(t(X) %*% M_Z %*% X) %*% t(X) %*% M_Z %*% y
beta_mat
# [ex32matend]


# =====================================================================
#
# DISCUSSION EXERCISES
#
# =====================================================================

# ---------------------------------------------------------------------
#
# Discussion Exercise 3.3: Four researchers disagree
#
# ---------------------------------------------------------------------

# [d33]
# Short names: y = revenue, x = assets, z = management quality
y <- PakistanTeachingData$LogBusinessRevenue_MeanZero
x <- PakistanTeachingData$LogBusinessAssets_MeanZero
z <- PakistanTeachingData$BaselineManagementQuality

# Anu: regress y on x and z
anu <- lm(y ~ x + z)

# Bala: predicted values from regressing x on z, then regress y on x and x_hat
x_hat <- lm(x ~ z)$fitted.values
bala  <- lm(y ~ x + x_hat)

# Cem: residuals from regressing x on z, then regress y on x_tilde
x_tilde <- lm(x ~ z)$residuals
cem     <- lm(y ~ x_tilde)

# Devi: also residualise y, then regress y_tilde on x_tilde
y_tilde <- lm(y ~ z)$residuals
devi    <- lm(y_tilde ~ x_tilde)

# Coefficient on x (or x_tilde) and its standard error: 2nd row of each table
summary(anu)$coefficients[2, 1:2]
summary(bala)$coefficients[2, 1:2]
summary(cem)$coefficients[2, 1:2]
summary(devi)$coefficients[2, 1:2]
# [d33end]


# =====================================================================
# Numbers for the solutions PDF (students can ignore this part)
# =====================================================================

macro <- function(name, value) sprintf("\\newcommand{\\%s}{%s}", name, value)
f2    <- function(v) sprintf("%.2f", v)
f3    <- function(v) sprintf("%.3f", v)
f4    <- function(v) sprintf("%.4f", v)

writeLines(c(
  macro("GramN",   sprintf("%.0f", gram[1, 1])),
  macro("GramX",   f2(abs(gram[1, 2]))),        # demeaned: 0 up to rounding
  macro("GramZ",   f2(gram[1, 3])),
  macro("GramXX",  f2(gram[2, 2])),
  macro("GramXZ",  f2(gram[2, 3])),
  macro("GramZZ",  f2(gram[3, 3])),
  macro("CoefConst", f4(coef(model)[1])),      # about zero: revenue and assets are demeaned
  macro("CoefX",   f3(coef(model)[2])),
  macro("CoefZ",   f4(coef(model)[3])),        # 0.0783, as in the table
  macro("CoefXMat", f3(beta_mat[1, 1])),
  macro("AnuSe",   f4(summary(anu)$coefficients[2, 2])),
  macro("BalaSe",  f4(summary(bala)$coefficients[2, 2])),
  macro("CemSe",   f4(summary(cem)$coefficients[2, 2])),
  macro("DeviSe",  f4(summary(devi)$coefficients[2, 2]))
), "output/class03_numbers.tex")
