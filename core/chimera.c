#include "chimera.h"
#include <ctype.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define TAU 6.2831853071795864769f
static bool range(float x, float lo, float hi) { return isfinite(x) && x >= lo && x <= hi; }
static float limit(float x,float lo,float hi) { return fminf(hi,fmaxf(lo,x)); }
static float wrap(float x) { return x-floorf(x); }
static float wave(float p, ch_wave w) {
    switch(w) {
      case CH_TRIANGLE: return 1.0f-4.0f*fabsf(p-0.5f);
      case CH_SAW: return 2.0f*p-1.0f;
      case CH_SQUARE: return p<0.5f ? 1.0f : -1.0f;
      default: return sinf(TAU*p);
    }
}
void ch_init(ch_voice *v,float sr) {
    memset(v,0,sizeof(*v));
    v->sample_rate = range(sr,8000,192000) ? sr : 24000;
    v->rng=0x4348494du;
    v->p=(ch_params){.freq=220,.detune_cents=7,.osc2=0,.noise=0,
        .cutoff=fminf(5000,v->sample_rate*0.45f),.gain=0.1f,.attack=0.02f,.decay=0.15f,
        .sustain=0.6f,.release=0.3f,.lfo_rate=4,.lfo_cents=0,.wave=CH_SINE};
}
bool ch_set(ch_voice *v,const ch_params *p) {
    if(!range(p->freq,20,fminf(4000,v->sample_rate*0.2f)) ||
       !range(p->detune_cents,-100,100) || !range(p->osc2,0,1) ||
       !range(p->noise,0,1) || !range(p->cutoff,20,v->sample_rate*0.45f) ||
       !range(p->gain,0,0.25f) || !range(p->attack,0,10) ||
       !range(p->decay,0,10) || !range(p->sustain,0,1) ||
       !range(p->release,0,10) || !range(p->lfo_rate,0.05f,20) ||
       !range(p->lfo_cents,0,100) || p->wave<CH_SINE || p->wave>CH_SQUARE) return false;
    v->p=*p;
    return true;
}
void ch_gate(ch_voice *v,bool high) {
    if(high && !v->gate) v->stage=CH_ATTACK;
    if(!high && v->gate) {
        v->stage=CH_RELEASE;
        v->release_step = v->p.release>0 ? v->env/(v->p.release*v->sample_rate) : 1;
    }
    v->gate=high;
}
static void envelope(ch_voice *v) {
    switch(v->stage) {
    case CH_ATTACK:
        v->env += v->p.attack>0 ? 1/(v->p.attack*v->sample_rate) : 1;
        if(v->env>=1) { v->env=1; v->stage=CH_DECAY; }
        break;
    case CH_DECAY:
        v->env -= v->p.decay>0 ? (1-v->p.sustain)/(v->p.decay*v->sample_rate) : 1;
        if(v->env<=v->p.sustain || v->p.sustain>=1) {
            v->env=v->p.sustain; v->stage=CH_SUSTAIN;
        }
        break;
    case CH_SUSTAIN: v->env=v->p.sustain; break;
    case CH_RELEASE:
        v->env -= v->release_step;
        if(v->env<=0) { v->env=0; v->stage=CH_IDLE; }
        break;
    default: v->env=0; break;
    }
    v->env=limit(v->env,0,1);
}
float ch_tick(ch_voice *v) {
    envelope(v);
    float cents=v->p.lfo_cents*sinf(TAU*v->lfo_phase);
    float f1=v->p.freq*exp2f(cents/1200);
    float f2=f1*exp2f(v->p.detune_cents/1200);
    v->phase1=wrap(v->phase1+f1/v->sample_rate);
    v->phase2=wrap(v->phase2+f2/v->sample_rate);
    v->lfo_phase=wrap(v->lfo_phase+v->p.lfo_rate/v->sample_rate);
    v->rng^=v->rng<<13; v->rng^=v->rng>>17; v->rng^=v->rng<<5;
    float n=(float)(v->rng>>8)/8388607.5f-1;
    float mix=(wave(v->phase1,v->p.wave)+v->p.osc2*wave(v->phase2,v->p.wave)+v->p.noise*n)
              /(1+v->p.osc2+v->p.noise);
    float a=1-expf(-TAU*v->p.cutoff/v->sample_rate);
    v->filter += a*(mix-v->filter);
    return limit(v->filter*v->env*v->p.gain,-1,1);
}
bool ch_parse(const char *line,ch_command *out) {
    if(!line || !out) return false;
    while(isspace((unsigned char)*line)) line++;
    char name[24]; size_t i=0;
    while(*line && !isspace((unsigned char)*line)) {
        if(i>=sizeof(name)-1) return false;
        name[i++]=*line++;
    }
    name[i]=0;
    while(isspace((unsigned char)*line)) line++;
    if(!*line) return false;
    char *end=NULL;
    float val=strtof(line,&end);
    if(end==line || !isfinite(val)) return false;
    while(isspace((unsigned char)*end)) end++;
    if(*end) return false;
    const char *names[]={"freq","detune","osc2","noise","cutoff","gain","attack",
        "decay","sustain","release","lfo_rate","lfo_cents","wave","gate"};
    for(size_t k=0;k<sizeof(names)/sizeof(names[0]);k++) if(!strcmp(name,names[k])) {
        if((k==CH_CMD_GATE && val!=0 && val!=1) ||
           (k==CH_CMD_WAVE && (val<0 || val>3 || val!=floorf(val)))) return false;
        *out=(ch_command){(ch_command_kind)k,val}; return true;
    }
    return false;
}
bool ch_apply(ch_voice *v,const ch_command *cmd) {
    ch_params p=v->p;
    if(!isfinite(cmd->value)) return false;
    switch(cmd->kind) {
    case CH_CMD_FREQ:p.freq=cmd->value;break;
    case CH_CMD_DETUNE:p.detune_cents=cmd->value;break;
    case CH_CMD_OSC2:p.osc2=cmd->value;break;
    case CH_CMD_NOISE:p.noise=cmd->value;break;
    case CH_CMD_CUTOFF:p.cutoff=cmd->value;break;
    case CH_CMD_GAIN:p.gain=cmd->value;break;
    case CH_CMD_ATTACK:p.attack=cmd->value;break;
    case CH_CMD_DECAY:p.decay=cmd->value;break;
    case CH_CMD_SUSTAIN:p.sustain=cmd->value;break;
    case CH_CMD_RELEASE:p.release=cmd->value;break;
    case CH_CMD_LFO_RATE:p.lfo_rate=cmd->value;break;
    case CH_CMD_LFO_CENTS:p.lfo_cents=cmd->value;break;
    case CH_CMD_WAVE:
        if(cmd->value<0 || cmd->value>3 || cmd->value!=floorf(cmd->value)) return false;
        p.wave=(ch_wave)cmd->value;break;
    case CH_CMD_GATE:
        if(cmd->value!=0 && cmd->value!=1) return false;
        ch_gate(v,cmd->value!=0);return true;
    default:return false;
    }
    return ch_set(v,&p);
}
