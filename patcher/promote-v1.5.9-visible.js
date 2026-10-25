#!/usr/bin/env node
'use strict';

/*
 * Promote the owner-supplied v1.5.9 visible-answer candidate to the local release draft.
 * Applies the guarded cleanup/help patch plan from promote-v1.5.9-visible.data.json.
 * The input upload is read-only; only the explicitly named output is written.
 *
 * Usage from the development-repo root:
 *   python3 patcher/gen-promote-v1.5.9-visible.py
 *   node patcher/promote-v1.5.9-visible.js \
 *     ../uploads/Ask-Brave-Chat-Exporter-visible.user.txt \
 *     "releases/Ask Brave Chat Exporter-1.5.9.user.js"
 */

const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const vm = require('vm');

const DEFAULT_INPUT = path.resolve(__dirname, '../../uploads/Ask-Brave-Chat-Exporter-visible.user.txt');
const DEFAULT_OUTPUT = path.resolve(__dirname, '../releases/Ask Brave Chat Exporter-1.5.9.user.js');
const INPUT = path.resolve(process.argv[2] || DEFAULT_INPUT);
const OUTPUT = path.resolve(process.argv[3] || DEFAULT_OUTPUT);
const DATA = path.join(__dirname, 'promote-v1.5.9-visible.data.json');

function fail(message) {
    console.error('\nPromotion failed: ' + message);
    process.exit(1);
}

function main() {
    if (INPUT === OUTPUT) fail('Input and output must be different files; the uploaded candidate is read-only.');

    let manifest;
    try { manifest = JSON.parse(fs.readFileSync(DATA, 'utf8')); }
    catch (error) { fail('Could not read/parse ' + DATA + ': ' + error.message); }
    if (!manifest || manifest.source_version !== '1.5.9' || !Array.isArray(manifest.patches)) {
        fail('Unexpected patch manifest; expected a v1.5.9 candidate and a patch array.');
    }

    const raw = fs.readFileSync(INPUT);
    const actualHash = crypto.createHash('sha256').update(raw).digest('hex');
    if (actualHash !== manifest.source_sha256) {
        fail('Source SHA-256 mismatch. Review the candidate and regenerate the patch plan intentionally.');
    }

    let source = raw.toString('utf8').replace(/^\uFEFF/, '').replace(/\r\n?/g, '\n');
    if (!source.includes('// @version      1.5.9')) fail('Input is not the expected v1.5.9 candidate.');
    console.log('Reading: ' + INPUT);
    console.log('  OK  source SHA-256 ' + actualHash);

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

    const forbidden = [
        'abxDebugReport', 'ABX debug', 'abx-debug-btn', 'abx-debug-pre',
        'localStorage.abxDebug', '__ABX_visibleDecisions', '__ABX_lastExport',
        'ABX-PATCH:debug-tools'
    ];
    for (const marker of forbidden) {
        if (source.includes(marker)) fail('Debug-only marker remains in output: ' + marker);
    }
    if (!source.includes('id="capture-method-help"') || !source.includes('id="capture-method-note"')) {
        fail('The visible capture-method help was not added.');
    }
    if (!source.includes('If any answer cannot be verified, nothing is exported.')) {
        fail('The API-only help copy was not added.');
    }
    if (!source.includes('// @version      1.5.9')) fail('Output version changed unexpectedly.');

    try { vm.compileFunction(source, [], { filename: path.basename(OUTPUT) }); }
    catch (error) { fail('JavaScript syntax check failed: ' + error.message); }

    fs.mkdirSync(path.dirname(OUTPUT), { recursive: true });
    fs.writeFileSync(OUTPUT, source, 'utf8');
    console.log('  OK  syntax check passed');
    console.log('\nWrote: ' + OUTPUT);
    console.log('Size:  ' + Buffer.byteLength(source, 'utf8') + ' bytes');
}

try { main(); }
catch (error) { fail(error && error.message ? error.message : String(error)); }
