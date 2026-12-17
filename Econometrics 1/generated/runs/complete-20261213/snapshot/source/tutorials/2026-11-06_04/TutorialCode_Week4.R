# Week 4 only. In RStudio, click Source to run all sections.
# Clear workspace
rm(list = ls())

# Load the packages
library(dplyr)
library(ggplot2)
library(stargazer)


#4.1 Remember to change to your directory
# load the data
load("/Users/angelicabozzi/Desktop/PakistanMicrofinance.RData")


# 4.1: Descriptive Statistics
# Balance table of baseline variables by treatment group
colnames(PakistanTeachingData)
balance_table <- PakistanTeachingData %>%
  group_by(Treated) %>%
  summarise(
    BaselineBusinessAssets = mean(BaselineBusinessAssets, na.rm = TRUE),
    BaselineBusinessRevenue = mean(BaselineBusinessRevenue, na.rm = TRUE),
    BaselineTransportSector = mean(BaselineTransportSector, na.rm = TRUE),
    BaselineManagementQuality = mean(BaselineManagementQuality, na.rm = TRUE),
    BaselineHouseholdConsumption = mean(BaselineHouseholdConsumption, na.rm = TRUE),
    BaselineSchoolingExpenditure = mean(BaselineSchoolingExpenditure, na.rm = TRUE)
  )
stargazer(as.data.frame(balance_table), summary = FALSE, type = "text", title = "Balance Table of Baseline Variables by Treatment Group")
print(balance_table)

# 4.2: Baseline CDFs
# ecdf handles tied asset values correctly and excludes missing values.
# Keep one row per participant, with CDF values only for their group.
PakistanTeachingData_plot <- PakistanTeachingData %>%
  group_by(Treated) %>%
  mutate(
    baseline_cdf = ecdf(BaselineBusinessAssets)(BaselineBusinessAssets),
    current_cdf = ecdf(BusinessAssets)(BusinessAssets),
    BaselineAssetsCDF0 = ifelse(Treated == 0, baseline_cdf, NA_real_),
    BaselineAssetsCDF1 = ifelse(Treated == 1, baseline_cdf, NA_real_),
    AssetsCDF0 = ifelse(Treated == 0, current_cdf, NA_real_),
    AssetsCDF1 = ifelse(Treated == 1, current_cdf, NA_real_)
  ) %>%
  ungroup()

baseline_plot <- ggplot(
  filter(PakistanTeachingData_plot, !is.na(BaselineBusinessAssets)),
  aes(x = BaselineBusinessAssets, y = baseline_cdf,
      color = factor(Treated, levels = c(0, 1), labels = c("Control", "Treated")))
) +
  geom_step() +
  labs(title = "CDFs of Baseline Business Assets",
       x = "Business Assets", y = "Cumulative Probability", color = "Group") +
  scale_color_manual(values = c("Control" = "blue", "Treated" = "red")) +
  scale_y_continuous(limits = c(0, 1)) +
  theme_minimal()
print(baseline_plot)

# 4.3: Follow-up CDFs
followup_plot <- ggplot(
  filter(PakistanTeachingData_plot, !is.na(BusinessAssets)),
  aes(x = BusinessAssets, y = current_cdf,
      color = factor(Treated, levels = c(0, 1), labels = c("Control", "Treated")))
) +
  geom_step() +
  labs(title = "CDFs of Current Business Assets",
       x = "Business Assets", y = "Cumulative Probability", color = "Group") +
  scale_color_manual(values = c("Control" = "blue", "Treated" = "red")) +
  scale_y_continuous(limits = c(0, 1)) +
  theme_minimal()
print(followup_plot)

#4.4 
# Run the regression
model <- lm(BusinessAssets ~ Treated, data = PakistanTeachingData)

# Show the results
print(summary(model))


