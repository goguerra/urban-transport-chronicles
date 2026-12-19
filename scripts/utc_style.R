# UTC visual standards v2.0
utc_colors <- c("#141414", "#986815", "#416B91", "#174C49", "#A34E49")
theme_utc <- function(base_size = 11, base_family = "sans") {
  ggplot2::theme_minimal(base_size = base_size, base_family = base_family) +
    ggplot2::theme(
      plot.background = ggplot2::element_rect(fill="#FAF9F5", colour=NA),
      panel.background = ggplot2::element_rect(fill="#FAF9F5", colour=NA),
      text = ggplot2::element_text(colour="#141414"),
      plot.title = ggplot2::element_text(face="bold"),
      panel.grid.major.x = ggplot2::element_blank(),
      panel.grid.minor = ggplot2::element_blank(),
      panel.grid.major.y = ggplot2::element_line(colour="#DADDD5"),
      plot.caption = ggplot2::element_text(hjust=0, colour="#646464")
    )
}
