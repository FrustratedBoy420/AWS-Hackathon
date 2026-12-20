// Downsamples mic audio to 16 kHz mono PCM16. Posts 512-sample (32 ms) frames, each prefixed
// with a uint32 little-endian sequence number (4 + 1024 bytes).
class PcmWorklet extends AudioWorkletProcessor {
  constructor() {
    super();
    this.ratio = sampleRate / 16000;
    this.pos = 0; // fractional read position into the current block stream
    this.carry = new Float32Array(0);
    this.out = new Int16Array(512);
    this.n = 0;
    this.seq = 0;
    this.done = false;
    this.port.onmessage = ({ data }) => {
      if (data !== "flush") return;
      this.done = true;
      if (this.n) {
        this.out.fill(0, this.n);
        this.emit();
      }
      this.port.postMessage("flushed");
    };
  }
  emit() {
    const frame = new ArrayBuffer(4 + 1024);
    new DataView(frame).setUint32(0, this.seq >>> 0, true);
    new Int16Array(frame, 4, 512).set(this.out);
    this.seq = (this.seq + 1) >>> 0;
    this.port.postMessage(frame, [frame]);
    this.n = 0;
  }
  process(inputs) {
    if (this.done) return false;
    const ch = inputs[0] && inputs[0][0];
    if (!ch) return true;
    const buf = new Float32Array(this.carry.length + ch.length);
    buf.set(this.carry);
    for (const channel of inputs[0]) {
      for (let i = 0; i < ch.length; i++) {
        buf[this.carry.length + i] += channel[i] / inputs[0].length;
      }
    }
    let p = this.pos;
    while (p + this.ratio <= buf.length) {
      // average the samples in this window (simple low-pass before decimation)
      const a = Math.floor(p), b = Math.max(a + 1, Math.floor(p + this.ratio));
      let sum = 0;
      for (let i = a; i < b; i++) sum += buf[i];
      const v = Math.max(-1, Math.min(1, sum / (b - a)));
      this.out[this.n++] = v < 0 ? v * 0x8000 : v * 0x7fff;
      if (this.n === this.out.length) this.emit();
      p += this.ratio;
    }
    const keep = Math.floor(p);
    this.carry = buf.slice(keep);
    this.pos = p - keep;
    return true;
  }
}
registerProcessor("pcm-worklet", PcmWorklet);
