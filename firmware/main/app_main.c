#include <stdio.h>
#include <string.h>
#include "sdkconfig.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "freertos/queue.h"
#include "esp_log.h"
#include "chimera.h"
#include "audio_output.h"
static QueueHandle_t commands;
static void audio_task(void *arg) {
    (void)arg;ch_voice voice;ch_init(&voice,24000);
    int16_t block[240*2];unsigned blocks=0;float peak=0;
    ESP_ERROR_CHECK(ch_output_init());
    while(1) {
        ch_command cmd;
        // Bound the command work per block to keep audio work progressing.
        for(int i=0;i<16 && xQueueReceive(commands,&cmd,0)==pdTRUE;i++) {
            bool ok=ch_apply(&voice,&cmd);
            printf("%s command=%d value=%.3f\n",ok?"OK":"ERR range",(int)cmd.kind,(double)cmd.value);
        }
        for(int i=0;i<240;i++) {
            float s=ch_tick(&voice);float a=s<0?-s:s;if(a>peak)peak=a;
            block[2*i]=block[2*i+1]=(int16_t)(s*32767);
        }
        ESP_ERROR_CHECK(ch_output_write(block,240));
        if(++blocks%100==0){
            printf("STAT gate=%d env=%.3f peak=%.3f freq=%.1f\n",voice.gate,
                (double)voice.env,(double)peak,(double)voice.p.freq);peak=0;
        }
    }
}
static void cli_task(void *arg) {
    (void)arg;char line[96];bool discarding=false;
    while(1) {
        if(!fgets(line,sizeof(line),stdin)){clearerr(stdin);vTaskDelay(pdMS_TO_TICKS(20));continue;}
        bool complete=strchr(line,'\n')!=NULL || strchr(line,'\r')!=NULL;
        if(discarding){if(complete)discarding=false;continue;}
        if(!complete){puts("ERR line too long or incomplete; send newline");discarding=true;continue;}
        if(!strcmp(line,"help\n")||!strcmp(line,"help\r\n")) {
            puts("freq detune osc2 noise cutoff gain attack decay sustain release lfo_rate lfo_cents wave gate <value>");
            continue;
        }
        ch_command cmd;
        if(!ch_parse(line,&cmd)){puts("ERR syntax");continue;}
        if(xQueueSend(commands,&cmd,0)!=pdTRUE)puts("ERR queue full");
    }
}
void app_main(void) {
    setvbuf(stdout,NULL,_IONBF,0);
#if CONFIG_CHIMERA_I2S_OUTPUT
    puts("CHIMERA C6: experimental I2S TX; gate starts OFF");
#else
    puts("CHIMERA C6: DRY RUN, no GPIO audio/CV. Type help + newline.");
#endif
    commands=xQueueCreate(32,sizeof(ch_command));configASSERT(commands);
    BaseType_t a=xTaskCreate(audio_task,"audio",6144,NULL,5,NULL);configASSERT(a==pdPASS);
    BaseType_t b=xTaskCreate(cli_task,"cli",4096,NULL,2,NULL);configASSERT(b==pdPASS);
}
