use <cassette.scad>
use <rail.scad>
color("darkorange") { translate([0,-14,0]) cube([444,12,10]); translate([0,152,0]) cube([444,12,10]); }
for(i=[0:5]) translate([i*74,0,0]) {
  color("dimgray") cassette_shell();
  color("ivory") translate([0,0,55]) cassette_panel();
}
