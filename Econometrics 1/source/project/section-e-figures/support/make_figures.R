# New Section E diagrams. Base R only; existing figures are copied separately.
# Usage: Rscript --vanilla make_figures.R /path/to/figures
library(grid)
args <- commandArgs(trailingOnly = TRUE)
stopifnot(length(args) == 1L, capabilities('cairo'))
dir.create(args[1], recursive = TRUE, showWarnings = FALSE)

blue <- '#164CB5'; ink <- '#102D53'; muted <- '#42607E'; rule <- '#C7D7E8'
teal <- '#176B65'; teal_bg <- '#E6F3EF'; rust <- '#A44136'; rust_bg <- '#F8ECE8'
ice <- '#E8F1FC'; pale <- '#F4F8FC'
width <- 12.08; height <- 4.83
X <- function(x) unit(x - .62, 'inches')
Y <- function(y) unit(height - (y - 1.9), 'inches')
text_at <- function(label, x, y, size = 19, color = ink, bold = FALSE, centre = FALSE) {
  grid.text(label, X(x), Y(y), just = if (centre) 'centre' else c('left', 'centre'),
            gp = gpar(col = color, fontsize = size, fontfamily = 'Liberation Sans',
                      fontface = if (bold) 'bold' else 'plain', lineheight = 1.12))
}
tag <- function(label, x, y, color = muted) text_at(label, x, y, 13, color, TRUE)
block <- function(x,y,w,h,fill) {
  grid.rect(X(x), Y(y), unit(w,'inches'), unit(h,'inches'), just=c('left','top'),
            gp=gpar(fill=fill, col=NA))
}
box <- function(label,x,y,w,h=.72,fill=ice,color=ink,size=19) {
  block(x,y,w,h,fill)
  text_at(label,x+w/2,y+h/2,size,color,TRUE,TRUE)
}
connect <- function(x,y,color=blue,lwd=2,tip=FALSE,dash=FALSE) {
  grid.lines(X(x), Y(y), gp=gpar(col=color,lwd=lwd,lty=if(dash) 2 else 1,
                                 lineend='round',linejoin='round'),
             arrow=if(tip) arrow(length=unit(.105,'inches'),type='closed',angle=23) else NULL)
}
point <- function(x,y,color=blue,r=.085) {
  grid.circle(X(x),Y(y),unit(r,'inches'),gp=gpar(fill=color,col=NA))
}
export <- function(slide, drawing) {
  file <- file.path(args[1],sprintf('slide-%02d.png',slide))
  png(file,width=width,height=height,units='in',res=300,bg='white',type='cairo')
  grid.newpage()
  drawing()
  invisible(dev.off())
  stopifnot(file.info(file)$size > 1000)
  message('R export: ', basename(file))
}

export(47, function() {
  tag('ILLUSTRATIVE EXAMPLES',.72,2.10)
  text_at('Confounder',.72,2.91,22,bold=TRUE)
  box('New ferry route',3.10,2.55,2.52,fill=rust_bg)
  box('More arrivals',6.53,2.25,2.43,size=18)
  box('Local jobs change',6.53,3.01,2.43,fill=rust_bg,size=17)
  box('Vote share',10.21,3.01,2.32,fill=pale)
  connect(c(5.62,6.53),c(2.91,2.61),rust,tip=TRUE)
  connect(c(5.62,6.53),c(2.91,3.37),rust,tip=TRUE)
  connect(c(8.96,10.21),c(2.61,3.16),tip=TRUE)
  connect(c(8.96,10.21),c(3.37,3.37),rust,tip=TRUE)
  connect(c(.72,12.53),c(3.95,3.95),rule,1)
  text_at('Mediator',.72,4.66,22,bold=TRUE)
  text_at('Spillover',.72,5.93,22,bold=TRUE)
  for (item in list(list(4.26,'Port queues','Vote share',blue,ice),
                    list(5.53,'Delays at other\nports','Comparison vote\nshare',teal,teal_bg))) {
    y <- item[[1]]; col <- item[[4]]; fill <- item[[5]]
    box('Local arrivals',3.10,y,2.52,.79,fill,size=18)
    box(item[[2]],6.53,y,2.43,.79,fill,size=18)
    box(item[[3]],10.21,y,2.32,.79,fill,size=18)
    connect(c(5.62,6.53),y+c(.40,.40),col,tip=TRUE)
    connect(c(8.96,10.21),y+c(.40,.40),col,tip=TRUE)
  }
})

export(49, function() {
  connect(c(1.97,6.48),c(3.17,3.17),lwd=3)
  connect(c(6.48,11),c(3.17,3.17),muted,dash=TRUE)
  dates <- c('January 2015','September 2015','Later elections')
  notes <- c('Before the surge','During the surge','Outside the study')
  xs <- c(1.97,6.48,11); colors <- c(blue,blue,muted)
  for (i in seq_along(xs)) {
    point(xs[i],3.17,colors[i],.105)
    text_at(dates[i],xs[i],2.73,21,colors[i],TRUE,TRUE)
    text_at(notes[i],xs[i],3.69,15,colors[i],centre=TRUE)
  }
  connect(c(6.48,6.48),c(3.94,4.68),muted)
  connect(c(4.55,8.42),c(4.68,4.68),muted)
  connect(c(4.55,4.55),c(4.68,4.99),muted,tip=TRUE)
  connect(c(8.42,8.42),c(4.68,4.99),muted,tip=TRUE)
  box('Switching parties',2.99,4.99,3.12,.80)
  box('Mobilisation',6.86,4.99,3.12,.80)
  text_at('Ballot totals cannot separate the two',6.49,6.35,18,muted,centre=TRUE)
})

