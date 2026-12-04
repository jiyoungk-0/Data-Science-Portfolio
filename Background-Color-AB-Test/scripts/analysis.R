# Background colour A/B test: white (A) vs black (B)
# Run from the project folder:  Rscript scripts/analysis.R

suppressPackageStartupMessages({
  library(dplyr)
  library(ggplot2)
  library(scales)
  library(tidyr)
})

ab <- read.csv("data/ab_testing.csv", check.names = TRUE) %>%
  mutate(Converted = as.integer(Conversion == "Yes"))

# 0. Data checks -------------------------------------------------------------
cat(sprintf("Rows: %d, unique user IDs: %d\n", nrow(ab), length(unique(ab$User.ID))))
cat(sprintf("Missing values: %d\n", sum(is.na(ab))))
print(table(ab$Group))
# Sample ratio check: is the A/B split consistent with 50:50?
cat(sprintf("Group split vs 50:50 p = %.2f\n", chisq.test(table(ab$Group))$p.value))

# 1. Conversion rate by group ----------------------------------------------
by_group <- ab %>%
  group_by(Group) %>%
  summarise(Users = n(), Conversions = sum(Converted), Rate = mean(Converted), .groups = "drop")
print(by_group)

# 2. Significance test and effect size --------------------------------------
# prop.test compares the first group with the second, so put B first
# to get the difference as B - A.
b <- by_group %>% filter(Group == "B")
a <- by_group %>% filter(Group == "A")
test <- prop.test(c(b$Conversions, a$Conversions), c(b$Users, a$Users), correct = FALSE)
print(test)

lift_pp  <- (b$Rate - a$Rate) * 100
lift_rel <- b$Rate / a$Rate
ci_pp    <- test$conf.int * 100
cat(sprintf("\nAbsolute lift: %.1f pp (95%% CI %.1f to %.1f pp)\n", lift_pp, ci_pp[1], ci_pp[2]))
cat(sprintf("Relative lift: %.2fx\n", lift_rel))
cat(sprintf("Extra conversions per 10,000 visitors: about %.0f\n", lift_pp * 100))

# 3. Bar chart --------------------------------------------------------------
dir.create("assets", showWarnings = FALSE)
p <- ggplot(by_group, aes(x = Group, y = Rate, fill = Group)) +
  geom_col(width = 0.6) +
  geom_text(aes(label = percent(Rate, accuracy = 0.1)), vjust = -0.5, size = 4) +
  scale_fill_manual(values = c(A = "#B8C2D1", B = "#1F2733"), guide = "none") +
  scale_y_continuous(labels = percent, limits = c(0, 0.2)) +
  scale_x_discrete(labels = c(A = "A (white)", B = "B (black)")) +
  labs(title = "Conversion rate by group", x = NULL, y = "Conversion rate") +
  theme_minimal()
ggsave("assets/conversion_rate_by_group.png", p, width = 5, height = 4, dpi = 150, bg = "white")

# 4. By device: is the effect the same on desktop and mobile? ---------------
by_device <- ab %>%
  group_by(Device, Group) %>%
  summarise(Users = n(), Conversions = sum(Converted), Rate = mean(Converted), .groups = "drop")
print(by_device)

device_lift <- by_device %>%
  group_by(Device) %>%
  summarise(Lift_pp = (Rate[Group == "B"] - Rate[Group == "A"]) * 100, .groups = "drop")
print(device_lift)

# Interaction test: does the B effect differ by device?
m <- glm(Converted ~ Group * Device, data = ab, family = binomial)
print(summary(m)$coefficients)

# 5. By location -------------------------------------------------------------
by_location <- ab %>%
  group_by(Location, Group) %>%
  summarise(Users = n(), Rate = mean(Converted), .groups = "drop") %>%
  pivot_wider(names_from = Group, values_from = c(Users, Rate)) %>%
  mutate(Lift_pp = (Rate_B - Rate_A) * 100)
print(by_location)

# 6. Were the groups split evenly? (sanity check) ----------------------------
# Compare who ended up in each group, using traits the background colour
# cannot change: device and region.
print(round(prop.table(table(ab$Group, ab$Device), 1), 3))
print(round(prop.table(table(ab$Group, ab$Location), 1), 3))
cat(sprintf("Device mix difference p = %.3f\n", chisq.test(table(ab$Group, ab$Device))$p.value))
cat(sprintf("Region mix difference p = %.3f\n", chisq.test(table(ab$Group, ab$Location))$p.value))

# 7. Engagement: did the black background change how people browse? -------
engagement <- ab %>%
  group_by(Group) %>%
  summarise(Avg_page_views = mean(Page.Views),
            Avg_time_spent = mean(Time.Spent), .groups = "drop")
print(engagement)
cat(sprintf("Page views difference p = %.3f\n", t.test(Page.Views ~ Group, data = ab)$p.value))
cat(sprintf("Time spent difference p = %.3f\n", t.test(Time.Spent ~ Group, data = ab)$p.value))

# 8. At the same level of browsing, does B still convert more? --------------
by_pv <- ab %>%
  mutate(Page_views_band = cut(Page.Views, c(0, 4, 8, 11, 14), include.lowest = TRUE)) %>%
  group_by(Page_views_band, Group) %>%
  summarise(Rate = mean(Converted), .groups = "drop") %>%
  pivot_wider(names_from = Group, values_from = Rate)
print(by_pv)

by_time <- ab %>%
  mutate(Time_band = cut(Time.Spent, quantile(Time.Spent, 0:4 / 4), include.lowest = TRUE)) %>%
  group_by(Time_band, Group) %>%
  summarise(Rate = mean(Converted), .groups = "drop") %>%
  pivot_wider(names_from = Group, values_from = Rate)
print(by_time)

# Group effect after accounting for browsing
m2 <- glm(Converted ~ Group + Page.Views + Time.Spent, data = ab, family = binomial)
print(summary(m2)$coefficients)
