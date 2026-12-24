package util;

import java.math.BigInteger;

public final class ChaosParallel {

    private ChaosParallel() {}

    public static int multiplier(float base, int controllers) {
        if (!(base > 1) || controllers <= 0) return 1;
        return (int) Math.pow(base, controllers);
    }

    public static int scaleLimit(int nativeLimit, int multiplier) {
        if (nativeLimit <= 0) return nativeLimit;
        return (int) Math.min(Integer.MAX_VALUE, (long) nativeLimit * multiplier);
    }

    public static int affordableLimit(int limit, BigInteger balance, BigInteger energyPerRecipe) {
        if (energyPerRecipe.signum() == 0) return limit;
        return balance.divide(energyPerRecipe)
            .min(BigInteger.valueOf(limit))
            .intValue();
    }

    public static int duration(int ticks, int speed) {
        return ticks <= 1 ? 1 : 1 + (ticks - 1) / speed;
    }
}
