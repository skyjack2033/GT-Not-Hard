package com.mofoga.gtnothard;

import java.io.File;

import net.minecraftforge.common.config.Configuration;

public class Config {

    public static String greeting = "Hello World";
    public static float chaosParallelMultiplier = 2;
    public static float chaosSpeedMultiplier = 2;

    public static void synchronizeConfiguration(File configFile) {
        Configuration configuration = new Configuration(configFile);

        greeting = configuration.getString("greeting", Configuration.CATEGORY_GENERAL, greeting, "How shall I greet?");
        chaosParallelMultiplier = configuration.getFloat("parallelMultiplier", "chaos", 2, 1, Integer.MAX_VALUE, "");
        chaosSpeedMultiplier = configuration.getFloat("speedMultiplier", "chaos", 2, 1, Integer.MAX_VALUE, "");

        if (configuration.hasChanged()) {
            configuration.save();
        }
    }
}
