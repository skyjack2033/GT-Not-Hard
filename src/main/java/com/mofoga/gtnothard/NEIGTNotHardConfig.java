package com.mofoga.gtnothard;

import codechicken.nei.NEIClientConfig;
import codechicken.nei.api.IConfigureNEI;
import gregtech.api.recipe.RecipeMap;
import util.MachineRecipeCatalog;

public final class NEIGTNotHardConfig implements IConfigureNEI {

    @Override
    public void loadConfig() {
        for (RecipeMap<?> map : MachineRecipeCatalog.getChaosRecipeMaps()) {
            NEIClientConfig.handlerOrdering.put(map.unlocalizedName, Integer.MAX_VALUE);
        }
    }

    @Override
    public String getName() {
        return "GT Not Hard";
    }

    @Override
    public String getVersion() {
        return Tags.VERSION;
    }
}
