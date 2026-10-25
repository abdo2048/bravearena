#!/usr/bin/env node
'use strict';

/*
 * Build the v1.5.10 candidate from the preserved v1.5.9 baseline and approved patch manifest.
 * The guarded patch bumps @version; writes stay under dev/, never releases/.
 *
 * Usage from the development-repo root:
 *   python3 patcher/gen-shopping-diagnostics.py
 *   node patcher/apply-shopping-diagnostics.js
 */

const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const vm = require('vm');

const ROOT = path.resolve(__dirname, '..');
const DEFAULT_INPUT = path.join(ROOT, 'releases', 'Ask Brave Chat Exporter-1.5.9.user.js');
const DEFAULT_OUTPUT = path.join(ROOT, 'dev', 'Ask Brave Chat Exporter-1.5.10-shopping-diagnostics.js');
const INPUT = path.resolve(process.argv[2] || DEFAULT_INPUT);
const OUTPUT = path.resolve(process.argv[3] || DEFAULT_OUTPUT);
const DATA = path.join(__dirname, 'shopping-diagnostics.data.json');

function fail(message) {
    console.error('\nLocal feature build failed: ' + message);
    process.exit(1);
}

function isInside(parent, child) {
    const relative = path.relative(parent, child);
    return relative && !relative.startsWith('..' + path.sep) && relative !== '..' && !path.isAbsolute(relative);
}

function main() {
    if (INPUT === OUTPUT) fail('Input and output must be different files.');
    if (!isInside(path.join(ROOT, 'dev'), OUTPUT)) {
        fail('Output must stay under dev/; the release candidate must remain unchanged.');
    }

    let manifest;
    try { manifest = JSON.parse(fs.readFileSync(DATA, 'utf8')); }
    catch (error) { fail('Could not read/parse ' + DATA + ': ' + error.message); }
    if (!manifest || manifest.source_version !== '1.5.9' || manifest.output_version !== '1.5.10'
        || !Array.isArray(manifest.patches)) {
        fail('Unexpected manifest; expected a guarded 1.5.9-base to 1.5.10 build.');
    }

    const raw = fs.readFileSync(INPUT);
    const actualHash = crypto.createHash('sha256').update(raw).digest('hex');
    if (actualHash !== manifest.source_sha256) {
        fail('Source SHA-256 mismatch. Regenerate only after reviewing the intended base.');
    }

    let source = raw.toString('utf8').replace(/^\uFEFF/, '').replace(/\r\n?/g, '\n');
    if (!source.includes('// @version      1.5.9')) fail('Input is not the expected 1.5.9 candidate.');
    console.log('Reading: ' + INPUT);
    console.log('  OK  base SHA-256 ' + actualHash);

    for (const entry of manifest.patches) {
        if (!entry || !entry.label || typeof entry.find !== 'string' || typeof entry.replace !== 'string') {
            fail('Malformed patch entry.');
        }
        const first = source.indexOf(entry.find);
        if (first < 0) fail('Marker not found: ' + entry.label);
        if (source.indexOf(entry.find, first + entry.find.length) !== -1) {
            fail('Marker is ambiguous: ' + entry.label);
        }
        source = source.slice(0, first) + entry.replace + source.slice(first + entry.find.length);
        console.log('  OK  ' + entry.label);
    }

    if (!source.includes('// @name         Ask Brave Chat Exporter (local shopping and diagnostics test)')) {
        fail('Local test build name is missing.');
    }
    if (!source.includes('// LOCAL DEVELOPMENT BUILD ONLY — not a release artifact.')) {
        fail('Local-only warning is missing.');
    }
    if (!source.includes('// @version      1.5.10')) fail('The output must be version 1.5.10.');
    if (!source.includes("SCRIPT_VERSION: '1.5.10'")) fail('Diagnostics version constant is not 1.5.10.');
    if (!source.includes('abxCaptureRunToolResponse') || !source.includes("service.results")) {
        fail('Passive shopping response capture is missing.');
    }
    if (!source.includes('function abxShoppingDeduplicateResults(results)')
        || !source.includes('function abxShoppingDeduplicateOffers(offers, primaryOffer)')
        || !source.includes('if (primaryDestination && destination === primaryDestination) return;')
        || !source.includes('Other Brave-reported prices at this alternate destination')) {
        fail('Approved shopping URL/offer deduplication is missing.');
    }
    if (!source.includes('Brave-reported prices may be cached and may not match current retailer prices')) {
        fail('Brave-reported price disclosure is missing.');
    }
    const actualMatches = Array.from(source.matchAll(/^\/\/ @match[ \t]+.*$/gm), match => match[0]);
    const expectedMatches = [
        '// @match        https://search.brave.com/*',
        '// @match        https://safe.search.brave.com/*',
    ];
    if (JSON.stringify(actualMatches) !== JSON.stringify(expectedMatches)) {
        fail('Only the two exact host-wide Brave Search matches are allowed for Search-to-Ask SPA navigation.');
    }
    if (!source.includes('// @require      https://cdn.jsdelivr.net/npm/marked@15.0.12/marked.min.js')
        || source.includes('// @require      https://cdn.jsdelivr.net/npm/marked/marked.min.js')) {
        fail('The reviewed Marked 15.0.12 dependency pin is missing or the floating URL remains.');
    }
    for (const label of ['Kopiyala', 'Kopírovat', 'Másolás', 'Sao chép', 'Αντιγραφή', 'Копиране', 'Копираj']) {
        if (!source.includes(JSON.stringify(label))) {
            fail('A supplied localized Copy button label is missing: ' + label);
        }
    }
    if (!source.includes('Copying this report will replace whatever is currently on your clipboard.')) {
        fail('The clipboard replacement warning is missing.');
    }
    if (!source.includes('Generated locally in this tab. Nothing is sent.')) {
        fail('The local-only diagnostics preview text is missing.');
    }
    if (OUTPUT.includes(path.sep + 'releases' + path.sep)) fail('Refusing to write to releases/.');

    try { vm.compileFunction(source, [], { filename: path.basename(OUTPUT) }); }
    catch (error) { fail('JavaScript syntax check failed: ' + error.message); }

    fs.mkdirSync(path.dirname(OUTPUT), { recursive: true });
    fs.writeFileSync(OUTPUT, source, 'utf8');
    console.log('  OK  @version bumped from baseline 1.5.9 to 1.5.10; output is outside releases/');
    console.log('  OK  syntax check passed');
    console.log('\nWrote: ' + OUTPUT);
    console.log('Size:  ' + Buffer.byteLength(source, 'utf8') + ' bytes');
}

try { main(); }
catch (error) { fail(error && error.message ? error.message : String(error)); }
