# Camera timing
Sequential analysis targets approximately 15 FPS with a 67 ms cycle budget, no overlapping requests, one-second error backoff, canvas reuse and rolling 20-interval throughput. Capture/encode and cycle timings expose client overhead. Actual throughput depends on browser scheduling, camera and server. No identity matching or recording added. Field retest required.
