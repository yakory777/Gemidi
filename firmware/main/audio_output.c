#include "audio_output.h"
#include "sdkconfig.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#if CONFIG_CHIMERA_I2S_OUTPUT
#include "driver/i2s_std.h"
#include "driver/gpio.h"
static i2s_chan_handle_t tx;
static bool allowed(int pin) {
    // Conservative exclusions. A real board review is still mandatory.
    if(!GPIO_IS_VALID_OUTPUT_GPIO(pin))return false;
    return pin!=4 && pin!=5 && pin!=8 && pin!=9 && pin!=10 && pin!=11 &&
           pin!=12 && pin!=13 && pin!=14 && pin!=15 && pin<24;
}
#endif
esp_err_t ch_output_init(void) {
#if CONFIG_CHIMERA_I2S_OUTPUT
    int b=CONFIG_CHIMERA_BCLK,w=CONFIG_CHIMERA_WS,d=CONFIG_CHIMERA_DOUT;
    if(!allowed(b)||!allowed(w)||!allowed(d)||b==w||b==d||w==d)return ESP_ERR_INVALID_ARG;
    i2s_chan_config_t chan=I2S_CHANNEL_DEFAULT_CONFIG(I2S_NUM_0,I2S_ROLE_MASTER);
    esp_err_t err=i2s_new_channel(&chan,&tx,NULL);if(err!=ESP_OK)return err;
    i2s_std_config_t std={
        .clk_cfg=I2S_STD_CLK_DEFAULT_CONFIG(24000),
        .slot_cfg=I2S_STD_PHILIPS_SLOT_DEFAULT_CONFIG(I2S_DATA_BIT_WIDTH_16BIT,I2S_SLOT_MODE_STEREO),
        .gpio_cfg={.mclk=I2S_GPIO_UNUSED,.bclk=b,.ws=w,.dout=d,.din=I2S_GPIO_UNUSED,
            .invert_flags={.mclk_inv=false,.bclk_inv=false,.ws_inv=false}}
    };
    err=i2s_channel_init_std_mode(tx,&std);
    if(err==ESP_OK)err=i2s_channel_enable(tx);
    if(err!=ESP_OK){i2s_del_channel(tx);tx=NULL;}
    return err;
#else
    return ESP_OK;
#endif
}
esp_err_t ch_output_write(const int16_t *stereo,size_t frames) {
#if CONFIG_CHIMERA_I2S_OUTPUT
    size_t written=0,bytes=frames*2*sizeof(int16_t);
    esp_err_t err=i2s_channel_write(tx,stereo,bytes,&written,1000);
    return err==ESP_OK && written!=bytes ? ESP_FAIL : err;
#else
    (void)stereo;
    // Only dry-run pacing; not a precise audio clock.
    vTaskDelay(pdMS_TO_TICKS((frames*1000u)/24000u));
    return ESP_OK;
#endif
}
