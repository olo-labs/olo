// Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
package io.ololabs.toolgate.control.adapter;

import jakarta.ws.rs.sse.OutboundSseEvent;
import jakarta.ws.rs.sse.SseEventSink;
import java.io.IOException;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CompletionStage;
import java.util.concurrent.Semaphore;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

/** A disconnected SSE client must never strand the bounded user/global slots. */
final class ApplicationEventStreamCleanupTest {
    private static final class Sink implements SseEventSink {
        private final Exception failure;
        int closes;
        Sink(Exception failure) { this.failure = failure; }
        public boolean isClosed() { return false; }
        public CompletionStage<?> send(OutboundSseEvent event) { return CompletableFuture.completedFuture(null); }
        public void close() throws IOException {
            closes++;
            if (failure instanceof IOException io) throw io;
            if (failure instanceof RuntimeException runtime) throw runtime;
        }
    }

    @SuppressWarnings("unchecked")
    private void checkCleanup(Exception failure, int active) throws Exception {
        var slotsField = ApplicationEventResource.class.getDeclaredField("SLOTS");
        var usersField = ApplicationEventResource.class.getDeclaredField("USERS");
        slotsField.setAccessible(true); usersField.setAccessible(true);
        var slots = (Semaphore) slotsField.get(null);
        var users = (Map<String, Integer>) usersField.get(null);
        String owner = "stream-cleanup-" + UUID.randomUUID();
        int available = slots.availablePermits();
        assertTrue(slots.tryAcquire(active));
        synchronized (users) { users.put(owner, active); }
        var sink = new Sink(failure);
        try {
            if (failure instanceof RuntimeException) {
                assertSame(failure, assertThrows(RuntimeException.class, () -> ApplicationEventResource.releaseStream(sink, owner)));
            } else {
                assertDoesNotThrow(() -> ApplicationEventResource.releaseStream(sink, owner));
            }
            assertEquals(1, sink.closes);
            assertEquals(available - active + 1, slots.availablePermits());
            synchronized (users) {
                if (active == 1) assertFalse(users.containsKey(owner));
                else assertEquals(active - 1, users.get(owner));
            }
        } finally {
            synchronized (users) { users.remove(owner); }
            if (slots.availablePermits() < available) slots.release(available - slots.availablePermits());
        }
    }

    @Test void normalCloseReleasesCapacity() throws Exception { checkCleanup(null, 1); }
    @Test void disconnectedClientStillReleasesCapacity() throws Exception { checkCleanup(new IOException("closed client"), 1); }
    @Test void unexpectedCloseFailureStillReleasesCapacity() throws Exception { checkCleanup(new IllegalStateException("unexpected close failure"), 1); }
    @Test void oneClosingStreamDoesNotReleaseTheOtherStream() throws Exception { checkCleanup(new IOException("closed client"), 2); }
}
