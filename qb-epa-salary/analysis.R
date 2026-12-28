# Portfolio adaptation of the March 2026 R Markdown report.
# install.packages(c("tidyverse", "readxl"))
library(tidyverse)
library(readxl)

data <- read_excel("NFLQBS1.xlsx") |>
  drop_na(Name, TotalEPA, AnnualSalary)
stopifnot(!anyDuplicated(data$Name))

cat("Quarterbacks:", nrow(data), "\n")
cat("Teams:", n_distinct(data$Team), "\n")
fit <- lm(AnnualSalary ~ TotalEPA, data = data)
print(summary(fit))
cat("Pearson correlation:", cor(data$TotalEPA, data$AnnualSalary), "\n")

name_epa <- data |>
  group_by(Name, TotalEPA, AnnualSalary) |>
  summarise(n = n(), .groups = "drop") |>
  mutate(percent = n / sum(n))

plot <- ggplot(data, aes(x = TotalEPA, y = AnnualSalary)) +
  geom_point(size = 3) +
  geom_text(aes(label = Name), vjust = -0.7, size = 3, check_overlap = TRUE) +
  geom_smooth(method = "lm", se = FALSE) +
  labs(title = "Total EPA vs Annual Salary",
       x = "Total EPA", y = "Annual Salary (Millions)") +
  theme_minimal()
print(plot)
ggsave("epa_salary_regression.png", plot, width = 12, height = 7.5, dpi = 160)
