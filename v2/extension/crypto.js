/* DWebCrypto — Ed25519 via Web Crypto(零依赖;需较新 Chrome,已内置 Ed25519)。
   规范化 JSON 与 Python 端 dweb_crypto.canonical 一致(键递归排序、紧凑、UTF-8),
   保证插件(JS)与社区节点(Python)跨端验签互通。 */
globalThis.DWebCrypto = (() => {
  const te = new TextEncoder();

  function sortedStringify(obj) {
    if (obj === null || typeof obj !== "object") return JSON.stringify(obj);
    if (Array.isArray(obj)) return "[" + obj.map(sortedStringify).join(",") + "]";
    return "{" + Object.keys(obj).sort()
      .map(k => JSON.stringify(k) + ":" + sortedStringify(obj[k])).join(",") + "}";
  }
  const canonical = (obj) => te.encode(sortedStringify(obj));
  const toHex = (buf) => Array.from(new Uint8Array(buf))
    .map(b => b.toString(16).padStart(2, "0")).join("");
  const fromHex = (h) => Uint8Array.from(
    (h.match(/.{1,2}/g) || []).map(b => parseInt(b, 16)));

  async function genIdentity() {
    const kp = await crypto.subtle.generateKey({ name: "Ed25519" }, true,
      ["sign", "verify"]);
    const priv = await crypto.subtle.exportKey("pkcs8", kp.privateKey);
    const pub = await crypto.subtle.exportKey("raw", kp.publicKey);
    return { pub: toHex(pub), priv: toHex(priv) };   // priv 须保密(存 chrome.storage.local)
  }
  const importPriv = (h) => crypto.subtle.importKey(
    "pkcs8", fromHex(h), { name: "Ed25519" }, false, ["sign"]);
  const importPub = (h) => crypto.subtle.importKey(
    "raw", fromHex(h), { name: "Ed25519" }, false, ["verify"]);

  async function sign(identity, obj) {
    const pk = await importPriv(identity.priv);
    return toHex(await crypto.subtle.sign({ name: "Ed25519" }, pk, canonical(obj)));
  }
  async function verify(pubHex, obj, sigHex) {
    try {
      const pk = await importPub(pubHex);
      return await crypto.subtle.verify({ name: "Ed25519" }, pk,
        fromHex(sigHex), canonical(obj));
    } catch (e) { return false; }
  }
  return { genIdentity, sign, verify, sortedStringify };
})();