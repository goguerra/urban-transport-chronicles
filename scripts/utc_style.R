# UTC visual standards v1.0
utc_colors <- c("#174C49", "#B37C38", "#416B91", "#A34E49", "#82958E")
theme_utc <- function(base_size = 11) {
  ggplot2::theme_minimal(base_size = base_size) +
    ggplot2::theme(
      plot.background = ggplot2::element_rect(fill="#FAF9F5", colour=NA),
      panel.background = ggplot2::element_rect(fill="#FAF9F5", colour=NA),
      text = ggplot2::element_text(colour="#202D2B"),
      plot.title = ggplot2::element_text(family="serif", face="bold"),
      panel.grid.major.x = ggplot2::element_blank(),
      panel.grid.minor = ggplot2::element_blank(),
      panel.grid.major.y = ggplot2::element_line(colour="#DADDD5"),
      plot.caption = ggplot2::element_text(hjust=0, colour="#52645F")
    )
}
