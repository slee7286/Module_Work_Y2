# =====================================================================
#
# Econometrics I -- Class 2: Ordinary Least Squares I
# R code for the class exercises
#
# Lines like "# [name]" mark the code shown in the solutions PDF:
# they are just comments, you can ignore them.
#
# =====================================================================

library(ggplot2)
library(plot3D)     # install.packages("plot3D") the first time
                    # Mac: also install XQuartz (www.xquartz.org), then log out and back in
dir.create("output", showWarnings = FALSE)   # folder for the figures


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
# Coding Exercise 2.1: 2D scatterplot with a dummy variable
#
# ---------------------------------------------------------------------

# [ex21reg]
# Same slope for all firms, different intercept for the transport sector
model_dummy <- lm(LogBusinessRevenue_MeanZero ~ LogBusinessAssets_MeanZero +
                    BaselineTransportSector,
                  data = PakistanTeachingData)
summary(model_dummy)
# [ex21regend]

# [ex21plot]
# The two regression lines: same slope, different intercepts
# b[1] = intercept, b[2] = slope on assets, b[3] = transport dummy
b <- as.numeric(coef(model_dummy))
lines_df <- data.frame(sector    = c("Transportation", "Not transportation"),
                       intercept = c(b[1] + b[3], b[1]),
                       slope     = b[2])

transport     <- subset(PakistanTeachingData, BaselineTransportSector == 1)
not_transport <- subset(PakistanTeachingData, BaselineTransportSector == 0)

ggplot(PakistanTeachingData,
       aes(x = LogBusinessAssets_MeanZero, y = LogBusinessRevenue_MeanZero)) +
  geom_point(data = not_transport, shape = 4, size = 1, colour = "grey60") +
  geom_point(data = transport, colour = "black") +
  geom_abline(data = lines_df,
              aes(intercept = intercept, slope = slope, colour = sector),
              linewidth = 0.8, key_glyph = "path") +
  scale_colour_manual(values = c("Transportation" = "blue",
                                 "Not transportation" = "red"),
                      breaks = c("Transportation", "Not transportation")) +
  labs(x = "Log(Total Business Assets): Demeaned",
       y = "Log(Monthly Business Revenue): Demeaned",
       colour = "Predicted revenues:") +
  theme_classic() +
  theme(legend.position = "bottom")

ggsave("output/class02_dummy.pdf", width = 6, height = 4.2)
# [ex21plotend]


# ---------------------------------------------------------------------
#
# Coding Exercise 2.2: 3D scatterplot and regression plane
#
# ---------------------------------------------------------------------

# [ex22reg]
model_3D <- lm(LogBusinessRevenue_MeanZero ~ LogBusinessAssets_MeanZero +
                 BaselineManagementQuality,
               data = PakistanTeachingData)
summary(model_3D)
# [ex22regend]

# [ex22grid]
# Short names for the three variables
assets     <- PakistanTeachingData$LogBusinessAssets_MeanZero
management <- PakistanTeachingData$BaselineManagementQuality
revenue    <- PakistanTeachingData$LogBusinessRevenue_MeanZero

# A 10 x 10 grid of (assets, management) values
grid <- mesh(seq(min(assets), max(assets), length.out = 10),
             seq(min(management), max(management), length.out = 10))

# Predicted revenue at each point of the grid: this is the regression plane
b     <- coef(model_3D)
plane <- b[1] + b[2] * grid$x + b[3] * grid$y
# [ex22gridend]

# [ex22plot]
# Step 1: the data points
scatter3D(assets, management, revenue,
          colvar = NULL, col = "dodgerblue", pch = 19, cex = 0.5,
          theta = 40, phi = 15, bty = "g", ticktype = "detailed",
          xlab = "Log assets", ylab = "Management quality",
          zlab = "Log revenue")

# Step 2: add the regression plane
surf3D(grid$x, grid$y, plane, add = TRUE,
       colvar = NULL, col = "deeppink3", alpha = 0.3, border = "deeppink3")

# Step 3: save the figure as a PDF
pdf("output/class02_3d.pdf", width = 7, height = 6)   # open an empty PDF file
plotdev()                                             # redraw the 3D figure in it
dev.off()                                             # close the file and save it
# [ex22plotend]


# =====================================================================
# Numbers for the solutions PDF (students can ignore this part)
# =====================================================================

macro <- function(name, value) sprintf("\\newcommand{\\%s}{%s}", name, value)
f3    <- function(v) sprintf("%.3f", v)

cf_dummy <- summary(model_dummy)$coefficients
cf_3D    <- summary(model_3D)$coefficients

writeLines(c(
  macro("DumSlope",       f3(cf_dummy[2, 1])),
  macro("DumSlopeSe",     f3(cf_dummy[2, 2])),
  macro("DumTransport",   f3(cf_dummy[3, 1])),
  macro("DumTransportSe", f3(cf_dummy[3, 2])),
  macro("MqAssets",       f3(cf_3D[2, 1])),
  macro("MqAssetsSe",     f3(cf_3D[2, 2])),
  macro("MqManag",        f3(cf_3D[3, 1])),
  macro("MqManagSe",      f3(cf_3D[3, 2]))
), "output/class02_numbers.tex")
