// The page as it is published (21/12/2026, BETA 1.1): the repository keeps index.html readable; at deploy time
//  1. the inline scripts and styles lose comments and whitespace (names are never changed: the modules call each other);
//  2. the main script stays INSIDE the page (28/12/2026). From 21/12 it was a file of its own (assets/app.<hash>.js), and on the owner's iPhone the first screen came and nothing
//     else: when the server refuses or loses that one file (Vercel's checkpoint answers 403 to it and not to the page), START does nothing, whatever the page tries. Inside the page, if the
//     first screen came, the site comes with it. It costs nothing on the next visits: the page has an ETag, and the server answers "not changed". Do not take it out again.
// Anything unexpected (a script that does not parse, a main script that is not found) publishes the page as it was.
import { transform } from 'esbuild';

const BLOCK = /<(script|style)\b([^>]*)>([\s\S]*?)<\/\1>/g;
const BIG = 300_000;

// The main script is one big block { … }. esbuild rewrites functions declared inside a block (let + var pairs, renamed), so
// the block goes through it as a function body, where declarations stay as they are, and becomes a block again.
const HEAD = 'function __nx(){';
async function js(code) {
  const block = /^\{[\s\S]*\}$/.test(code.trim());
  const min = (await transform(block ? HEAD + code.trim().slice(1) : code, OPT('js'))).code.trim();
  if (!block) return min;
  if (!min.startsWith(HEAD) || !min.endsWith('}')) throw new Error('main block changed shape');
  const res = '{' + min.slice(HEAD.length);
  await transform(res, OPT('js'));  // still a valid script on its own
  return res;
}
const OPT = loader => ({ loader, charset: 'utf8', minifyWhitespace: true, legalComments: 'none', logLevel: 'silent' });

export async function slim(html) {
  try {
    let out = '', last = 0, big = 0;
    for (const m of html.matchAll(BLOCK)) {
      const [all, tag, attrs, code] = m;
      out += html.slice(last, m.index); last = m.index + all.length;
      if (!code.trim() || /\b(src|type)\s*=/.test(attrs)) { out += all; continue; }
      const min = tag === 'style' ? (await transform(code, OPT('css'))).code.trim() : await js(code);
      if (min.includes('</' + tag)) throw new Error('closing tag inside ' + tag);
      if (tag === 'script' && code.length > BIG) {
        if (big) throw new Error('two main scripts');
        big = min.length;
      }
      out += `<${tag}${attrs}>${min}</${tag}>`;
    }
    out += html.slice(last);
    if (!big) throw new Error('main script not found');
    console.log(`slim: index.html ${html.length >> 10} -> ${out.length >> 10} KB, main script ${big >> 10} KB inside`);
    return out;
  } catch (e) {
    console.warn('slim: page published as it is in the repository:', e.message);
    return html;
  }
}
