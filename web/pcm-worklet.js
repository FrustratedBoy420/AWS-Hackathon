// Downsamples mic audio to 16 kHz mono PCM16 and posts about 100 ms chunks (3200 bytes).
class PcmWorklet extends AudioWorkletProcessor {
  constructor() {
    super();
    this.ratio = sampleRate / 16000;
    this.pos = 0; // fractional read position into the current block stream
    this.carry = new Float32Array(0);
    this.out = new Int16Array(1600);
    this.n = 0;
  }
  process(inputs) {
    const ch = inputs[0] && inputs[0][0];
    if (!ch) return true;
    const buf = new Float32Array(this.carry.length + ch.length);
    buf.set(this.carry);
    buf.set(ch, this.carry.length);
    let p = this.pos;
    while (p + this.ratio <= buf.length) {
      // average the samples in this window (simple low-pass before decimation)
      const a = Math.floor(p), b = Math.max(a + 1, Math.floor(p + this.ratio));
      let sum = 0;
      for (let i = a; i < b; i++) sum += buf[i];
      const v = Math.max(-1, Math.min(1, sum / (b - a)));
      this.out[this.n++] = v < 0 ? v * 0x8000 : v * 0x7fff;
      if (this.n === this.out.length) {
        const chunk = this.out.slice();
        this.port.postMessage(chunk.buffer, [chunk.buffer]);
        this.n = 0;
      }
      p += this.ratio;
    }
    const keep = Math.floor(p);
    this.carry = buf.slice(keep);
    this.pos = p - keep;
    return true;
  }
}
registerProcessor("pcm-worklet", PcmWorklet);
