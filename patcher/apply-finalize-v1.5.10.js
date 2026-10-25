#!/usr/bin/env node
'use strict';

/*
 * Stage, but do not publish, a clean public-facing v1.5.10 script from the local shopping/diagnostics candidate.
 * Usage: node patcher/apply-finalize-v1.5.10.js
 */

const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const vm = require('vm');

const ROOT = path.resolve(__dirname, '..');
const SOURCE = path.join(ROOT, 'dev', 'Ask Brave Chat Exporter-1.5.10-shopping-diagnostics.js');
const DATA = path.join(__dirname, 'finalize-v1.5.10-shopping.data.json');
const STAGING = path.join(ROOT, 'release-staging');

function fail(message) {
    console.error('\nRelease staging failed: ' + message);
    process.exit(1);
}

function isInside(parent, child) {
    const relative = path.relative(parent, child);
    return relative && !relative.startsWith('..' + path.sep) && relative !== '..'
        && !path.isAbsolute(relative);
}

function main() {
    let manifest;
    try { manifest = JSON.parse(fs.readFileSync(DATA, 'utf8')); }
    catch (error) { fail('Could not read/parse ' + DATA + ': ' + error.message); }
    if (!manifest || manifest.source_version !== '1.5.10' || !Array.isArray(manifest.patches)) {
        fail('Unexpected manifest; expected guarded v1.5.10 release staging.');
    }

    const raw = fs.readFileSync(SOURCE);
    const actualHash = crypto.createHash('sha256').update(raw).digest('hex');
    if (actualHash !== manifest.source_sha256) fail('Source SHA-256 mismatch; regenerate only after review.');
    let source = raw.toString('utf8').replace(/^\uFEFF/, '').replace(/\r\n?/g, '\n');
    if (!source.includes('// @version      1.5.10')) fail('Source is not the expected v1.5.10 candidate.');
    console.log('Reading: ' + SOURCE);
    console.log('  OK  source SHA-256 ' + actualHash);

    for (const entry of manifest.patches) {
        if (!entry || !entry.label || typeof entry.find !== 'string' || typeof entry.replace !== 'string') {
            fail('Malformed patch entry.');
        }
        const first = source.indexOf(entry.find);
        if (first < 0) fail('Marker not found: ' + entry.label);
        if (source.indexOf(entry.find, first + entry.find.length) !== -1) fail('Marker is ambiguous: ' + entry.label);
        source = source.slice(0, first) + entry.replace + source.slice(first + entry.find.length);
        console.log('  OK  ' + entry.label);
    }

    const rawUrl = manifest.raw_install_alias;
    const checks = [
        ['// @name         Ask Brave Chat Exporter', 'public name'],
        ['// @version      1.5.10', 'version'],
        ['// @match        https://search.brave.com/*', 'Brave Search host-wide match'],
        ['// @match        https://safe.search.brave.com/*', 'Safe Search host-wide match'],
        ['// @require      https://cdn.jsdelivr.net/npm/marked@15.0.12/marked.min.js', 'pinned Marked dependency'],
        ['// @updateURL    ' + rawUrl, 'stable update URL'],
        ['// @downloadURL  ' + rawUrl, 'stable download URL'],
        ['function abxShoppingDeduplicateResults(results)', 'shopping export'],
        ['id="shopping-capture-status"', 'local shopping status'],
        ['COPY_LABEL_CANDIDATES', 'localized Copy labels']
    ];
    for (const [text, label] of checks) {
        if (!source.includes(text)) fail('Missing required ' + label + '.');
    }
    const matchLines = Array.from(source.matchAll(/^\/\/ @match[ \t]+.*$/gm), match => match[0]);
    if (JSON.stringify(matchLines) !== JSON.stringify([
        '// @match        https://search.brave.com/*',
        '// @match        https://safe.search.brave.com/*',
    ])) {
        fail('Finalizer permits only the two exact Brave Search host matches.');
    }
    if (source.includes('LOCAL DEVELOPMENT BUILD ONLY')
        || source.includes('(local shopping and diagnostics test)')) {
        fail('Local-only build markers remain.');
    }
    if (source.includes('https://cdn.jsdelivr.net/npm/marked/marked.min.js')) {
        fail('Floating Marked @require remains.');
    }
    try { vm.compileFunction(source, [], { filename: 'Ask Brave Chat Exporter-1.5.10.js' }); }
    catch (error) { fail('JavaScript syntax check failed: ' + error.message); }

    const outputs = manifest.outputs.map(relative => path.resolve(ROOT, relative));
    for (const output of outputs) {
        if (!isInside(STAGING, output)) fail('Output must remain under release-staging/.');
        fs.mkdirSync(path.dirname(output), { recursive: true });
        fs.writeFileSync(output, source, 'utf8');
        console.log('  OK  staged ' + path.relative(ROOT, output));
    }
    console.log('  OK  @version 1.5.10 retained; no GitHub action performed');
    console.log('  OK  syntax check passed');
    console.log('SHA-256: ' + crypto.createHash('sha256').update(source).digest('hex'));
    console.log('Size: ' + Buffer.byteLength(source, 'utf8') + ' bytes');
}

try { main(); }
catch (error) { fail(error && error.message ? error.message : String(error)); }
