# Independent base R check of the two additional examples, including Table 5.
# From the repository root, pass UCI's outer ZIP as the sole argument.
compare_interval <- function(difference, rows) {
    limits <- t.test(difference, conf.level = .90)$conf.int
    stopifnot(max(abs(rows$lo90 - limits[1])) < 1e-9,
              max(abs(rows$hi90 - limits[2])) < 1e-9)
    max(abs(limits))
}
check_rows <- function(x, rows) {
    n <- nrow(x)
    k <- ncol(x)
    a <- x[,1]
    b <- x[,2]
    endpoint <- compare_interval(b - a, rows)
    # Independently fit the additive model to obtain its residual SE.
    person <- factor(rep(seq_len(n), k))
    condition <- factor(rep(seq_len(k), each = n))
    fit <- lm(as.vector(x) ~ person + condition)
    scales <- c(stacked = sqrt(mean((x - rowMeans(x))^2)),
                residual = sigma(fit), reference = sd(a),
                d_z = sd(b-a), d_av = (sd(a) + sd(b))/2)
    ordered <- scales[rows$scale]
    stopifnot(nrow(rows)==5, setequal(names(scales), rows$scale),
              all(rows$k == k), max(abs(ordered - rows$s)) < 1e-9,
              max(abs(.2 * ordered - rows$raw_margin)) < 1e-9,
              all((.2 * ordered > endpoint) == as.logical(rows$equivalent)))
}
moderate <- read.csv("outputs/half_sd.csv")
# Orthogonal polynomial columns give a different construction with the same moments.
n <- 175
M <- poly(seq_len(n), degree=4) %*% chol((diag(4) + 1)/2) * sqrt(n-1)
for (shift in c(0, .5)) {
    x <- M
    x[,4] <- x[,4] + shift
    check_rows(x, moderate[moderate$shift_sd == shift,])
}
stopifnot(nrow(moderate) == 10)
message("Half-SD example verified across all five scales.")

check_activity <- function(file) {
    tmp <- tempfile()
    dir.create(tmp)
    on.exit(unlink(tmp, recursive=TRUE))
    inner <- "UCI HAR Dataset.zip"
    if (inner %in% unzip(file, list=TRUE)$Name) {
        unzip(file, files=inner, exdir=tmp)
        file <- file.path(tmp, inner)
    }
    read_source <- function(path, ...) {
        member <- paste0("UCI HAR Dataset/", path)
        unzip(file, files=member, exdir=tmp)
        read.table(file.path(tmp,member), ...)
    }
    features <- read_source("features.txt")
    labels <- read_source("activity_labels.txt")
    stopifnot(features[201,2] == "tBodyAccMag-mean()")
    partition <- function(part) {
        get_values <- function(prefix, ...) {
            read_source(paste0(part,"/",prefix,"_",part,".txt"), ...)[[1]]
        }
        classes <- rep("NULL",561)
        classes[201] <- "numeric"
        data.frame(person=get_values("subject"),
                   activity=labels[get_values("y"),2],
                   value=get_values("X", colClasses=classes))
    }
    obs <- rbind(partition("train"), partition("test"))
    means <- with(obs, tapply(value, list(person,activity), mean))
    stopifnot(nrow(obs)==10299, all(dim(means)==c(30,6)), !anyNA(means))
    result <- read.csv("outputs/activity_subsets.csv")
    pair <- c("SITTING","STANDING")
    other <- setdiff(colnames(means),pair)
    found <- character()
    for (key in unique(result$conditions)) {
        cols <- strsplit(key, "+", fixed=TRUE)[[1]]
        stopifnot(identical(cols[1:2],pair), !anyDuplicated(cols))
        found <- c(found,paste(as.integer(other %in% cols),collapse=""))
        x <- means[,cols]
        rows <- result[result$conditions==key,]
        stopifnot(all(rows$n==30),
                  max(abs(rows$mean_difference-mean(x[,2]-x[,1])))<1e-9)
        check_rows(x,rows)
    }
    stopifnot(length(unique(found))==16, nrow(result)==80)
    message("Verified all 80 scale-by-subset results using base R.")
}
args <- commandArgs(trailingOnly=TRUE)
if (length(args) != 1) stop("Supply the UCI ZIP path.")
check_activity(args[1])
