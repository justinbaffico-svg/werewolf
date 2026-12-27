'use strict';
/* Pulls 22050 Hz mono from the main thread into a small ring and resamples to the context rate. */
class Wintermere extends AudioWorkletProcessor {
  constructor(options) {
    super();
    const rate = options.processorOptions.rate;
    this.ratio = rate / sampleRate;
    this.target = Math.round(rate * 0.07);   // ~70 ms
    this.ring = new Int16Array(8192);
    this.r = 0; this.w = 0; this.count = 0; this.asked = 0; this.age = 0;
    this.a = 0; this.b = 0; this.frac = 1;
    this.port.onmessage = (e) => {
      const s = e.data;
      this.asked = Math.max(0, this.asked - s.length);
      for (let i = 0; i < s.length && this.count < this.ring.length; i++) {
        this.ring[this.w] = s[i];
        this.w = (this.w + 1) & 8191;
        this.count++;
      }
    };
  }
  process(inputs, outputs) {
    const out = outputs[0][0];
    for (let i = 0; i < out.length; i++) {
      while (this.frac >= 1) {
        this.a = this.b;
        if (this.count) {
          this.b = this.ring[this.r] / 32768;
          this.r = (this.r + 1) & 8191;
          this.count--;
        } else this.b *= 0.98;              // underrun: fade, no click
        this.frac -= 1;
      }
      out[i] = this.a + (this.b - this.a) * this.frac;
      this.frac += this.ratio;
    }
    // a reply that never comes (busy or hidden page) must not stall the stream
    if (this.asked && ++this.age > 100) { this.asked = 0; this.age = 0; }
    const want = this.target - this.count - this.asked;
    if (want >= 256) {
      this.asked += Math.min(want, 2048);
      this.age = 0;
      this.port.postMessage(Math.min(want, 2048));
    }
    return true;
  }
}
registerProcessor('wintermere', Wintermere);
