# Third-party notices

These notices apply only to the referenced third-party components and design source. They do not establish or replace the repository's own licensing terms; no root `LICENSE` file is added.

## Highlight.js 11.11.1

The userscript references the prebuilt browser distribution at:

<https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.11.1/highlight.min.js>

The library is loaded by the userscript manager via a pinned `@require`. It is used to tokenize explicitly labeled code while generating an export. The exported HTML embeds the resulting spans and CSS and does not include or load the Highlight.js runtime.

License: BSD 3-Clause. Copyright (c) 2006, Ivan Sagalaev. All rights reserved.

Redistribution and use in source and binary forms, with or without modification, are permitted provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice, this list of conditions and the following disclaimer.
2. Redistributions in binary form must reproduce the above copyright notice, this list of conditions and the following disclaimer in the documentation and/or other materials provided with the distribution.
3. Neither the name of the copyright holder nor the names of its contributors may be used to endorse or promote products derived from this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS “AS IS” AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

The pinned version and license were verified against the [11.11.1 npm package metadata](https://www.npmjs.com/package/highlight.js/v/11.11.1) and the [upstream LICENSE](https://github.com/highlightjs/highlight.js/blob/11.11.1/LICENSE). The CDN distribution itself retains the Highlight.js version/license header.

## Nord palette

The exporter’s hand-written syntax mapping uses colors from the Nord palette, with contrast-adjusted shades documented in ADR 0018. Nord’s palette source is <https://github.com/nordtheme/nord>; the project lists the palette under MIT. The exporter does **not** redistribute the Nord Highlight.js port, its stylesheet, or the separately published `nord-highlightjs` npm package.
