#!/usr/bin/env node
// Decode a GLB for DCC import: removes EXT_meshopt_compression / KHR_draco / EXT_texture_webp
// (webp -> png) so Blender's importer can read it. Input is opened read-only.
// usage: node decode_glb.mjs in.glb out.glb
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder } from 'meshoptimizer';
import sharp from 'sharp';
const [,, inp, out] = process.argv;
await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
const doc = await io.read(inp);
for (const tex of doc.getRoot().listTextures()) {
  if (tex.getMimeType() === 'image/webp') {
    const png = await sharp(Buffer.from(tex.getImage())).png().toBuffer();
    tex.setImage(new Uint8Array(png)).setMimeType('image/png');
    if (tex.getURI()) tex.setURI(tex.getURI().replace(/\.webp$/i, '.png'));
  }
}
for (const ext of doc.getRoot().listExtensionsUsed()) {
  if (['EXT_meshopt_compression', 'EXT_texture_webp', 'KHR_draco_mesh_compression'].includes(ext.extensionName)) ext.dispose();
}
await io.write(out, doc);
console.log('DECODED', out);
