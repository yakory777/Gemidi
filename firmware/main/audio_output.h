#ifndef CH_AUDIO_OUTPUT_H
#define CH_AUDIO_OUTPUT_H
#include <stddef.h>
#include <stdint.h>
#include "esp_err.h"
esp_err_t ch_output_init(void);
esp_err_t ch_output_write(const int16_t *stereo, size_t frames);
#endif
