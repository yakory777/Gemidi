#ifndef CHIMERA_H
#define CHIMERA_H
#include <stdbool.h>
#include <stdint.h>
typedef enum { CH_SINE, CH_TRIANGLE, CH_SAW, CH_SQUARE } ch_wave;
typedef enum { CH_IDLE, CH_ATTACK, CH_DECAY, CH_SUSTAIN, CH_RELEASE } ch_stage;
typedef struct {
    float freq, detune_cents, osc2, noise, cutoff, gain;
    float attack, decay, sustain, release, lfo_rate, lfo_cents;
    ch_wave wave;
} ch_params;
typedef struct {
    float sample_rate, phase1, phase2, lfo_phase, env, release_step, filter;
    uint32_t rng;
    bool gate;
    ch_stage stage;
    ch_params p;
} ch_voice;
typedef enum {
    CH_CMD_FREQ, CH_CMD_DETUNE, CH_CMD_OSC2, CH_CMD_NOISE, CH_CMD_CUTOFF,
    CH_CMD_GAIN, CH_CMD_ATTACK, CH_CMD_DECAY, CH_CMD_SUSTAIN, CH_CMD_RELEASE,
    CH_CMD_LFO_RATE, CH_CMD_LFO_CENTS, CH_CMD_WAVE, CH_CMD_GATE
} ch_command_kind;
typedef struct { ch_command_kind kind; float value; } ch_command;
void ch_init(ch_voice *v, float sample_rate);
bool ch_set(ch_voice *v, const ch_params *p);
void ch_gate(ch_voice *v, bool high);
float ch_tick(ch_voice *v);
bool ch_parse(const char *line, ch_command *out);
bool ch_apply(ch_voice *v, const ch_command *cmd);
#endif
