export interface AssetFetcher {
  fetch(input: RequestInfo | URL, init?: RequestInit): Promise<Response>;
}

const GONE_PATTERNS: RegExp[] = [
  /^InterWikiName\.html$/,
  /^PHP\.html$/,
];

const JIKAISAKU_PATTERN =
  /^(%E6%AC%A1%E5%9B%9E%E4%BD%9C%E5%A6%84%E6%83%B3)\/(.+?)(?:%2B|\+)(.+?)\.html$/i;

const STORY_PATTERN =
  /^(%E3%82%B9%E3%83%88%E3%83%BC%E3%83%AA%E3%83%BC%E6%94%BB%E7%95%A5\/%E7%AC%AC[156]%E8%A9%B1)%EF%BD%9E(.+?)%E3%83%BB(.+?)\.html$/i;

const GENERIC_HTML_PATTERN = /^(.+?)\.html$/;

function redirect301(origin: string, path: string): Response {
  return Response.redirect(new URL(path, origin).toString(), 301);
}

export function resolveLegacyRedirect(url: URL): Response | null {
  if (url.pathname !== "/ryusei/" || !url.search) {
    return null;
  }

  const rawQuery = url.search.slice(1);
  if (!rawQuery) {
    return null;
  }

  for (const pattern of GONE_PATTERNS) {
    if (pattern.test(rawQuery)) {
      return new Response("Gone", { status: 410 });
    }
  }

  const jikaisakuMatch = rawQuery.match(JIKAISAKU_PATTERN);
  if (jikaisakuMatch) {
    const [, dir, part2, part3] = jikaisakuMatch;
    return redirect301(url.origin, `/ryusei/docs/${dir}/${dir}-${part2}-${part3}/`);
  }

  const storyMatch = rawQuery.match(STORY_PATTERN);
  if (storyMatch) {
    const [, chapter, part2, part3] = storyMatch;
    return redirect301(url.origin, `/ryusei/docs/${chapter}-${part2}-${part3}/`);
  }

  const genericMatch = rawQuery.match(GENERIC_HTML_PATTERN);
  if (genericMatch) {
    return redirect301(url.origin, `/ryusei/docs/${genericMatch[1]}/`);
  }

  return null;
}

export async function handleRequest(request: Request, assets: AssetFetcher): Promise<Response> {
  const url = new URL(request.url);
  const redirectResponse = resolveLegacyRedirect(url);
  if (redirectResponse) {
    return redirectResponse;
  }
  return assets.fetch(request);
}

export default {
  async fetch(request, env): Promise<Response> {
    return handleRequest(request, env.ASSETS);
  },
} satisfies ExportedHandler<Env>;
