#include "chimera.h"
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static void le16(FILE *f,uint16_t x){fputc(x&255,f);fputc((x>>8)&255,f);}
static void le32(FILE *f,uint32_t x){le16(f,(uint16_t)x);le16(f,(uint16_t)(x>>16));}
int main(int argc,char **argv) {
    if(argc!=3){fprintf(stderr,"usage: render_wav OUTPUT.wav tone|beats|pluck|vibrato|noise\n");return 2;}
    const char *mode=argv[2];ch_voice v;ch_init(&v,24000);ch_params p=v.p;
    if(!strcmp(mode,"tone")){p.attack=.05f;p.sustain=1;}
    else if(!strcmp(mode,"beats")){p.freq=220;p.osc2=1;p.detune_cents=15.67f;p.sustain=1;}
    else if(!strcmp(mode,"pluck")){p.wave=CH_SAW;p.attack=.002f;p.decay=.35f;p.sustain=0;p.cutoff=1700;}
    else if(!strcmp(mode,"vibrato")){p.lfo_cents=35;p.lfo_rate=5;p.sustain=1;}
    else if(!strcmp(mode,"noise")){p.noise=1;p.wave=CH_TRIANGLE;p.cutoff=1200;p.sustain=.8f;}
    else {fprintf(stderr,"unknown preset\n");return 2;}
    if(!ch_set(&v,&p))return 3;
    FILE *f=fopen(argv[1],"wb");if(!f){perror("fopen");return 1;}
    const uint32_t n=24000*4, bytes=n*2;
    fwrite("RIFF",1,4,f);le32(f,36+bytes);fwrite("WAVEfmt ",1,8,f);le32(f,16);
    le16(f,1);le16(f,1);le32(f,24000);le32(f,48000);le16(f,2);le16(f,16);
    fwrite("data",1,4,f);le32(f,bytes);ch_gate(&v,true);
    for(uint32_t i=0;i<n;i++) {
        if(!strcmp(mode,"pluck") && i>0 && i%24000==0)ch_gate(&v,true);
        if(!strcmp(mode,"pluck") && i%24000==12000)ch_gate(&v,false);
        if(i==24000*3)ch_gate(&v,false);
        int16_t sample=(int16_t)(ch_tick(&v)*32767);
        le16(f,(uint16_t)sample);
    }
    if(ferror(f)){fclose(f);return 1;}return fclose(f)!=0;
}