export(51, function() {
  tag('ILLUSTRATIVE SURGE',.72,2.24)
  box('Safe reception',.72,2.66,2.85,.84)
  box('Register and assess',4.18,2.66,2.97,.84)
  box('Confirm a place',7.76,2.66,2.99,.84)
  connect(c(3.57,4.18),c(3.08,3.08),tip=TRUE)
  connect(c(7.15,7.76),c(3.08,3.08),tip=TRUE)
  text_at('Shelter and triage',2.145,3.79,15,muted,centre=TRUE)
  text_at('Asylum and care',5.665,3.79,15,muted,centre=TRUE)
  text_at('Staffed mainland beds',9.255,3.79,15,muted,centre=TRUE)
  connect(c(9.26,9.26),c(4.00,4.45),muted,tip=TRUE)
  ready <- 60L; confirmed <- 40L; waiting <- ready-confirmed
  stopifnot(waiting == 20L, confirmed > 0L)
  bar_width <- 11.8; split <- bar_width*confirmed/ready
  text_at(sprintf('%d people ready to travel',ready),.72,4.67,22,bold=TRUE)
  block(.72,5.04,split,.23,teal)
  block(.72+split,5.04,bar_width-split,.23,'#ADC6DE')
  text_at(sprintf('%d take the ferry',confirmed),.72,5.73,23,teal,TRUE)
  text_at(sprintf('%d stay in safe reception',waiting),.72+split,5.73,20,bold=TRUE)
  text_at(sprintf('%d places confirmed',confirmed),.72,6.20,16,muted)
  text_at('Book when places free up',.72+split,6.20,16,muted)
})

export(52, function() {
  box('EU and member states',4.63,2.07,4.10,.76,fill=teal_bg,color=teal,size=20)
  connect(c(6.68,6.68),c(2.83,3.62),teal,tip=TRUE)
  text_at('Emergency funds, teams and places',6.90,3.23,17,teal,TRUE)
  box('Greece',4.63,3.62,4.10,.76,size=22)
  connect(c(6.68,6.68),c(4.38,4.93))
  text_at('Advance funds and send staff',7.00,4.68,17,blue,TRUE)
  connect(c(3.07,10.28),c(4.93,4.93))
  for (item in list(list(3.07,'First-arrival ports','Run shelter and triage'),
                    list(10.28,'Mainland towns','Staff reception places'))) {
    x <- item[[1]]
    connect(c(x,x),c(4.93,5.29),tip=TRUE)
    box(item[[2]],x-2.04,5.29,4.08,.75,size=21)
    text_at(item[[3]],x,6.34,17,muted,centre=TRUE)
  }
})

export(53, function() {
  tag('BEFORE THE NEXT SURGE',.72,2.17,blue)
  tag('FOR PEOPLE WHO STAY',9.16,2.17,teal)
  who <- c('Municipalities','Greece','EU members')
  action <- c('Train reserve teams','Contract ferries and beds','Commit funds and places')
  for (i in seq_along(who)) {
    y <- 2.70+(i-1)*1.03
    text_at(who[i],.72,y+.365,22,bold=TRUE)
    box(action[i],3.33,y,4.05,.73)
  }
  block(9.16,2.70,3.35,2.79,teal_bg)
  text_at('Housing and\nschool access',9.36,3.49,23,teal,TRUE)
  text_at('Fund the towns where\npeople settle',9.36,4.61,18)
  connect(c(7.38,8.30,8.30,9.16),c(5.13,5.13,4.10,4.10),teal,tip=TRUE)
})

export(54, function() {
  box('Island port',1.00,2.30,4.09,.75,size=22)
  box('Receiving town',8.21,2.30,4.09,.75,fill=teal_bg,color=teal,size=22)
  connect(c(5.09,8.21),c(2.67,2.67),tip=TRUE)
  text_at('Waits and access to care',3.045,3.50,18,centre=TRUE)
  text_at('Occupancy and access to care',10.255,3.50,18,centre=TRUE)
  connect(c(.72,12.52),c(4.08,4.08),rule,1)
  tag('PHASE IN EXTRA SUPPORT',.72,4.55,blue)
  block(7.07,4.88,3.15,1.15,pale)
  for (item in list(list('Early support',7.07,blue,5.17),list('Later support',10.22,teal,5.83))) {
    y <- item[[4]]; x <- item[[2]]; col <- item[[3]]
    text_at(item[[1]],.72,y,18,col,TRUE)
    connect(c(3.55,12.51),c(y,y),rule,1.4)
    connect(c(x,12.51),c(y,y),col,3,tip=TRUE)
    point(x,y,col)
  }
  text_at('Check pre-trends',3.55,6.41,16,muted)
  text_at('Compare outcomes',8.645,6.41,16,muted,centre=TRUE)
})

export(55, function() {
  box('Ferry cancelled',.72,2.48,3.31,.86,fill=rust_bg,color=rust,size=22)
  box('Open reserve shelter',5.01,2.48,3.28,.86,size=20)
  box('Recheck places',9.29,2.48,3.23,.86,size=21)
  connect(c(4.03,5.01),c(2.91,2.91),tip=TRUE)
  connect(c(8.29,9.29),c(2.91,2.91),tip=TRUE)
  connect(c(10.91,10.91),c(3.34,4.70),teal,tip=TRUE)
  text_at('Beds available',11.10,4.02,15,teal,TRUE)
  box('Rebook the ferry',9.29,4.70,3.23,.86,fill=teal_bg,color=teal,size=21)
  connect(c(9.29,8.83,8.83,6.65,6.65),c(3.18,3.18,4.38,4.38,3.34),rust,tip=TRUE)
  text_at('Still full: keep shelter open',7.57,4.87,16,rust,TRUE,TRUE)
})

writeLines(R.version.string,file.path(args[1],'R-version.txt'))
