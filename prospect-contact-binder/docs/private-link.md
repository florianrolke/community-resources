# Share a binder with one client

The simplest way is to send the HTML file.

If you want a link, put a key in front of it. This example uses Cloudflare Pages. A page without a key can be opened by
everybody who has the address, and the binder holds other people's names.

1. Make a folder `dist/my-binder/` and put your binder into it as `index.html`.
2. Save this as `dist/my-binder/_worker.js`:

```js
function deny() {
  return new Response("Not authorized.", { status: 403 });
}
export default {
  async fetch(request, env) {
    const key = (env.DASHBOARD_KEY || "").trim();
    if (!key) return deny();                       // no key set: nobody gets in
    const url = new URL(request.url);
    const qk = (url.searchParams.get("k") || "").trim();
    const m = (request.headers.get("Cookie") || "").match(/(?:^|;\s*)ok=([^;]+)/);
    const ck = m ? decodeURIComponent(m[1]).trim() : "";
    if (qk !== key && ck !== key) return deny();
    const res = await env.ASSETS.fetch(request);
    if (qk === key) {
      const r = new Response(res.body, res);
      r.headers.append("Set-Cookie",
        `ok=${encodeURIComponent(key)}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=31536000`);
      return r;
    }
    return res;
  },
};
```

3. Put it online, then set `DASHBOARD_KEY` to a long random word in the settings of the Pages project and deploy again:

```bash
npx wrangler pages deploy dist/my-binder --project-name my-binder --branch main
```

4. The link for your client is `https://my-binder.pages.dev/?k=YOUR_KEY`.

## Check that it is really closed

The deploy output must contain this line:

```
Compiled Worker successfully
```

Then open the address without the key in a private window. You must see "Not authorized." If you see the binder, it is
public: take it down and check that `_worker.js` is in the folder you deployed.

The key belongs in the project settings, never in `_worker.js` and never in a file you share.
