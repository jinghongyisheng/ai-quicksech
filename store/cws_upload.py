#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chrome Web Store 自动上传 + 提交审核(OAuth 安装式流程 + CWS API)。

前提:用户已在 Google Cloud Console 启用 Chrome Web Store API 并创建
OAuth client(Desktop app),提供 client_id / client_secret。

流程:
  1) 打印授权 URL,用户在浏览器打开并同意一次;
  2) 本地 localhost 回调捕获 authorization code,换取 token;
  3) 用 token 上传 zip;
  4) (可选 --submit) 提交审核 submittedForReview。

用法:
  python3 cws_upload.py --client-id XXX --client-secret YYY [--zip path] [--submit]

注:OAuth 回调走 http://localhost:8791,需用户浏览器与本机同机(或已端口转发);
    若不同机,改用手动粘贴 code 的模式(见 --manual-code)。CWS API 字段以官方文档为准,
    如首次调用报错按返回信息微调。
"""
import argparse
import http.server
import os
import threading
import time
import urllib.parse
import urllib.request

import requests

SCOPES = "https://www.googleapis.com/auth/chromewebstore"
REDIRECT = "http://localhost:8791"
AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"
API = "https://www.googleapis.com/chromewebstore/v1.1"
UPLOAD = "https://www.googleapis.com/upload/chromewebstore/v1.1"


def _catch_code(server_holder):
    box = {}

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.urlparse(self.path).query
            box.update(urllib.parse.parse_qs(q))
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write("<h2>✅ 已授权,可关闭此标签页</h2>".encode("utf-8"))

        def log_message(self, *a):
            pass

    srv = http.server.HTTPServer(("localhost", 8791), H)
    server_holder["box"] = box
    threading.Thread(target=srv.handle_request, daemon=True).start()
    return box


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--client-id", required=True)
    ap.add_argument("--client-secret", required=True)
    ap.add_argument("--zip", default=os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "dweb-extension-v0.1.0.zip"))
    ap.add_argument("--submit", action="store_true", help="上传后提交审核")
    ap.add_argument("--manual-code", default="", help="若回调不通,手动粘贴 code")
    a = ap.parse_args()

    holder = {}
    box = _catch_code(holder)
    url = AUTH_URL + "?" + urllib.parse.urlencode({
        "client_id": a.client_id, "redirect_uri": REDIRECT,
        "response_type": "code", "scope": SCOPES,
        "access_type": "offline", "prompt": "consent"})
    print("请在浏览器打开以下 URL 并同意授权(仅一次):\n")
    print(url)
    print("\n等待授权回调(最多 300s)...")

    code = a.manual_code
    if not code:
        for _ in range(300):
            if "code" in box:
                code = box["code"][0]
                break
            time.sleep(1)
    if not code:
        raise SystemExit("未捕获到 code;可用 --manual-code 手动粘贴")

    tok = requests.post(TOKEN_URL, data={
        "code": code, "client_id": a.client_id, "client_secret": a.client_secret,
        "redirect_uri": REDIRECT, "grant_type": "authorization_code"}).json()
    if "access_token" not in tok:
        raise SystemExit("取 token 失败:" + str(tok))
    access = tok["access_token"]
    print("✅ 取得 access token")

    data = open(a.zip, "rb").read()
    r = requests.post(UPLOAD + "/items/upload?uploadType=media",
                      headers={"Authorization": "Bearer " + access,
                               "Content-Type": "application/zip"}, data=data)
    print("upload:", r.status_code, r.text[:300])
    if r.status_code != 200:
        raise SystemExit("上传失败")
    item = (r.json() or {}).get("itemId")
    print("itemId:", item)

    if a.submit and item:
        ps = requests.post(f"{API}/items/{item}/submittedForReview",
                           headers={"Authorization": "Bearer " + access})
        print("submit-for-review:", ps.status_code, ps.text[:300])
    print("完成。若 listing(名称/描述/截图/隐私URL)未在 API 设置,请在 dev console 补填后发布。")


if __name__ == "__main__":
    main()