'use strict';
const crypto = require('crypto');
const fs = require('fs');
const path = require('path');

// The vector cache: an 8-byte header (vector width, vector count) and the vectors, written to a
// temporary file of its own and renamed, so an interrupted write cannot leave a short file that reads
// as valid, and two writers cannot write into each other's temporary file.
// width, if given, is the model's: a cache of another width is refused.
function readVectors(file, count, width) {
  if (!fs.existsSync(file)) return null;
  const buf = fs.readFileSync(file);
  if (buf.length < 8) return null;
  const d = buf.readUInt32LE(0), n = buf.readUInt32LE(4);
  if (n !== count || d < 1 || buf.length !== 8 + 4 * d * n) return null;
  if (width !== undefined && d !== width) return null;
  const all = new Float32Array(new Uint8Array(buf.subarray(8)).buffer);
  if (!all.every(Number.isFinite)) return null;  // NaN or infinity: recompute
  return Array.from({ length: n }, (_, i) => all.slice(i * d, (i + 1) * d));
}

function writeVectors(file, vectors) {
  const d = vectors.length ? vectors[0].length : 0;
  if (vectors.some((v) => v.length !== d)) throw new Error('vectors of different widths');
  const head = Buffer.alloc(8);
  head.writeUInt32LE(d, 0); head.writeUInt32LE(vectors.length, 4);
  const flat = new Float32Array(d * vectors.length);
  vectors.forEach((v, i) => flat.set(v, i * d));
  fs.mkdirSync(path.dirname(file), { recursive: true });
  const tmp = `${file}.${process.pid}.${crypto.randomBytes(6).toString('hex')}.tmp`;
  try {
    fs.writeFileSync(tmp, Buffer.concat([head, Buffer.from(flat.buffer)]), { flag: 'wx' });  // fails if it exists
    fs.renameSync(tmp, file);
  } catch (e) {
    fs.rmSync(tmp, { force: true });
    throw e;
  }
}

module.exports = { readVectors, writeVectors };
