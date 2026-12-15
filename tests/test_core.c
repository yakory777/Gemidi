#include "chimera.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>
static void ticks(ch_voice *v,int n){for(int i=0;i<n;i++)(void)ch_tick(v);}
static void fast(ch_voice *v) {
    ch_params p=v->p;p.attack=0;p.decay=0;p.sustain=1;p.release=0;
    assert(ch_set(v,&p));ch_gate(v,true);ticks(v,4);
}
static float rms_for_cutoff(float cutoff) {
    ch_voice v;ch_init(&v,24000);fast(&v);
    ch_params p=v.p;p.freq=3000;p.cutoff=cutoff;assert(ch_set(&v,&p));
    ticks(&v,1000);double s=0;
    for(int i=0;i<24000;i++){float y=ch_tick(&v);s+=y*y;}
    return (float)sqrt(s/24000);
}
int main(void) {
    ch_voice v;ch_init(&v,24000);
    ch_voice low;ch_init(&low,8000);assert(ch_set(&low,&low.p));
    ch_init(&low,NAN);assert(low.sample_rate==24000);
    for(int i=0;i<1000;i++) assert(ch_tick(&v)==0);
    ch_params p=v.p;p.freq=NAN;assert(!ch_set(&v,&p));assert(v.p.freq==220);
    p=v.p;p.gain=1;assert(!ch_set(&v,&p));
    p=v.p;p.freq=5000;assert(!ch_set(&v,&p));
    ch_init(&v,24000);p=v.p;p.attack=.1f;p.decay=.1f;p.sustain=.4f;p.release=.1f;
    assert(ch_set(&v,&p));ch_gate(&v,true);ticks(&v,1200);
    assert(fabsf(v.env-.5f)<.002f);
    ch_gate(&v,true);ticks(&v,1200);assert(v.env>.998f);
    ticks(&v,2450);assert(v.stage==CH_SUSTAIN && fabsf(v.env-.4f)<.001f);
    ch_gate(&v,false);ticks(&v,1200);assert(fabsf(v.env-.2f)<.002f);
    ch_gate(&v,false);ticks(&v,1250);assert(v.stage==CH_IDLE && v.env==0);
    ch_gate(&v,true);ticks(&v,500);float start=v.env;ch_gate(&v,false);
    ticks(&v,1200);assert(fabsf(v.env-start*.5f)<.002f);ticks(&v,1300);assert(v.env==0);
    ch_init(&v,24000);fast(&v);assert(v.env==1 && v.stage==CH_SUSTAIN);
    int crossings=0;float prev=0;
    p=v.p;p.freq=440;assert(ch_set(&v,&p));ticks(&v,1000);
    for(int i=0;i<24000;i++){float y=ch_tick(&v);if(prev<=0&&y>0)crossings++;prev=y;}
    assert(crossings>=439&&crossings<=441);
    ch_voice n1,n2;ch_init(&n1,24000);ch_init(&n2,24000);fast(&n1);fast(&n2);
    p=n1.p;p.noise=1;p.osc2=1;p.wave=CH_SAW;p.lfo_cents=100;
    assert(ch_set(&n1,&p)&&ch_set(&n2,&p));
    for(int i=0;i<50000;i++) {
        float a=ch_tick(&n1),b=ch_tick(&n2);
        assert(isfinite(a)&&fabsf(a)<=.250001f&&a==b);
    }
    assert(rms_for_cutoff(100)<rms_for_cutoff(9000)*.1f);
    ch_command c;assert(ch_parse("freq 440\n",&c));assert(ch_apply(&v,&c));
    assert(v.p.freq==440);
    const char *bad[]={"freq nan","freq inf","freq 440oops","gate 2","wave 2.5",
        "x 3","freq","freq 200 300","gate NaN","wave 99",""};
    for(unsigned i=0;i<sizeof(bad)/sizeof(bad[0]);i++)assert(!ch_parse(bad[i],&c));
    assert(ch_parse("freq -1",&c)&&!ch_apply(&v,&c));assert(v.p.freq==440);
    assert(ch_parse("gain 0",&c)&&ch_apply(&v,&c));assert(ch_tick(&v)==0);
    puts("PASS: frequency, ADSR, gate, release, range/NaN, noise, LP, CLI and mute");
    return 0;
}
