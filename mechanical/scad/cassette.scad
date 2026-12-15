// CHIMERA concept, mm. No PCB mounting pattern or connector openings yet.
part = "shell";
W=70; H=150; D=55; wall=2.4; panel_t=3; hole=3.2;
$fn=48;
module cassette_panel() {
  difference() {
    cube([W,H,panel_t]);
    for (x=[6,W-6]) for(y=[6,H-6])
      translate([x,y,-1]) cylinder(h=panel_t+2,d=hole);
  }
}
module cassette_shell() {
  difference() {
    union() {
      difference() {
        cube([W,H,D]);
        translate([wall,wall,wall]) cube([W-2*wall,H-2*wall,D]);
      }
      for (x=[6,W-6]) for(y=[6,H-6])
        translate([x,y,wall]) cylinder(h=D-wall,d=9);
    }
    for (x=[6,W-6]) for(y=[6,H-6])
      translate([x,y,D-15]) cylinder(h=16,d=2.6);
  }
}
if(part=="panel") cassette_panel();
else if(part=="shell") cassette_shell();
else { cassette_shell(); translate([0,0,D+5]) cassette_panel(); }
