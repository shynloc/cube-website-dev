// 1. Redirects the bare domain to the canonical www host (one URL per page for SEO).
// 2. 301s the retired standalone pages (/brands/, /podcast/, /offline/) to their
//    reading items inside the 1.1 beta single-page site.
// 3. Serves everything else from the static assets, upgrading the assets layer's
//    temporary 307 slash redirects to permanent 301s.
const CANONICAL_HOST = "www.ailifang.net";
const REDIRECT_HOSTS = new Set(["ailifang.net"]);
const RETIRED_PAGES = new Map([
  ["/brands", "/#services/brands"],
  ["/podcast", "/#services/podcast"],
  ["/offline", "/#events/salons"],
]);

function retiredTarget(pathname) {
  const key = pathname.replace(/\/(index\.html)?$/, "");
  return RETIRED_PAGES.get(key);
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (REDIRECT_HOSTS.has(url.hostname)) {
      url.hostname = CANONICAL_HOST;
      url.protocol = "https:";
      return Response.redirect(url.toString(), 301);
    }

    const retired = retiredTarget(url.pathname);
    if (retired) {
      return Response.redirect(new URL(retired, url).toString(), 301);
    }

    const response = await env.ASSETS.fetch(request);
    if (response.status !== 307) {
      return response;
    }
    const location = response.headers.get("Location");
    if (!location) {
      return response;
    }
    const target = new URL(location, url);
    if (target.origin !== url.origin) {
      return response;
    }
    return Response.redirect(target.toString(), 301);
  },
};
