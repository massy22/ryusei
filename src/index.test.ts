import { describe, expect, it } from "vitest";
import { handleRequest, resolveLegacyRedirect } from "./index";

describe("chipcom-ryusei legacy query redirects", () => {
  it("returns 410 Gone for InterWikiName.html and PHP.html", () => {
    const r1 = resolveLegacyRedirect(new URL("https://chipcom.org/ryusei/?InterWikiName.html"));
    expect(r1?.status).toBe(410);

    const r2 = resolveLegacyRedirect(new URL("https://chipcom.org/ryusei/?PHP.html"));
    expect(r2?.status).toBe(410);
  });

  it("redirects 次回作妄想/第2回+カード選択編.html with 301", () => {
    const res = resolveLegacyRedirect(
      new URL(
        "https://chipcom.org/ryusei/?%E6%AC%A1%E5%9B%9E%E4%BD%9C%E5%A6%84%E6%83%B3/%E7%AC%AC2%E5%9B%9E%2B%E3%82%AB%E3%83%BC%E3%83%89%E9%81%B8%E6%8A%9E%E7%B7%A8.html"
      )
    );
    expect(res?.status).toBe(301);
    expect(res?.headers.get("Location")).toBe(
      "https://chipcom.org/ryusei/docs/%E6%AC%A1%E5%9B%9E%E4%BD%9C%E5%A6%84%E6%83%B3/%E6%AC%A1%E5%9B%9E%E4%BD%9C%E5%A6%84%E6%83%B3-%E7%AC%AC2%E5%9B%9E-%E3%82%AB%E3%83%BC%E3%83%89%E9%81%B8%E6%8A%9E%E7%B7%A8/"
    );
  });

  it.each([
    [
      "第1話〜オックス・ファイア戦.html",
      "https://chipcom.org/ryusei/?%E3%82%B9%E3%83%88%E3%83%BC%E3%83%AA%E3%83%BC%E6%94%BB%E7%95%A5/%E7%AC%AC1%E8%A9%B1%EF%BD%9E%E3%82%AA%E3%83%83%E3%82%AF%E3%82%B9%E3%83%BB%E3%83%95%E3%82%A1%E3%82%A4%E3%82%A2%E6%88%A6.html",
      "https://chipcom.org/ryusei/docs/%E3%82%B9%E3%83%88%E3%83%BC%E3%83%AA%E3%83%BC%E6%94%BB%E7%95%A5/%E7%AC%AC1%E8%A9%B1-%E3%82%AA%E3%83%83%E3%82%AF%E3%82%B9-%E3%83%95%E3%82%A1%E3%82%A4%E3%82%A2%E6%88%A6/",
    ],
    [
      "第5話〜オヒュカス・クイーン戦.html",
      "https://chipcom.org/ryusei/?%E3%82%B9%E3%83%88%E3%83%BC%E3%83%AA%E3%83%BC%E6%94%BB%E7%95%A5/%E7%AC%AC5%E8%A9%B1%EF%BD%9E%E3%82%AA%E3%83%92%E3%83%A5%E3%82%AB%E3%82%B9%E3%83%BB%E3%82%AF%E3%82%A4%E3%83%BC%E3%83%B3%E6%88%A6.html",
      "https://chipcom.org/ryusei/docs/%E3%82%B9%E3%83%88%E3%83%BC%E3%83%AA%E3%83%BC%E6%94%BB%E7%95%A5/%E7%AC%AC5%E8%A9%B1-%E3%82%AA%E3%83%92%E3%83%A5%E3%82%AB%E3%82%B9-%E3%82%AF%E3%82%A4%E3%83%BC%E3%83%B3%E6%88%A6/",
    ],
    [
      "第6話〜ジェミニ・スパーク戦.html (lowercase hex)",
      "https://chipcom.org/ryusei/?%e3%82%b9%e3%83%88%e3%83%bc%e3%83%aa%e3%83%bc%e6%94%bb%e7%95%a5/%e7%ac%ac6%e8%a9%b1%ef%bd%9e%e3%82%b8%e3%82%a7%e3%83%9f%e3%83%8b%e3%83%bb%e3%82%b9%e3%83%91%e3%83%bc%e3%82%af%e6%88%a6.html",
      "https://chipcom.org/ryusei/docs/%e3%82%b9%e3%83%88%e3%83%bc%e3%83%aa%e3%83%bc%e6%94%bb%e7%95%a5/%e7%ac%ac6%e8%a9%b1-%e3%82%b8%e3%82%a7%e3%83%9f%e3%83%8b-%e3%82%b9%e3%83%91%e3%83%bc%e3%82%af%e6%88%a6/",
    ],
  ])("redirects story page %s", (_name, input, expected) => {
    const res = resolveLegacyRedirect(new URL(input));
    expect(res?.status).toBe(301);
    expect(res?.headers.get("Location")).toBe(expected);
  });

  it("redirects generic *.html query to /ryusei/docs/<name>/", () => {
    const res = resolveLegacyRedirect(
      new URL("https://chipcom.org/ryusei/?%E3%83%90%E3%83%88%E3%83%AB%E3%82%AB%E3%83%BC%E3%83%89.html")
    );
    expect(res?.status).toBe(301);
    expect(res?.headers.get("Location")).toBe(
      "https://chipcom.org/ryusei/docs/%E3%83%90%E3%83%88%E3%83%AB%E3%82%AB%E3%83%BC%E3%83%89/"
    );
  });

  it("delegates root request without query or with non-html query to ASSETS", async () => {
    let called = 0;
    const mockAssets = {
      fetch: async () => {
        called += 1;
        return new Response("OK", { status: 200 });
      },
    };

    const r1 = await handleRequest(new Request("https://chipcom.org/ryusei/"), mockAssets);
    expect(r1.status).toBe(200);

    const r2 = await handleRequest(
      new Request("https://chipcom.org/ryusei/?utm_source=google"),
      mockAssets
    );
    expect(r2.status).toBe(200);
    expect(called).toBe(2);
  });
});
