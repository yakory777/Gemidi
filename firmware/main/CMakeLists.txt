idf_component_register(SRCS "app_main.c" "audio_output.c" "../../core/chimera.c"
    INCLUDE_DIRS "." "../../core" REQUIRES esp_driver_i2s esp_driver_gpio)
