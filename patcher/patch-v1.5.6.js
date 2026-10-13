#!/usr/bin/env node
'use strict';

/*
 * patch-v1.5.6.js  —  runner
 *
 * Reads patch-v1.5.6.data.json (same folder) and applies each find/replace
 * pair to the input userscript. Exits with a clear error if any marker is
 * missing or ambiguous.
 *
 * Usage:
 *   node patch-v1.5.6.js "Ask Brave Chat Exporter-1.5.5.user.js"
 *   node patch-v1.5.6.js input.js output.js
 */

var fs = require('fs');
var path = require('path');
var vm = require('vm');

var INPUT  = process.argv[2] || 'Ask Brave Chat Exporter-1.5.5.user.js';
var OUTPUT = process.argv[3] || 'Ask Brave Chat Exporter-1.5.6.user.js';
var DATA   = path.join(__dirname, 'patch-v1.5.6.data.json');

function fail(msg) {
    console.error('');
    console.error('Patch failed: ' + msg);
    process.exit(1);
}

function mustReplace(src, find, repl, label) {
    if (!find) fail('Empty find for label: ' + label);
    var i = src.indexOf(find);
    if (i === -1) fail('Marker not found: ' + label);
    var j = src.indexOf(find, i + find.length);
    if (j !== -1) fail('Marker ambiguous (found twice): ' + label);
    return src.slice(0, i) + repl + src.slice(i + find.length);
}

function main() {
    var raw;
    try { raw = fs.readFileSync(DATA, 'utf8'); }
    catch (e) { fail('Could not read ' + DATA); }
    var plan;
    try { plan = JSON.parse(raw); }
    catch (e) { fail('Invalid JSON in ' + DATA + ': ' + e.message); }
    if (!Array.isArray(plan)) fail('Data file must be a JSON array');

    console.log('Reading: ' + INPUT);
    var src = fs.readFileSync(INPUT, 'utf8');
    var startSize = src.length;

    if (src.indexOf('// @version      1.5.5') === -1) fail('Input is not 1.5.5');
    src = src.replace('// @version      1.5.5', '// @version      1.5.6');
    console.log('  OK  version bump');

    for (var k = 0; k < plan.length; k++) {
        var item = plan[k];
        if (!item || !item.label) fail('Bad entry at index ' + k);
        src = mustReplace(src, item.find, item.replace, item.label);
        console.log('  OK  ' + item.label);
    }

    try {
        vm.compileFunction(src, [], { filename: path.basename(OUTPUT) });
    } catch (err) {
        var dbg = OUTPUT + '.debug.js';
        fs.writeFileSync(dbg, src);
        console.error('');
        console.error('SYNTAX ERROR in patched source:');
        console.error(err.message);
        console.error('Debug file: ' + dbg);
        process.exit(1);
    }
    console.log('  OK  syntax check passed');

    fs.writeFileSync(OUTPUT, src);
    console.log('');
    console.log('Wrote: ' + OUTPUT);
    console.log('Size:  ' + src.length + ' bytes (was ' + startSize + ')');
}

try { main(); } catch (err) { fail(err.message); }
