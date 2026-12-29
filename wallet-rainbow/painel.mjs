// The robots' panel as one file: style and code inside the page. The protection of Vercel may refuse a file on its own (403), and a page
// without its code only says "Lendo" (28/12/2026, the site itself; seen again here on 29/12): if the page arrived, all of it did.
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
export function painel(root){
  const read=f=>readFileSync(resolve(root,'painel',f),'utf8');
  const page=read('index.html').replace('<link rel="stylesheet" href="/painel/painel.css">',()=>`<style>${read('painel.css')}</style>`)
    .replace(/<script src="\/painel\/([\w.]+)"><\/script>/g,(m,f)=>`<script>${read(f)}</script>`);
  if(/(src|href)="\/painel\//.test(page)||(page.match(/<\/script>/g)||[]).length!==2)throw new Error('painel: the page still asks for a file, or its code closes the tag');
  return page;
}
