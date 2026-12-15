// Concept mounting rail only; cassette retention is not designed yet.
slots=6; pitch=74; length=slots*pitch; height=12; depth=10;
$fn=32;
difference() {
  cube([length,height,depth]);
  for(x=[10:37:length-10]) translate([x,height/2,-1]) cylinder(h=depth+2,d=3.4);
}
