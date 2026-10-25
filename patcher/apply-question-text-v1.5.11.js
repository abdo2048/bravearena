#!/usr/bin/env node
'use strict';

/*
 * Apply the reviewed raw-question-text, PDF lifecycle/pagination, and Reading Contents-gutter fixes to published v1.5.10.
 * The default output is a private dev/ candidate; an explicit output may be
 * placed under release-staging/ after the tests pass. No remote action occurs.
 *
 * Usage from the development-repo root:
 *   python3 patcher/gen-question-text-v1.5.11.py
 *   node patcher/apply-question-text-v1.5.11.js [output.js] [--check]
 */

const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const vm = require('vm');

const ROOT = path.resolve(__dirname, '..');
const DATA = path.join(__dirname, 'question-text-v1.5.11.data.json');

function fail(message) {
    console.error('\nv1.5.11 candidate build failed: ' + message);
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
    if (!manifest || manifest.source_version !== '1.5.10'
        || manifest.output_version !== '1.5.11' || !Array.isArray(manifest.patches)) {
        fail('Unexpected manifest; expected guarded v1.5.10 -> v1.5.11 patches.');
    }

    const sourcePath = path.resolve(ROOT, manifest.source);
    const raw = fs.readFileSync(sourcePath);
    const actualHash = crypto.createHash('sha256').update(raw).digest('hex');
    if (actualHash !== manifest.source_sha256) fail('Published v1.5.10 source hash mismatch.');
    const bom = raw.subarray(0, 3).equals(Buffer.from([0xef, 0xbb, 0xbf]));
    const crlf = raw.includes(Buffer.from('\r\n'));
    let source = raw.toString('utf8').replace(/^\uFEFF/, '').replace(/\r\n?/g, '\n');
    if (!source.includes('// @version      1.5.10')) fail('Input is not the expected v1.5.10 script.');
    console.log('Reading: ' + path.relative(ROOT, sourcePath));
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

    if (!source.includes('// @version      1.5.11')) fail('The output must be version 1.5.11.');
    if (!source.includes("SCRIPT_VERSION: '1.5.11'")) fail('Diagnostics version constant is not 1.5.11.');
    if (!source.includes('function abxReadQuestionText(bubble)')
        || !source.includes('.map(abxReadQuestionText)')
        || !source.includes('Matching key only. Keep this lossy normalizer')) {
        fail('Raw-question extraction or matching-only normalization is missing.');
    }
    const pdfLoadTimeoutGuard = [
        'if (timeoutId !== null) {',
        '                    clearTimeout(timeoutId);',
        '                    timeoutId = null;',
        '                }',
        "                frame.style.visibility = 'visible';"
    ].join('\n');
    if (!source.includes(pdfLoadTimeoutGuard)) {
        fail('The PDF load timeout must stop once the isolated preview document is validated.');
    }
    if (!source.includes('bodyRowCount <= 8')
        || !source.includes("' table-heading-group--short-table'")
        || !source.includes('const shortTableGroupRule = reading ?')
        || !source.includes('break-inside: avoid-page !important;')
        || !source.includes('page-break-inside: avoid !important;')) {
        fail('The guarded Reading short-table keep-together rule is missing.');
    }
    const readingContentsGutter = [
        '  .printed-contents {',
        '    padding: 1.25rem 1.4rem 0.45rem !important;',
        '  }'
    ].join('\n');
    if (!source.includes(readingContentsGutter)) {
        fail('The Reading-only print Contents gutter is missing.');
    }
    const matches = Array.from(source.matchAll(/^\/\/ @match[ \t]+.*$/gm), match => match[0]);
    const expectedMatches = [
        '// @match        https://search.brave.com/*',
        '// @match        https://safe.search.brave.com/*',
    ];
    if (JSON.stringify(matches) !== JSON.stringify(expectedMatches)) {
        fail('Only the two approved exact host-wide matches are allowed.');
    }
    if (!source.includes('function abxShoppingDeduplicateResults(results)')
        || !source.includes('if (normalizeMarkdownGap)')) {
        fail('Existing shopping output or its Markdown-spacing fix is missing.');
    }

    try { vm.compileFunction(source, [], { filename: 'Ask Brave Chat Exporter-1.5.11.js' }); }
    catch (error) { fail('JavaScript syntax check failed: ' + error.message); }
    console.log('  OK  metadata, exact host matches, retained shopping spacing, Reading Contents gutter, and syntax');

    const checkOnly = process.argv.slice(2).includes('--check');
    if (checkOnly) {
        console.log('Check only; nothing written.');
        return;
    }
    const args = process.argv.slice(2).filter(arg => arg !== '--check');
    const outputPath = path.resolve(ROOT, args[0] || manifest.default_output);
    const allowed = [path.join(ROOT, 'dev'), path.join(ROOT, 'release-staging')];
    if (!allowed.some(parent => isInside(parent, outputPath))) {
        fail('Output must stay under dev/ or release-staging/.');
    }
    if (outputPath === sourcePath) fail('Refusing to overwrite the v1.5.10 source.');
    if (crlf) source = source.replace(/\n/g, '\r\n');
    if (bom) source = '\uFEFF' + source;
    fs.mkdirSync(path.dirname(outputPath), { recursive: true });
    try { fs.writeFileSync(outputPath, source, { encoding: 'utf8', flag: 'wx' }); }
    catch (error) {
        if (error.code === 'EEXIST') fail('Output already exists; refusing to overwrite it: ' + outputPath);
        throw error;
    }
    console.log('  OK  @version bumped to 1.5.11; source unchanged');
    console.log('Wrote: ' + path.relative(ROOT, outputPath));
    console.log('Size: ' + Buffer.byteLength(source, 'utf8') + ' bytes');
    console.log('SHA-256: ' + crypto.createHash('sha256').update(source).digest('hex'));
}

try { main(); }
catch (error) { fail(error && error.message ? error.message : String(error)); }
