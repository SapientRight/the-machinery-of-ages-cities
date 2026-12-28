package dev.tmoa.cities.client;

/** Every block entity on the client: it carries the answer of SleepingFurniture itself, so the answer goes when the block goes. */
public interface Sleeper {
    boolean tmoaCities$isAsleep();

    void tmoaCities$setAsleep(boolean asleep);
}
