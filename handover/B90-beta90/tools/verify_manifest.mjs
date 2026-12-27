import crypto from 'crypto'; import fs from 'fs';
const [mp, kp] = process.argv.slice(2);
const m = JSON.parse(fs.readFileSync(mp, 'utf8')); let k = fs.readFileSync(kp, 'utf8').trim();
const raw = Buffer.from(k, 'base64'); console.log('key bytes', raw.length);
const der = raw.length === 32 ? Buffer.concat([Buffer.from('302a300506032b6570032100', 'hex'), raw]) : raw;
const key = crypto.createPublicKey({ key: der, format: 'der', type: 'spki' });
const sig = Buffer.from(m.signature, 'base64');
console.log('ed25519 verify of webcraft-ota-v1 + payload (make_offline.py verifyManifest):', crypto.verify(null, Buffer.from('webcraft-ota-v1\n' + m.payload, 'utf8'), key, sig));


